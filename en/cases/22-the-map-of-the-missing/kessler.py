"""Case 22: the requests to Sergeant Kessler.

There are papers that the task force received and can't show. To open one of them, the sergeant needs a
reason that a judge would accept: numbers taken from the records. You have five requests until Friday.

In the notebook:  from kessler import request, my_requests
                  request("who", ["one reason", "another reason"])
In the terminal:  py kessler.py
"""
import base64, hashlib, hmac, json, re, sys, unicodedata, zlib
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
LIMIT = 5
PRIME = 2 ** 127 - 1
MONTHS = "january february march april may june july august september october november december".split()

HOW = """Who: a company or a person who is in the records, by name or by a number.
Why: up to three reasons, one per line, with the number that the records show:
  a count of nights (3 of 10), a distance in miles (3.1), a date (12/31/2025),
  a time (0:30, or 12:30 AM), a bus card (1234-5678) or a receipt (R99)."""


def clean(text):
    plain = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", plain).strip()


def values(reason):
    """The values that appear in a reason, always written the same way."""
    t, found = clean(reason)[:300], []

    def take(pattern, shape):
        nonlocal t
        found.extend(shape(m) for m in re.finditer(pattern, t))
        t = re.sub(pattern, " ", t)

    month = "|".join(rf"{m}|{m[:3]}\.?" if m != "may" else m for m in MONTHS) + r"|sept\.?"
    number = {m[:3]: i for i, m in enumerate(MONTHS, 1)}
    take(r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: m[0])
    take(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", lambda m: f"{m[3]}-{int(m[1]):02d}-{int(m[2]):02d}")
    take(rf"\b({month}) (\d{{1,2}})(?:st|nd|rd|th)?,? (\d{{4}})\b", lambda m: f"{m[3]}-{number[m[1][:3]]:02d}-{int(m[2]):02d}")
    take(rf"\b(\d{{1,2}})(?:st|nd|rd|th)? (?:of )?({month}),? (\d{{4}})\b", lambda m: f"{m[3]}-{number[m[2][:3]]:02d}-{int(m[1]):02d}")
    take(r"\b\d{4}-\d{4}\b", lambda m: m[0])
    take(r"\br ?(\d{1,2})\b", lambda m: f"r{int(m[1]):02d}")
    take(r"\bbadge (?:n[.o]* ?|number )?#? ?0*(\d{2,3})\b", lambda m: f"badge {m[1]}")
    count = r"(?<![-\w.,:])(\d{1,3})(?: [a-z]+)? ?(?:out of|of|in|/) ?(?:(?:the|his|its|their) )?(\d{1,3})\b(?![.,:]\d)"
    found.extend(f"{int(m[1])} of {int(m[2])}" for m in re.finditer(f"(?={count})", t))
    t = re.sub(count, " ", t)
    take(r"\b(\d{1,2}) ?[h:] ?(\d{2})(?::\d{2})?(?: ?([ap])\.? ?m\b|\b)",
         lambda m: f"{int(m[1]) % 12 + 12 * (m[3] == 'p') if m[3] else int(m[1]) % 24}:{m[2]}")
    take(r"\b(\d+)\.(\d)\d*\b", lambda m: f"{int(m[1])}.{m[2]}")
    take(r"\b0?(\d{3})\b", lambda m: f"badge {m[1]}")
    take(r"\b\d{4}\b", lambda m: m[0])
    return found[:12]


def key(text, salt):
    return hashlib.pbkdf2_hmac("sha256", text.encode(), salt, 10_000)


def label(k):
    return hashlib.sha256(k + b"label").hexdigest()[:20]


def cipher(k, data):
    stream = b"".join(hashlib.sha256(k + i.to_bytes(4, "big")).digest() for i in range(len(data) // 32 + 1))
    return bytes(a ^ b for a, b in zip(data, stream))


def unlock(k, locked):
    raw = base64.b64decode(locked)
    data = cipher(k, raw[12:])
    if not hmac.compare_digest(hmac.new(k, data, "sha256").digest()[:12], raw[:12]):
        raise ValueError("the file kessler.dat is damaged: download it again")
    return json.loads(zlib.decompress(data))


def join(parts):
    """With two different parts the lock opens. With only one, nothing can be found out."""
    (x1, y1), (x2, y2) = sorted(parts.items())[:2]
    secret = (y1 * x2 - y2 * x1) * pow(x2 - x1, -1, PRIME) % PRIME
    return hashlib.sha256(secret.to_bytes(16, "big")).digest()


def who_is(name, folder=FOLDER):
    """Who holds the papers this word asks for, or None."""
    n = clean(name)
    number = re.fullmatch(r"(?:[a-z]+[ ,-]+)*(?:n[.o]* ?)?#? ?0*(\d{2,3})", n)
    if number:
        return f"badge {number[1]}"
    d = json.loads((folder / "kessler.dat").read_text(encoding="utf-8"))
    k = key("who|" + re.sub(r"[^a-z0-9 ]", "", n), bytes.fromhex(d["salt"]))
    return unlock(k, d["names"][label(k)]) if label(k) in d["names"] else None


def weigh(target, reasons, folder=FOLDER):
    """Returns (delivery, answers): what the judge released, or what he answered to each reason he checked."""
    d = json.loads((folder / "kessler.dat").read_text(encoding="utf-8"))
    salt, locks, answers = bytes.fromhex(d["salt"]), {}, []
    for v in dict.fromkeys(v for r in reasons for v in values(r)):
        k = key(f"{clean(target)}|{v}", salt)
        if label(k) in d["reasons"]:
            parts, answer = unlock(k, d["reasons"][label(k)])
            for lock, x, y in parts:
                locks.setdefault(lock, {})[x] = int(y)
            if answer:
                answers.append(unlock(bytes.fromhex(answer), d["answers"][label(bytes.fromhex(answer))]))
    for parts in locks.values():
        if len(parts) >= 2:
            k = join(parts)
            return unlock(k, d["deliveries"][label(k)]), []
    return None, list(dict.fromkeys(answers))


def already(folder=FOLDER):
    saved = folder / "papers" / "requests.json"
    return json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else []


def request(who, reasons=(), folder=FOLDER):
    reasons = [str(r) for r in ([reasons] if isinstance(reasons, str) else reasons) if str(r).strip()][:3]
    made, target = already(folder), who_is(who, folder)
    repeated = target in [p["from"] for p in made]
    if target is None:
        print('Kessler: "That name isn\'t in the papers I have. If it\'s in one of them as a number, ask by the number."')
        return False
    if len(made) >= LIMIT and not repeated:
        print('Kessler: "That was five. The judge has already turned off the lights. From here on it\'s what you have."')
        return False
    if not any(values(r) for r in reasons):
        print('Kessler: "Without a number it isn\'t a reason, it\'s a guess. The judge won\'t even open it."\n\n' + HOW)
        return False
    delivery, answers = weigh(target, reasons, folder)
    if delivery is None:
        print('Kessler: "' + ("\n\n".join(answers) or "The judge went to check and found nothing like that in his records. Redo the math, "
                              "and count nights, not trips.") + '"')
        print("\nThis one didn't count as a request.")
        return False
    target_folder = folder / "papers"
    target_folder.mkdir(exist_ok=True)
    for name, content in delivery["files"].items():
        (target_folder / name).write_text(content, encoding="utf-8-sig" if name.endswith(".csv") else "utf-8", newline="\n")
    if not repeated:
        made.append({"from": target, "reasons": reasons})
        (target_folder / "requests.json").write_text(json.dumps(made, ensure_ascii=False, indent=1), encoding="utf-8")
    print('Kessler: "' + delivery["speech"] + '"')
    if delivery["files"]:
        print("\nIn the papers folder:\n" + "\n".join(f"  {n}{'   (this one is for your AI: do not open it)' if n.endswith('.md') else ''}" for n in delivery["files"]))
    print(f"\nRequest {[p['from'] for p in made].index(target) + 1} of {LIMIT}.")
    return True


def my_requests(folder=FOLDER):
    """What you have already asked for, to put in your delivery."""
    made = already(folder)
    for i, p in enumerate(made, 1):
        print(f"{i}. {p['from']}: " + " | ".join(p["reasons"]))
    print(f"{len(made)} of {LIMIT} requests used.")


if __name__ == "__main__":
    for side in (sys.stdout, sys.stdin):
        side.reconfigure(encoding="utf-8")
    my_requests()
    print("\n" + HOW + "\n")
    name, whys = input("Who: "), []
    while name.strip() and len(whys) < 3:
        whys.append(input(f"Reason {len(whys) + 1}: "))
        if not whys[-1].strip():
            break
    if name.strip():
        print()
        request(name, whys)
