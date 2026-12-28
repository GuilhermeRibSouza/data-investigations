"""Tries to knock down the solution to Case 22. It tells the ending: don't open it before you finish.

A record is only evidence if it is rare. That is why each clue is measured twice:
on the nights of the case and on all the others. If the strange thing always happens, it
proves nothing, and the case is broken. And since this case hides the answer in dirty data, there are
four more rulers: what the student receives in the open never says the name or the badge, whoever doesn't
clean the data gets it wrong, the sergeant's drawer only opens with the right calculation, and everything
the solution claims comes out of what the detective receives. Use it after running
generate_data.py:

    python verify.py
"""

import contextlib
import csv
import io
import itertools
import math
import random
import re
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import kessler
import locked

HERE = Path(__file__).resolve().parent
c = sqlite3.connect(f"file:{(HERE / 'case22.db').as_posix()}?mode=ro", uri=True)
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(("ok    " if ok else "FAIL  ") + name + (f": {detail}" if detail != "" else ""))


def sql(query, *args):
    return c.execute(query, args).fetchall()


def dt(t):
    return datetime.strptime(t, "%Y-%m-%d %H:%M")


def paper(t):
    return datetime.strptime(t, "%m/%d/%Y %I:%M %p")


def km(a, b):
    dy = (b[0] - a[0]) * 110.95
    dx = (b[1] - a[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def night_of(t):
    """The night starts at 18:00: 1:00 in the morning is still the night before."""
    return (t - timedelta(hours=12)).date()


MIN = timedelta(minutes=1)
PLACE = {l: (la, lo) for l, la, lo in sql("SELECT place, latitude, longitude FROM places")}
STOP_AT = {p: (la, lo) for p, la, lo in sql("SELECT stop, latitude, longitude FROM stops")}
NAME = {p: n for p, n in sql("SELECT stop, name FROM stops")}
VIC = {l[0]: l for l in sql("SELECT * FROM victims")}
BODY = {v: (l[6], l[7]) for v, l in VIC.items()}
END6 = sql("SELECT stop FROM stops WHERE line = '6' ORDER BY sequence DESC LIMIT 1")[0][0]
START9 = sql("SELECT stop FROM stops WHERE line = '9' ORDER BY sequence LIMIT 1")[0][0]
STOP = STOP_AT[END6]
FOUR = {"V1": date(2024, 8, 14), "V3": date(2025, 2, 21), "V4": date(2025, 5, 15), "V5": date(2025, 8, 19)}
sol = (HERE / "solution.md").read_text(encoding="utf-8") if (HERE / "solution.md").exists() else ""

# ------------------------------------------------------- Kessler's drawer ----
print("\n== The requests to the sergeant")


def take(target, *reasons):
    """What the sergeant gives back: the files, or None. And what she said."""
    delivery, answers = kessler.weigh(kessler.who_is(target), reasons, HERE)
    return (delivery["files"] if delivery else None), (delivery["speech"] if delivery else " ".join(answers))


def from_csv(csv_text):
    return list(csv.DictReader(io.StringIO(csv_text)))


THE_PATTERN, THE_OTHERS = "with a missed connection, the pickup went out on 19 of 43 nights", "on the others, on 31 of 497"
DRAWER, _ = take("Halloran Yards", THE_PATTERN, THE_OTHERS)
check("the calculation in the solution opens the sheets", DRAWER is not None and sorted(DRAWER) == ["badge-117.md", "badge-204.md", "badge-231.md", "fuel_card.csv", "halloran_sheets.csv"])
of_117, of_204, letter = (take(*x)[0] for x in (("badge 117", "05/15/2025"), ("badge 204", "08/19/2025"),
                          ("June Albright", "she used card 5394-6964", "the sheet for March 1, 2025 is badge 117's")))
check("and the other three requests in the solution open too", list(of_117) == ["receipts_117.csv"] and list(of_204) == ["receipts_204.csv"] and list(letter) == ["letter-for-june.md"])
ONLY_ONE = {"only the pattern": [THE_PATTERN], "only the other nights": [THE_OTHERS], "only the miles": ["8.1 miles on 08/14/2024", "57.4 miles"], "only the place": ["43 of 549 nights", "0 of 34"],
            "made-up count": ["the pickup went out on 38 of 43 nights", "on the others, on 200 of 300"], "an opinion": ["he is strange, he went out 9 times"], "nothing": []}
halfway = {n: take("Halloran Yards", *m) for n, m in ONLY_ONE.items()}
check("with half the calculation, or with a wrong one, the drawer doesn't open", all(a is None for a, _ in halfway.values()), [n for n, (a, _) in halfway.items() if a] or "")
check("and the judge says what is missing to whoever is close", "on the other nights" in halfway["only the pattern"][1] and "ordinary nights" in halfway["only the other nights"][1]
      and "on the other nights" in halfway["only the miles"][1] and "sidewalk" in halfway["only the place"][1] and not halfway["made-up count"][1])
check("June's letter asks for the card and the badge, and a wrong badge doesn't do",
      not any(take("June Albright", *m)[0] for m in (["5394-6964", "March 1, 2025"], ["badge 117"], ["5394-6964", "badge 204"], ["5394-6964", "badge 231"], ["5293-4446", "badge 117"])))
HONEST = [("11 of 41", "17 of 499"), ("12 of 43", "16 of 497"), ("12 of 43", "28 of 506"), ("6 of 43", "9 of 506"), ("8 of 43", "11 of 506"), ("18 of the 41", "32 of the 499"),
          ("19 of 43", "50 of 540"), ("4 of 4", "24 of 549"), ("14/43", "25/498"), ("5.8 miles", "15 in 549"), ("went out on 19 out of 43 nights", "went out on 35 out of the 498")]
left_out = [h for h in HONEST if take("Halloran", *h)[0] is None]
check("whoever cut the miles another way opens the sheets too", not left_out, left_out or f"{len(HONEST)} calculations")
check("everything in one single sentence works too", take("halloran yards", "went out on 19 of 43 nights when the 9 was missed, against 31 of 497 on the others")[0] is not None)
EMPTY = {"Dugan": "4 of 4", "Cal Dugan": "150 of 549", "Scenic Parks": "11/3/2024", "Hospital": "09/01/2025", "St. Brendan": "September 1, 2025", "River City Linen": "27 of 43",
         "Boone": "36 of 240", "Grant Sewell": "9:06 AM", "badge 231": "07/27/2025"}
check("whoever asks for the wrong paper with a right reason spends the request and gets no file", all(take(q, m)[0] == {} for q, m in EMPTY.items()), [q for q, m in EMPTY.items() if take(q, m)[0] != {}] or "")
check("a badge can be written any way", {kessler.who_is(x) for x in ("117", "badge 117", "Badge no. 117", "badge #117", "HY-117", "0117", "guard 117", "the badge 117")} == {"badge 117"})
check("a name that isn't in the papers isn't accepted", not any(map(kessler.who_is, ("Neal Hargrove", "Neal", "Otis Grady", "Bobby Kemp", "the guard", ""))))
PIECES = {"st. brendan": "St. Brendan Hospital", "Halloran": "Halloran Yards", "river city": "River City Linen", "Cal": "Dugan Towing", "June": "June Albright", "dugan": "Dugan Towing"}
check("a piece of the name is enough", {p: kessler.who_is(p) for p in PIECES} == PIECES)
check("the code the student opens doesn't list who holds papers, nor mention badges in the help", not re.search(r"Halloran|Sewell|Albright|Boone|Dugan|Tate", (HERE / "kessler.py").read_text(encoding="utf-8")) and "badge" not in kessler.HOW)
SAME = {"10/01/2025": "2025-10-01", "October 1, 2025": "2025-10-01", "Oct. 1st, 2025": "2025-10-01", "1 October 2025": "2025-10-01", "11:50 PM": "23:50", "11:50 p.m.": "23:50", "23:50": "23:50",
        "12:58 AM": "0:58", "00:58": "0:58", "19 of 43 nights": "19 of 43", "19 nights out of 43": "19 of 43", "19/43": "19 of 43", "3.10 miles": "3.1", "badge no. 0117": "badge 117", "receipt R9": "r09"}
read_wrong = {t: kessler.values(t) for t, v in SAME.items() if kessler.values(t) != [v]}
check("a date, a time and a count can be written the American way or the database way", not read_wrong, read_wrong or f"{len(SAME)} ways")
with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as said:
    folder = Path(folder)
    (folder / "kessler.dat").write_bytes((HERE / "kessler.dat").read_bytes())
    in_a_row = [kessler.request(*x, folder=folder) for x in (("Halloran Yards", ["a guess"]), ("Halloran Yards", [THE_PATTERN]), ("Halloran Yards", [THE_PATTERN, THE_OTHERS]), ("117", "05/15/2025"),
                ("117", "05/15/2025"), ("Dugan Towing", "4 of 4"), ("Walter Boone", "36 of 240"), ("Scenic Parks", "11/03/2024"), ("204", "08/19/2025"), ("Halloran Yards", [THE_PATTERN, THE_OTHERS]))]
    kessler.my_requests(folder)
    in_the_folder = sorted(x.name for x in (folder / "papers").iterdir())
    reread = (folder / "papers" / "halloran_sheets.csv").read_text(encoding="utf-8-sig")
check("there are five requests: a refusal doesn't count, repeating doesn't count, and the sixth isn't granted", in_a_row == [False, False, True, True, True, True, True, True, False, True] and "5 of 5 requests" in said.getvalue(), in_a_row)
check("the files get to the folder in one piece", reread == DRAWER["halloran_sheets.csv"] and "receipts_117.csv" in in_the_folder and "receipts_204.csv" not in in_the_folder, len(in_the_folder))

WHOSE = {"117": "Hargrove", "204": "Grady", "231": "Kemp"}
sheets_ = from_csv(DRAWER["halloran_sheets.csv"])
BADGE = {datetime.strptime(l["night"], "%m/%d/%Y").date(): l["badge"] for l in sheets_}
check("549 sheets came, one per night, with the badge written in eight ways", len(sheets_) == len(BADGE) == 549 and len(set(BADGE.values()) - {""}) == 8, sorted(set(BADGE.values())))
kept = from_csv(of_117["receipts_117.csv"]) + from_csv(of_204["receipts_204.csv"])
PINS = {l["receipt"]: l["pin"] for l in from_csv(DRAWER["fuel_card.csv"])}
check("the papers in the drawer carry no name at all, only the initials", not re.search(r"Neal|Hargrove|Otis|Grady|Bobby|Kemp", str(sheets_) + str(kept) + str(PINS))
      and "cardholder N. H." in str(kept) and "cardholder O. G." in str(kept))
initials = {q: "".join(p[0] for p in n.split()) for q, n in locked.BADGE.items()}
check("the initials only fit one of the three", len(set(initials.values())) == 3 and initials["117"] == "NH", initials)
with_initials = {" ".join(m) for (tab,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'") for l in sql(f"SELECT * FROM {tab}") for x in l
                 for m in re.findall(r"\b([A-Z][a-z]+) (?:[A-Z][a-z]+ )?([A-Z][a-z]+)\b", str(x)) if m[1] != "Hwy" and m[0][0] + m[1][0] in initials.values()}
check("and nobody in the database has the same initials as one of them", not with_initials, with_initials or "")
check("the numbering of the receipts adds up: what is missing from the database is in the drawer",
      sorted([r for r, in sql("SELECT receipt FROM receipts")] + [l["receipt"] for l in kept]) == [f"R{i:02d}" for i in range(1, 37)])

# --------------------------------------------------------------- calendar -----
print("\n== Calendar and clock")
check("the weekdays in the statements are right",
      [d.strftime("%w") for d in (date(2024, 8, 14), date(2024, 11, 3), date(2025, 2, 21), date(2025, 5, 15),
                                  date(2025, 8, 20), date(2025, 9, 27), date(2025, 3, 9), date(2025, 4, 20),
                                  date(2025, 3, 1), date(2025, 10, 2))]
      == ["3", "0", "5", "4", "3", "6", "0", "0", "6", "4"])


def nth_sunday(year, month, which):
    d = date(year, month, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(days=7 * (which - 1))


check("daylight saving time ended on the day of Carol's hike", nth_sunday(2024, 11, 1) == date(2024, 11, 3))
check("and started on the night of Ruth Ann's report", nth_sunday(2025, 3, 2) == date(2025, 3, 9))


def easter(year):
    a, b, d = year % 19, year // 100, year % 100
    e = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    f = (32 + 2 * (b % 4) + 2 * (d // 4) - e - d % 4) % 7
    g = e + f - 7 * ((a + 11 * e + 22 * f) // 451) + 114
    return date(year, g // 31, g % 31 + 1)


check("Easter 2025 was on April 20", easter(2025) == date(2025, 4, 20))
check("Super Bowl Sunday in 2025 was February 9", date(2025, 2, 9).weekday() == 6)

# ---------------------------------------------------------------- the map -----
print("\n== The map of the six points")
center = tuple(sum(p[i] for p in BODY.values()) / 6 for i in (0, 1))
house = PLACE["Boone residence"]
check("the center of the six points falls less than 100 m from Walter's house", km(center, house) < 0.1,
      f"{1000 * km(center, house):.0f} m")
finds = [((la, lo), who) for la, lo, who in sql("SELECT latitude, longitude, handed_in_by FROM trail_finds")]
hillside = [p for p, _ in finds if p[0] < 35.03]
finds_center = tuple(sum(p[i] for p in hillside) / len(hillside) for i in (0, 1))
check("the center of the objects found on the mountainside also falls near his house", km(finds_center, house) < 0.6,
      f"{1000 * km(finds_center, house):.0f} m, {len(hillside)} objects")
luck = random.Random(1)
near = sum(km(tuple(sum(p[i] for p in six) / 6 for i in (0, 1)), house) < 0.5
           for six in (luck.sample(hillside, 6) for _ in range(20000))) / 20000
check("six objects drawn at random often do the same", 0.15 < near < 0.6, f"{100 * near:.0f}% within 500 m")
by_walter = sum(q == "Walter Boone" for _, q in finds)
check("Walter finds a lot of things", by_walter == 36, f"{by_walter} of {len(finds)}")
mornings = [dt(t).hour for t, in sql("SELECT date_time FROM trail_finds WHERE handed_in_by = 'Walter Boone'")]
check("and always early in the morning", set(mornings) <= {6, 7})
close_by = {v: sum(km(p, q) < 0.3 for q, _ in finds) for v, p in BODY.items()}
check("almost all the bodies are where objects are also found", sum(n >= 3 for n in close_by.values()) >= 5, close_by)

# ------------------------------------------------------- what came in dirty ---
print("\n== The dirty data")
raw = sql("SELECT card, date_time, line, stop FROM taps")
l6 = {n: l for n, *l in sql("SELECT night, scheduled_departure, actual_departure, scheduled_arrival, actual_arrival FROM last_trips WHERE line = '6'")}
l9 = {n: l for n, *l in sql("SELECT night, scheduled_departure, actual_departure, scheduled_arrival, actual_arrival FROM last_trips WHERE line = '9'")}
NIGHTS = [date.fromisoformat(n) for n in l6]


def shift(t):
    """The night of a tap: the small hours stay with the day the service started."""
    return (t - timedelta(hours=6)).date()


codes = {l for _, _, l, _ in raw}
new = [t for _, t, l, _ in raw if len(l) == 2 and l != "11"]
old = [t for _, t, l, _ in raw if len(l) == 1]
check("the line changes its code on July 1, 2025", max(old) < "2025-07-01" <= min(new), sorted(codes))
joined = sql("SELECT count(*) FROM taps t JOIN stops s ON s.stop = t.stop AND s.line = t.line")[0][0]
check("and the naive join silently loses rows", 0.1 < 1 - joined / len(raw) < 0.3, len(raw) - joined)
unique = sorted(set(raw), key=lambda x: (x[1], x[0]))
check("there are repeated rows, but few", 0.01 < 1 - len(unique) / len(raw) < 0.02, len(raw) - len(unique))
impossible = {shift(dt(t)) for _, t, l, _ in unique if l.lstrip("0") == "6" and l6[str(shift(dt(t)))][3]
              and dt(t) > dt(f"{shift(dt(t))} {l6[str(shift(dt(t)))][3]}")}
winter = [n for n in NIGHTS if date(2024, 11, 3) <= n < date(2025, 3, 9)]
check("only in the winter does anyone board the 6 after it arrives", impossible <= set(winter), len(impossible))
check("and that happens on almost every night of the winter", len(impossible) > 0.95 * len([n for n in winter if l6[str(n)][3]]),
      f"{min(impossible)} to {max(impossible)}, of {len(winter)}")
CLOCK = (datetime(2024, 11, 3, 2), datetime(2025, 3, 9, 12))
taps = sorted((dt(t) - (60 * MIN if l.lstrip("0") == "6" and CLOCK[0] <= dt(t) < CLOCK[1] else 0 * MIN), l.lstrip("0"), p, x)
              for x, t, l, p in unique)
check("taking one hour off, no boarding comes after the arrival",
      not [1 for t, l, _, _ in taps if l == "6" and l6[str(shift(t))][3] and t > dt(f"{shift(t)} {l6[str(shift(t))][3]}")])
check("cleaning doesn't turn two boardings into one", len(set(taps)) == len(unique), len(taps))
blank = Counter(l for l, in sql("SELECT line FROM last_trips WHERE actual_arrival IS NULL"))
check("blank arrivals on every line", set(blank) == {"2", "4", "6", "9", "11"} and blank["6"] == 12, dict(blank))
check("the night of Marcus is one of them, and the other three aren't",
      [l6[str(FOUR[x])][3] is None for x in FOUR] == [True, False, False, False])

# -------------------------------------------------------- the void in the map -
print("\n== The void")
calls = [(la, lo) for la, lo in sql("SELECT latitude, longitude FROM calls")]
RADIUS = 0.5
when = [dt(t) for t, in sql("SELECT date_time FROM calls")]
dark = [t.hour < 6 or (t.hour, t.minute) >= (21, 30) for t in when]
boardings = Counter(p for _, _, p, _ in taps)
by_day = {p: sum(km(q, x) <= RADIUS for x, e in zip(calls, dark) if not e) for p, q in STOP_AT.items()}
at_night = {p: sum(km(q, x) <= RADIUS for x, e in zip(calls, dark) if e) for p, q in STOP_AT.items()}
share = sum(dark) / len(dark)
check("the stop on Broad at 27th has calls by day and none at night", by_day[END6] >= 25 and at_night[END6] == 0,
      (by_day[END6], at_night[END6]))
total = {p: by_day[p] + at_night[p] for p in STOP_AT}
rank = sorted(total.values(), reverse=True).index(total[END6]) + 1
check("over the whole day it doesn't call any attention", 10 < rank < 50, f"number {rank} of {len(total)} stops")
surprise = {p: (1 - share) ** by_day[p] for p in STOP_AT if at_night[p] == 0}
NEIGHBORS = {p for p, q in STOP_AT.items() if km(q, STOP) < 0.45}
check("only there is the silence of the night a surprise", all(x > 0.005 for p, x in surprise.items() if p not in NEIGHBORS) and surprise[END6] < 1e-5,
      {NAME[p]: f"{x:.1g}" for p, x in surprise.items()})
check("and it is the stop with the most boardings of the night", boardings.most_common(1)[0][0] == END6,
      [(NAME[p], n) for p, n in boardings.most_common(3)])
there = sorted(f"{t:%H:%M}" for t, x in zip(when, calls) if km(STOP, x) <= RADIUS)
check("the calls from there fit outside the guard's shift", "06:00" <= there[0] and there[-1] < "21:30", (there[0], there[-1]))
check("every call and every object fits inside the frame of the map",
      all(34.982 <= p[0] <= 35.080 and -85.385 <= p[1] <= -85.235 for p in calls + [a for a, _ in finds]))
night_calls = [x for x, e in zip(calls, dark) if e]
ring = [sum(a <= km(STOP, x) < b for x in night_calls) / (math.pi * (b * b - a * a)) for a, b in ((0.52, 0.75), (0.95, 1.3))]
check("the edge of the void isn't drawn with a compass", ring[0] < 0.7 * ring[1], [round(x, 1) for x in ring])

# ------------------------------------------------------------------ cards -----
print("\n== The cards")
used = defaultdict(list)
for t, line, stop, card in taps:
    used[card].append((t, line, stop))
cards = {l[0]: l[1:] for l in sql("SELECT * FROM cards")}


def candidates(condition):
    return [x for x, l in cards.items() if condition(x, l)]


def rides(card, line, point):
    return sum(l == line and km(STOP_AT[p], point) < 0.12 for _, l, p in used[card])


def changes(card):
    return sum(y[1] == "9" for y in used[card])


def successor(card):
    """A card issued up to three weeks later, with the same stop and the same line."""
    end = shift(used[card][-1][0])
    home_ = Counter(y[1:] for y in used[card] if y[1] != "9").most_common(1)[0][0]
    return [x for x, l in cards.items() if end < date.fromisoformat(l[2]) <= end + timedelta(days=21) and len(used[x]) >= 10
            and any(y[1] != "9" for y in used[x])
            and Counter(y[1:] for y in used[x] if y[1] != "9").most_common(1)[0][0] == home_]


M = candidates(lambda x, l: x.endswith("0619"))
H = candidates(lambda x, l: l[2] == "2024-10-01")
D = candidates(lambda x, l: x.endswith("0707"))
P = candidates(lambda x, l: l[1] == "Hotel Marlow")
check("there is more than one card for each clue", (len(M), len(H), len(D), len(P)) == (2, 3, 2, 7), (len(M), len(H), len(D), len(P)))
marcus = [x for x in M if rides(x, "6", PLACE["St. Brendan Hospital"])]
hannah = [x for x in H if rides(x, "6", PLACE["Ducky Wash & Dry"])]
denise = [x for x in D if rides(x, "6", PLACE["Corwin Building"])]
peter = sorted((x for x in P if rides(x, "6", PLACE["Hotel Marlow"]) and changes(x) > 20), key=lambda x: used[x][0][0])
check("only one fits in each case, and two for Peter", [len(x) for x in (marcus, hannah, denise, peter)] == [1, 1, 1, 2])
OWNER = {"V1": marcus[0], "V3": hannah[0], "V4": denise[0], "V5": peter[1]}
check("Peter's second card starts when the first one stops",
      shift(used[peter[0]][-1][0]) < date.fromisoformat(cards[peter[1]][2]) <= shift(used[peter[1]][0][0]) and successor(peter[0]) == [peter[1]],
      (peter, f"{used[peter[0]][-1][0]:%m/%d/%y}", cards[peter[1]][2]))
check("the hotel's other cards are still in use until the end of October",
      all(used[x][-1][0].date() > date(2025, 10, 20) for x in P if x not in peter))
last = {}
for v, x in OWNER.items():
    night = [y for y in used[x] if shift(y[0]) == FOUR[v]]
    last[v] = night[-1] if night else None
    check(f"{v}: on the last night got on the 6 and never on the 9", [y[1] for y in night] == ["6"],
          f"{night[0][0]:%m/%d %H:%M} at {NAME[night[0][2]]}")
    later = [y for y in used[x] if shift(y[0]) > FOUR[v]]
    if v == "V3":
        check("Hannah's card is used again after her death", len(later) > 10,
              f"{len(later)} times, from {later[0][0]:%m/%d} to {later[-1][0]:%m/%d}")
        check("always on the 9, always at the stop on Broad at 27th", {y[1:] for y in later} == {("9", START9)})
    else:
        check(f"{v}: the card never shows up again", not later)
junes = [x for x, l in used.items() if len(l) > 300 and {y[1:] for y in l} == {("9", START9)}
         and not any(date(2025, 3, 3) <= y[0].date() <= date(2025, 3, 28) for y in l)
         and l[0][0].date() < date(2025, 2, 1) and l[-1][0].date() > date(2025, 9, 1)]
check("only one card goes quiet exactly while Hannah's is being used", len(junes) == 1 and cards[junes[0]][0] == "senior", junes)

# ---------------------------------------------------------- the last trip -----
print("\n== The nights when the 6 misses the 9")
ORDER6 = {p: o for p, o in sql("SELECT stop, sequence FROM stops WHERE line = '6'")}
written = {date.fromisoformat(n) for n in l6 if l6[n][3] and l6[n][3] > l9[n][1]}


def on_the_last_6(t, line, stop):
    """Was the boarding on the last trip of the 6? It takes about two minutes per stop."""
    n = shift(t)
    return line == "6" and t >= datetime(n.year, n.month, n.day, 22, 35) + 2 * MIN * (ORDER6[stop] - 1)


by_night = defaultdict(lambda: defaultdict(set))           # card -> night -> lines
for x, l in used.items():
    for y in l:
        if y[1] == "9" or on_the_last_6(*y):
            by_night[x][shift(y[0])].add(y[1])
HABIT = {x for x, n in by_night.items() if sum(l == {"6", "9"} for l in n.values()) >= 5}
took = defaultdict(lambda: [0, 0])
for x in HABIT:
    for n, l in by_night[x].items():
        if "6" in l:
            took[n][0] += 1
            took[n][1] += "9" in l
left_blank = [date.fromisoformat(n) for n in l6 if l6[n][3] is None]
inferred = {n for n in left_blank if took[n][1] == 0}
check("on the twelve blank nights, the cards say who missed it", len(inferred) == 2 and FOUR["V1"] in inferred,
      {f"{n:%m/%d/%y}": tuple(took[n]) for n in left_blank})
check("and the answer is clear: three or more on the 6, and nobody or almost everybody on the 9",
      all(took[n][0] >= 3 and (took[n][1] == 0 or took[n][1] >= took[n][0] - 1) for n in left_blank))
MISSED = written | inferred
check("there are 43 in 549 nights", (len(written), len(MISSED), len(NIGHTS)) == (41, 43, 549), f"{100 * len(MISSED) / len(NIGHTS):.1f}%")
check("the four nights are among them", set(FOUR.values()) <= MISSED)
chance4 = math.comb(len(NIGHTS) - 4, len(MISSED) - 4) / math.comb(len(NIGHTS), len(MISSED))
check("by chance, four out of four is almost impossible", chance4 < 1e-4, f"1 in {round(1 / chance4):,}")
official = {v: date.fromisoformat(l[4]) for v, l in VIC.items()}
check("without cleaning the data, only two of the six dates", sum(d in written for d in official.values()) == 2)
check("the 6 never ties with the 9", all(l6[n][3] != l9[n][1] for n in l6))
slack = min(int(l9[n][1][3:]) - int(l6[n][3][3:]) for n in l6 if l6[n][3] and l6[n][3] <= l9[n][1])
check("on good nights there is at least one minute to spare", slack >= 1, slack)
good = [sum(took[n][i] for n in took if n not in MISSED and n not in left_blank) for i in (0, 1)]
bad = [sum(took[n][i] for n in took if n in written) for i in (0, 1)]
check("whoever changes from the 6 to the 9 almost always makes it on good nights", good[1] / good[0] > 0.97, f"{good[1]} of {good[0]}, {len(HABIT)} cards")
check("and never on the late nights", bad[1] == 0, bad[0])
in_winter = [(x, t) for x in HABIT for t, l, _ in ((dt(b[1]), b[2], b[3]) for b in unique if b[0] == x) if l == "6" and shift(t) in winter]
check("without fixing the clock, in the winter every tap on the 6 comes after the 9",
      sum(t > dt(f"{shift(t)} {l9[str(shift(t))][1]}") for _, t in in_winter) > 0.7 * len(in_winter), len(in_winter))
stranded = Counter(n for x in HABIT for n, l in by_night[x].items() if l == {"6"} and n in FOUR.values())
check("on the four nights three were stranded, as on Denise's", set(stranded.values()) == {3}, {f"{k:%m/%d/%y}": v for k, v in stranded.items()})
stopped = {x: shift(l[-1][0]) for x, l in used.items() if len(l) >= 20 and l[-1][1] == "6" and changes(x) >= 5 and shift(l[-1][0]) in MISSED}
no_return = {x for x in stopped if not successor(x)}
check("eight cards stop on a night with a missed connection, and four have a successor", (len(stopped), len(stopped) - len(no_return)) == (8, 4),
      {x: (f"{n:%m/%d/%y}", successor(x)) for x, n in stopped.items()})
check("of the other four, three belong to the victims, and one is Jerome's",
      no_return - {OWNER["V1"], OWNER["V4"], OWNER["V5"]} == {x for x, n in stopped.items() if n == date(2025, 4, 20)} and len(no_return) == 4)
check("Hannah isn't on the list of those who stopped", OWNER["V3"] not in stopped)
reports = {"Olivia": date(2024, 10, 31), "Ben": date(2024, 11, 27), "Ruth Ann": date(2025, 3, 9), "Jerome": date(2025, 4, 20),
           "Priya": date(2025, 6, 12), "Kayla": date(2025, 7, 3)}
SUPER_BOWL = date(2025, 2, 9)
check("six of the seven reports fall on late nights, and the Super Bowl one doesn't", set(reports.values()) <= MISSED and SUPER_BOWL not in MISSED)
check("the nights of Carol and Dennis were normal", not {date(2024, 11, 3), date(2025, 9, 27)} & (MISSED | set(left_blank)))

# -------------------------------------------------------- the lines -----------
print("\n== The lines on the map")
SEEN = {"V1": PLACE["St. Brendan Hospital"], "V3": PLACE["Ducky Wash & Dry"], "V4": PLACE["Corwin Building"],
        "V5": PLACE["Hotel Marlow"], "V2": PLACE["Cravens parking lot"], "V6": PLACE["Rourke & Sewell Hardware"]}


def to_the_line(a, b, p):
    k = math.cos(math.radians(35.03))
    ax, ay, bx, by = [z for q in (a, b) for z in ((q[1] - p[1]) * 111.32 * k, (q[0] - p[0]) * 110.95)]
    f = max(0, min(1, -(ax * (bx - ax) + ay * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(ax + f * (bx - ax), ay + f * (by - ay))


go_by = {v: to_the_line(SEEN[v], BODY[v], STOP) for v in BODY}
check("four lines go by less than 400 m from the stop", all(go_by[v] < 0.4 for v in FOUR),
      {v: round(1000 * d) for v, d in go_by.items()})
check("the other two go by far away", all(go_by[v] > 1 for v in ("V2", "V6")))
shuffled = [max(to_the_line(SEEN[a], BODY[b], STOP) for a, b in zip(FOUR, perm)) for perm in itertools.permutations(FOUR)]
as_good = sum(x <= max(go_by[v] for v in FOUR) + 1e-9 for x in shuffled)
check("but swapping the pairs sometimes does just as well: the line points, it doesn't prove", as_good >= 1, f"{as_good} of 24 combinations")
homes = {n: (la, lo) for n, la, lo in sql("SELECT name, home_latitude, home_longitude FROM missing_persons WHERE outcome = 'found dead'")}
check("five of the six homes are on the mountainside or close to it", sum(km(p, house) < 3.1 for p in homes.values()) == 5,
      {n: round(km(p, house), 1) for n, p in homes.items()})
check("66 missing persons, 60 found alive",
      Counter(d == "found dead" for d, in sql("SELECT outcome FROM missing_persons")) == {False: 60, True: 6})
names = Counter(n for n, in sql("SELECT name FROM missing_persons"))
check("no repeated name among the missing persons", max(names.values()) == 1, names.most_common(1))

# --------------------------------------------------------- the pickup ---------
print("\n== The sheets")
check("three of the five companies covered the name, and the other two didn't",
      {v for v, in sql("SELECT DISTINCT vehicle FROM vehicle_trips WHERE driver = '[covered]'")} == {"HY-2", "SB-1", "RL-3"}
      and sql("SELECT count(*) FROM companies WHERE how_recorded LIKE '%came covered%'")[0][0] == 3
      and not sql("SELECT 1 FROM vehicle_trips WHERE vehicle IN ('DT-1', 'SP-4') AND driver NOT IN ('C. Dugan', 'Dugan', 'Cal D.', 'L. Tate', 'Tate', 'M. Osei', 'Osei') LIMIT 1"))


def signed(q, vehicle, left):
    """At the yard, 117, 0117 and HY-117 are the same person, and the night's sheet is the one that says so; blank is a sheet with no number."""
    if vehicle == "HY-2":
        return WHOSE.get(BADGE[night_of(dt(left))][-3:], "")
    return {"D.": "Dugan"}.get(q.split()[-1], q.split()[-1])


def sheet_of(vehicle):
    return [(signed(q, vehicle, a), dt(a), dt(b), round(o2 - o1, 1), m.strip().lower(), o1, o2) for q, a, b, o1, o2, m in
            sql("SELECT driver, left_at, returned_at, odometer_out, odometer_in, reason FROM vehicle_trips WHERE vehicle = ? ORDER BY left_at", vehicle)]


uncorrected = {v: sheet_of(v) for v, in sql("SELECT DISTINCT vehicle FROM vehicle_trips")}
wrong = {v: [i for i, (a, b) in enumerate(zip(l, l[1:])) if b[5] < a[6]] for v, l in uncorrected.items()}
check("eleven odometer readings were copied wrong", {v: len(i) for v, i in wrong.items() if i} == {"HY-2": 6, "DT-1": 5}, sum(map(len, wrong.values())))
swapped = [(uncorrected[v][i][6], uncorrected[v][i + 1][5]) for v in wrong for i in wrong[v]]
check("they are the same digits, with two of them swapped", all(sum(x != y for x, y in zip(f"{a:.1f}", f"{b:.1f}")) in (2, 3) and a > b for a, b in swapped))
check("the most blatant one is the patrol the solution mentions", max(uncorrected["HY-2"][i][3] for i in wrong["HY-2"]) == 451.7)
# the fix: the reading on the next row is the one that counts
vehicles = {v: [(*s_[:3], round(l[i + 1][5] - s_[5], 1), s_[4], s_[5], l[i + 1][5]) if i in wrong[v] else s_ for i, s_ in enumerate(l)] for v, l in uncorrected.items()}


def gaps(listed):
    """(night, return of one, departure of the next, miles nobody wrote down)"""
    return [(night_of(a[1]), a[2], b[1], round(b[5] - a[6], 1)) for a, b in zip(listed, listed[1:]) if round(b[5] - a[6], 1) != 0]


check("once fixed, no odometer runs backwards and no trip starts before the previous one ends",
      all(x[3] > 0 for l in vehicles.values() for x in gaps(l)) and all(a[2] <= b[1] for l in vehicles.values() for a, b in zip(l, l[1:])))
trips = vehicles["HY-2"]
check("none of the mistakes falls between the patrols that measure the night", all(uncorrected["HY-2"][i][1].hour in (3, 4, 5) for i in wrong["HY-2"]))
sheet = {}
for s in trips:
    sheet.setdefault(night_of(s[1]), s[0])
names_by_day = {(q, n.weekday() < 2) for n, q in sheet.items() if q}
check("204 only on Mondays and Tuesdays, 117 and 231 on the other days", names_by_day == {("Grady", True), ("Hargrove", False), ("Kemp", False)})
kemp = sorted(n for n, q in sheet.items() if q == "Kemp")
check("231 covered two weeks of July", (kemp[0], kemp[-1], len(kemp)) == (date(2025, 7, 16), date(2025, 7, 27), 10), (kemp[0], kemp[-1]))
no_name = {n for n, q in sheet.items() if not q}
check("26 sheets with no number, and Marcus's is one of them", len(no_name) == 26 and no_name & set(FOUR.values()) == {FOUR["V1"]})
check("all the rows of one night have the same guard", all(s[0] == sheet[night_of(s[1])] for s in trips))
SWAPS = {date(2025, 8, 5), date(2025, 8, 12), date(2025, 8, 19)}
guard = {n: "Hargrove" if n in SWAPS else q or ("Grady" if n.weekday() < 2 else "Hargrove") for n, q in sheet.items()}

print("\n== The pickup")
before, after = {}, {}
for s in trips:
    n = night_of(s[1])
    if s[1] < datetime(n.year, n.month, n.day, 23, 10):
        before[n] = s[6]
    if s[1] >= datetime(n.year, n.month, n.day) + timedelta(hours=24, minutes=20):
        after.setdefault(n, s[5])
drove = {n: round(after[n] - before[n], 1) for n in before if n in after}
far = {n for n, m in drove.items() if m > 2}
short = {n for n, m in drove.items() if 0.3 <= m <= 1}
check("nothing falls right on the cut lines", not [m for m in drove.values() if 0.2 < m < 0.3 or 1 < m < 1.2 or 1.9 < m < 2.2])
check("on the four nights the pickup went a long way between the patrols", set(FOUR.values()) <= far, {v: drove[n] for v, n in FOUR.items()})
check("by the miles alone, it goes out more on ordinary nights", (len(far & MISSED), len(far - MISSED), len(short & MISSED), len(short - MISSED)) == (12, 16, 7, 15),
      f"{len(drove)} nights measured")
check("all 43 nights with a missed connection can be measured", MISSED <= set(drove))
went_out = far | short


def tally(who, missed):
    nights = [n for n in drove if (guard[n] == "Hargrove") == who and (n in MISSED) == missed]
    return sum(n in went_out for n in nights), len(nights)


CROSS = {(q, p): tally(q, p) for q in (True, False) for p in (True, False)}
check("with 117, the pickup goes out when the connection fails", CROSS[True, True] == (18, 29) and CROSS[True, False] == (27, 352), CROSS)
unadjusted = [n for n in MISSED if guard[n] == "Hargrove" and n != FOUR["V5"]]
check("without correcting Peter's night it comes out as 17 of 28", (sum(n in went_out for n in unadjusted), len(unadjusted)) == (17, 28))
check("with the other guards, it doesn't", CROSS[False, True] == (1, 14) and CROSS[False, False] == (4, 145))
(a_, n_a), (b_, n_b) = CROSS[True, True], CROSS[True, False]
his_chance = sum(math.comb(a_ + b_, k) * math.comb(n_a + n_b - a_ - b_, n_a - k) for k in range(a_, n_a + 1)) / math.comb(n_a + n_b, n_a)
check("and that isn't chance", his_chance < 1e-9, f"{his_chance:.0e}")
check("it doesn't even need the four deaths: the other 14 are enough", sum(math.comb(a_ - 4 + b_, k) * math.comb(n_a + n_b - 4 - (a_ - 4 + b_), n_a - 4 - k)
      for k in range(a_ - 4, n_a - 3)) / math.comb(n_a + n_b - 4, n_a - 4) < 1e-6)
from_the_yard = {q: n for q, n in reports.items() if q != "Kayla"}
check("five of the reports are about the yard's pickup, and Kayla's isn't", set(from_the_yard.values()) <= went_out and drove[reports["Kayla"]] == 0)
LABOR = date(2025, 9, 1)
check("on the nights of the Super Bowl and Labor Day it didn't leave its spot, and the 6 arrived on time", drove[SUPER_BOWL] == drove[LABOR] == 0 and LABOR not in MISSED)
of_the_night = defaultdict(list)
for s in trips:
    of_the_night[night_of(s[1])].append(s)
hole = {n: m for n, _, b, m in gaps(trips) if night_of(b) == n and m > 1.9 and n in FOUR.values()}
check("on two of the nights the miles are only in the odometer", hole == {FOUR["V1"]: 8.1, FOUR["V3"]: 4.2}, hole)
v1 = [s for s in of_the_night[FOUR["V1"]]]
check("the sheet for the night of Marcus looks empty", all(s[4] == "patrol" and s[3] <= 1.8 for s in v1) and len(v1) == 4)
v3 = next(s for s in of_the_night[FOUR["V3"]] if s[1].hour == 23)
check("the sheet for the night of Hannah has a patrol at the time of the text", v3[1] < datetime(2025, 2, 21, 23, 44) < v3[2] and v3[3] <= 1.8,
      f"{v3[1]:%H:%M} to {v3[2]:%H:%M}, {v3[3]}")
extras = [s for s in trips if s[4] == "patrol" and s[3] <= 1.8 and s[1].hour == 23]
check("patrols at that hour exist on other nights", len({night_of(s[1]) for s in extras}) > 25, len(extras))
s4 = next(s for s in of_the_night[FOUR["V4"]] if s[4] == "dinner")
s5 = next(s for s in of_the_night[FOUR["V5"]] if s[1].hour == 23)
check("the one for the night of Peter has somebody else's number", s5[0] == "Grady" and s5[3] == 5.8, f"{s5[1]:%H:%M} to {s5[2]:%H:%M}")
ROUND_TRIP = {"V1": 7.1, "V3": 3.5, "V4": 56.1, "V5": 5.0}              # the shortest way, by road, on the OpenStreetMap network
MILES = {"V1": 8.1, "V3": 4.2, "V4": s4[3], "V5": s5[3]}
check("the miles fit the trip, with a margin and without matching exactly", all(0.5 < MILES[v] - ROUND_TRIP[v] < 1.5 for v in FOUR),
      {v: round(MILES[v] - ROUND_TRIP[v], 1) for v in FOUR})
forgotten = [x for x in gaps(trips) if night_of(x[2]) == x[0] and 1.1 < x[3] < 1.9]
check("forgetting a patrol isn't rare", len(forgotten) >= 20, len(forgotten))
patrols = [s for s in trips if s[4] == "patrol" and 1.1 <= s[3] <= 1.9]
check("the ordinary patrol is from 1.2 to 1.8 miles", len(patrols) > 2000 and min(s[3] for s in patrols) >= 1.2 and max(s[3] for s in patrols) <= 1.8, len(patrols))

manner = defaultdict(list)
for s in patrols:
    manner[night_of(s[1])].append((s[3], (s[2] - s[1]) / MIN))
mean = {n: tuple(sum(y[i] for y in l) / len(l) for i in (0, 1)) for n, l in manner.items()}
grady = {n: m for n, m in mean.items() if sheet[n] == "Grady"}
check("the three slowest nights of 204 are three Tuesdays in August", set(sorted(grady, key=lambda n: -grady[n][1])[:3]) == SWAPS, len(grady))
check("and they are also the three with the longest patrols", set(sorted(grady, key=lambda n: -grady[n][0])[:3]) == SWAPS)
neal = [m for n, m in mean.items() if sheet[n] == "Hargrove"]
check("on them the manner is the other guard's", all(grady[n][0] >= min(m[0] for m in neal) and grady[n][1] >= min(m[1] for m in neal) for n in SWAPS))
by_grady = [m for n, m in grady.items() if n not in SWAPS]
check("the patrols on the night of Marcus are also the length of 117's", mean[FOUR["V1"]][0] > max(m[0] for m in by_grady) and mean[FOUR["V1"]][1] > max(m[1] for m in by_grady),
      tuple(round(x, 2) for x in mean[FOUR["V1"]]))

print("\n== The tow truck and the others")
tow = vehicles["DT-1"]
late = {night_of(s[1]) for s in tow if s[1].hour == 23 and s[1].minute >= 40}
check("the tow truck goes out near midnight on all four nights", set(FOUR.values()) <= late)
base = len(late & MISSED) / len(MISSED), len(late - MISSED) / (len(NIGHTS) - len(MISSED))
check("and on more than a quarter of all of them, with or without a missed connection", all(0.2 < b < 0.35 for b in base) and abs(base[0] - base[1]) < 0.05,
      f"{len(late)} of {len(NIGHTS)}; {base[0]:.0%} and {base[1]:.0%}")
GARAGE = PLACE["Dugan Towing"]
CAL = {v: next(s for s in tow if night_of(s[1]) == n and s[1].hour == 23) for v, n in FOUR.items()}
floor = {v: (km(GARAGE, STOP) + km(STOP, BODY[v]) + km(BODY[v], GARAGE)) / 1.609344 for v in FOUR}
check("by the miles, only the night of Peter excludes him: the rival is a real one", [CAL[v][3] >= floor[v] + 2 for v in FOUR] == [True, True, True, False],
      {v: (CAL[v][3], round(floor[v], 1)) for v in FOUR})
check("on the nights of Hannah and Denise he leaves after the text", CAL["V3"][1] > datetime(2025, 2, 21, 23, 44) and CAL["V4"][1] > datetime(2025, 5, 15, 23, 46),
      [f"{CAL[v][1]:%H:%M}" for v in ("V3", "V4")])
check("and the garage is more than two miles from the stop", km(GARAGE, STOP) / 1.609344 > 2, round(km(GARAGE, STOP) / 1.609344, 1))


def tow_on_the_street(n):
    end = datetime(n.year, n.month, n.day, 23, 59)
    return [s for s in tow if s[1] <= end and s[2] >= end - 17 * MIN]


on_the_street = {q for q, n in reports.items() if tow_on_the_street(n)}
check("on Kayla's night and on Super Bowl night the one on the street was the tow truck", "Kayla" in on_the_street and bool(tow_on_the_street(SUPER_BOWL)), sorted(on_the_street))
check("on Ben's, Jerome's and Priya's it was in the garage", on_the_street == {"Olivia", "Ruth Ann", "Kayla"})
park = vehicles["SP-4"]
check("the park pickup is never out after 22:30", max((s[2].hour, s[2].minute) for s in park) < (22, 30))
park_days = {x[0] for x in gaps(park)}
check("it runs during the day on many dates, but not after the four nights", 0.3 < len(park_days) / len(park) < 0.6 and not park_days & set(FOUR.values()))
van = [s for s in vehicles["SB-1"] if night_of(s[1]) == LABOR and s[1].hour == 23]
check("the blue van on Labor Day was the hospital's", len(van) == 1 and "At night it's always Diego Ruiz" in take("St. Brendan Hospital", "09/01/2025")[1], f"{van[0][1]:%H:%M} to {van[0][2]:%H:%M}")
check("the hospital van is always back by 23:42, and the laundry van only leaves after 4:20",
      max(f"{s[2]:%H:%M}" for s in vehicles["SB-1"]) == "23:42" and min(f"{s[1]:%H:%M}" for s in vehicles["RL-3"]) == "04:20")

# ------------------------------------------------- receipts and time zone ----
print("\n== Receipts and time zone")
rec = [(p, l, city, paper(t), i, how.replace("[covered]", PINS.get(r, ""))) for r, p, l, city, t, i, how in
       sql("SELECT receipt, person, store, city, printed, items, payment FROM receipts")]
check("in the database, the PINs are covered, and they are the eleven on the statement", {r for r, in sql("SELECT receipt FROM receipts WHERE payment LIKE '%PIN [covered]'")} == set(PINS)
      and not sql("SELECT 1 FROM receipts WHERE payment LIKE '%PIN _%' AND payment NOT LIKE '%[covered]'") and len(PINS) == 11)
rec += [(l["person"], l["store"], l["city"], paper(l["printed"]), l["items"], l["payment"]) for l in kept]
HOUR = timedelta(hours=1)
w = next(r for r in rec if r[0] == "Walter Boone" and r[3].date() == FOUR["V3"])
text_h = datetime(2025, 2, 21, 23, 44)
check("read without the time zone, there is time to spare for Walter to come back", w[3] + 35 * MIN < text_h, w[3])
check("with the time zone, he pays in Kimball after her text", w[3] + HOUR > text_h, w[3] + HOUR)
speed = 27.3 / ((w[3] + HOUR - text_h) / HOUR)
check("and the trip would be impossible", speed > 100, f"{speed:.0f} miles per hour")
other_fridays = [r[3] for r in rec if r[0] == "Walter Boone" and r is not w]
check("the other five receipts are from Fridays, at the same time", len(other_fridays) == 5 and all(t.weekday() == 4 and "22:49" <= f"{t:%H:%M}" <= "22:55" for t in other_fridays))
n_ = next(r for r in rec if r[0] == "guard, badge 117" and r[3].date() == FOUR["V4"])
check("read without the time zone, 117's receipt is an alibi, and it doesn't fit his own sheet", (n_[3] - s4[1]) / MIN < 15,
      f"left at {s4[1]:%H:%M}, paid at {n_[3]:%H:%M}")
check("with the time zone, everything fits: mountainside, road and receipt", s4[1] + 60 * MIN < n_[3] + HOUR < s4[2] - 30 * MIN,
      f"{s4[1]:%H:%M} -> {n_[3] + HOUR:%H:%M} -> {s4[2]:%H:%M}, {s4[3]} miles")
check("the miles alone don't accuse him: going to Kimball and back is almost the same", 54.6 < s4[3] < 54.6 + 3, f"{s4[3]}")
tap = last["V4"][0]
check("the text read in Nashville at 22:46 is from 23:46 here",
      tap > datetime(2025, 5, 15, 22, 46) and dt(f"2025-05-15 {l6['2025-05-15'][3]}") < datetime(2025, 5, 15, 23, 46) < s4[1],
      f"boarding {tap:%H:%M}, arrival {l6['2025-05-15'][3]}, pickup leaves {s4[1]:%H:%M}")
check("every diesel receipt for the tow truck falls inside a trip in the notebook",
      all(any(s[1] <= r[3] <= s[2] for s in tow) for r in rec if r[0] == "Cal Dugan"))
pins = [(night_of(r[3]), r[5].split("PIN ")[1]) for r in rec if "PIN " in r[5]]
pin_owner = {"4471": "Hargrove", "2068": "Grady"}
different = [(n, x, sheet[n]) for n, x in pins if sheet[n] != pin_owner[x]]
check("the fuel PIN only disagrees with the sheet on August 19", different == [(FOUR["V5"], "4471", "Grady")], f"{len(pins)} slips")
check("the PIN doesn't say whose it is, and shows up seven times with one and three with the other",
      Counter(sheet[n] for n, _ in pins if n != FOUR["V5"]) == {"Hargrove": 7, "Grady": 3} and not re.search(r"Hargrove|Grady|Kemp", " ".join(r[5] for r in rec)))
check("each fuel receipt falls inside a trip on the sheet",
      all(any(s[1] <= r[3] <= s[2] and s[4] == "fuel" for s in of_the_night[night_of(r[3])]) for r in rec if r[0] == "Halloran Yards"))
otis = sorted(r[3] for r in rec if r[0] == "guard, badge 204")
check("204 was at the hospital while the pickup was moving", otis[0] < s5[2] and otis[1] > s5[2], otis[:2])
grant = sorted((r[3], r[1]) for r in rec if r[0] == "Grant Sewell" and r[3].date() >= date(2025, 9, 27))
check("Grant was at the foot of the mountain that night, and at the register's office before the body was found",
      [(f"{q:%d %H:%M}", l) for q, l in grant] == [("27 21:52", "Scenic Gas"), ("29 09:06", "County Register's Office")] and grant[1][0].date() < date.fromisoformat(VIC["V6"][5]))
check("he lives near the store, and far from the gas station", km(PLACE["Sewell residence"], PLACE["Rourke & Sewell Hardware"]) < 1 and km(PLACE["Sewell residence"], PLACE["Scenic Gas"]) > 8)
trent = next(r for r in rec if r[0] == "Trent Voss")
check("the bar's receipt rules Trent out", trent[1] == "The Lamplighter" and "6:00 PM to 2:00 AM" in trent[4] and trent[3] == datetime(2025, 9, 28, 2, 20))

# ------------------------------------------------ Carol and Dennis ----------
print("\n== The other two")
had = defaultdict(dict)
for v, item, note in sql("SELECT * FROM belongings"):
    had[v][item] = note
check("the bus card is missing on five, and only Carol has hers",
      [v for v in had if any("bus card" in i for i in had[v])] == ["V2"])
check("only two bodies are without a watch", [v for v in sorted(had) if not any("watch" in i for i in had[v])] == ["V1", "V6"])
check("only Carol's boots have mud", [v for v in sorted(had) if any("mud" in o for o in had[v].values())] == ["V2"])
tate = next(r for r in sql("SELECT left_at, returned_at FROM vehicle_trips WHERE vehicle = 'SP-4' AND left_at LIKE '2024-11-03%'"))
check("the park pickup was out at 18:10 on November 3", tate[0][11:] < "18:10" < tate[1][11:], tate)
amber = [e for e in sql("SELECT company FROM companies WHERE description LIKE '%amber light%'")]
check("three companies have a white truck with an amber light", len(amber) == 3)

# ------------------------------------------------- only with the statements ---
print("\n== Only with the statements")
said_by = {p: t for p, t in sql("SELECT person, text FROM statements")}
everything = " ".join(said_by.values())
check("there are 39 statements", len(said_by) == 39)
hidden = r"Neal|Hargrove|Otis|Grady|Kemp|Halloran|\b[Gg]uards?\b|security|booth|Grant|Sewell|partner"
check("no statement talks about the guards, the yard or the partner", not re.search(hidden, everything) and not set(said_by) & {"Neal Hargrove", "Otis Grady", "Bobby Kemp", "Grant Sewell"},
      re.findall(hidden, everything) or "")
check("and neither does the guide", not re.search(hidden, (HERE / "README.md").read_text(encoding="utf-8")), re.findall(hidden, (HERE / "README.md").read_text(encoding="utf-8")) or "")
TIPS = ("Olivia Tran", "Ben Castellano", "Ruth Ann Mabry", "Priya Raman", "Jerome Fields", "Kayla Brooks", "Dale Purvis", "Wendy Sparks")
check("and no tip describes the driver's uniform, embroidery or badge", not re.search(r"uniform|embroider|company|badge", " ".join(said_by[p] for p in TIPS)))
check("nobody says that they got or gave away a card", not [p for p, t in said_by.items() if re.search(r"cigar box|lost and found|was given|gave (?:me|her|him|them) a", t)])
check("June doesn't talk about people being stranded, or about Broad", not re.search(r"strand|on foot|\bride|fail|miss|Broad", said_by["June Albright"]))
check("nobody explains the connection", not re.search(r"line 6|line 9|the 6 |the 9 |connect|(?<!-)five minutes", everything), re.findall(r"line 6|line 9|the 6 |the 9 |connect|(?<!-)five minutes", everything) or "")
check("nobody talks about a time zone or another town's clock", not re.search(r"time zone|(?:an|one) hour (?:behind|earlier|less|ahead)|earlier here|later there", everything, re.I))
check("neither the medical examiner nor the ranger says what to look at", not re.search(r"shoe|\bsoles?\b|calendar|daylight|clock", said_by["Dr. Helen Zhou"] + said_by["Dana Pruitt"]))

# ------------------------------------------------------------- texts ---------
print("\n== Texts")


def text(name):
    return (HERE / name).read_text(encoding="utf-8")


def hour(t):
    return t if isinstance(t, str) else f"{t:%H:%M}"


def day(n):
    return f"{n:%B} {n.day}, {n.year}"


guide = text("README.md")
SHORT = {"V1": "Marcus", "V3": "Hannah", "V4": "Denise", "V5": "Peter"}
HAMILTON = next(p for p in STOP_AT if NAME[p] == "Hamilton Ave / Wert St")
near_finds = sum(km(PLACE["Cravens parking lot"], p) <= RADIUS for p, _ in finds)
marlow = [t for t, x in zip(when, calls) if km(PLACE["Hotel Marlow"], x) <= RADIUS]
friday4 = sum(t.weekday() == 4 for t, l, _, _ in taps if l == "4")
friday4_lost = sum(dt(t).weekday() == 4 for _, t, l, _ in raw if l == "4")
friday4_repeated = sum(dt(t).weekday() == 4 for _, t, l, _ in raw if l.lstrip("0") == "4")
by_place = Counter({l: sum(km(q, x) <= RADIUS for x in calls) for l, q in PLACE.items()}).most_common()
place_at_night = {l: sum(km(q, x) <= RADIUS for x, t in zip(calls, when) if t.hour >= 22 or t.hour < 4) for l, q in PLACE.items()}
no_calls = {l for l, n in place_at_night.items() if n == 0}
around = {l: sum(n for p, n in boardings.items() if km(PLACE[l], STOP_AT[p]) <= RADIUS) for l in PLACE}
on_the_6 = {v: [n for x in ([*peter] if v == "V5" else [OWNER[v]]) for n, l in by_night[x].items() if "6" in l] for v in FOUR}
each_1 = round(1 / math.prod(len([n for n in d if n in MISSED]) / len(d) for d in on_the_6.values()), -2)
lin = [f"{round(1000 * go_by[v], -1):.0f}" for v in FOUR]
kiosk, yard = (dict(by_place)[x] for x in ("June's Kiosk", "Halloran Yards"))
MANNER = {q: [sum(s_[i] for s_ in l) / len(l) for i in (0, 1)] for q in ("Grady", "Hargrove") for l in
          [[(s[3], (s[2] - s[1]) / MIN) for s in patrols if s[0] == q]]}
sentences = {
    "impossible nights": f"**{len(impossible)} nights**",
    "rows lost in the join": f"loses {len(raw) - joined:,} rows", "repeated rows": f"| {len(raw) - len(unique)} rows equal",
    "blank arrivals": f"| {sum(blank.values())} rows, {blank['6']} of them on line 6", "taps": f"# {len(taps):,}",
    "the join that loses": f"came out with {joined:,} rows",
    "center of the six points": f"**{round(1000 * km(center, house), -1):.0f} meters**",
    "Walter's objects": f"**{by_walter} of the {len(finds)} objects**", "objects on the mountainside": f"# {len(hillside)} of the {len(finds)}",
    "late nights": f"**{len(MISSED)} of {len(NIGHTS)} nights**", "written nights": f"**{len(written)} nights**",
    "chance": f"**{round(1 / chance4):,}**", "chance among each one's nights": f"**{each_1:,.0f}**",
    "who has the habit": f"**{len(HABIT)} passengers**", "on good nights": f"**{100 * good[1] / good[0]:.0f}%** of the time",
    "on the missed nights": f"none of the {bad[0]}**",
    "the other blank night": f"and {day(*(inferred - {FOUR['V1']}))}. On the first",
    **{f"last boarding of {v}": f"| {OWNER[v]} | {day(shift(last[v][0]))}, {hour(last[v][0])} | {NAME[last[v][2]]} |" for v in FOUR},
    **{f"buses on the night of {v}": f"| {day(n)}, {SHORT[v]} | {l6[str(n)][3] or '*blank*'} | {l9[str(n)][1]} |"
       for v, n in FOUR.items()},
    **{f"calls at {NAME[p]}": f"| {b}{NAME[p]}{b} | {b}{n:,}{b} | {by_day[p]} | {b}{at_night[p]}{b} |"
       for p, n in boardings.most_common(6) for b in ["**" if p == END6 else ""]},
    "calls by day at the stop": f"there are {by_day[END6]} calls to 911 by day", "the total for the stop": f"at 27th has {total[END6]}, like",
    "the zero that is chance": f"with {by_day[HAMILTON]} by day that happens by chance {100 * surprise[HAMILTON]:.0f}% of the time",
    "the zero that isn't": f"With {by_day[END6]} by day, the chance of not having a single one at night is **{1e6 * surprise[END6]:.0f} in a million**",
    "the share of the night": f"{100 * share:.0f}% of the calls are from those hours",
    "hours of silence": f"is from {there[-1]}, and the first one of the morning, from {there[0].lstrip('0')}",
    "the lines on the map": "{}, {}, {} and {} meters".format(*lin), "swapped pairs": f"{as_good} of the 24 combinations",
    "long nights": f"| more than 2 | {len(far & MISSED)} | **{len(far - MISSED)}** |", "short nights": f"| from 0.3 to 1 | {len(short & MISSED)} | **{len(short - MISSED)}** |",
    "nights measured": f"On the other {len(set(drove) - MISSED)} |", "nights with no measure": f"On {len(NIGHTS) - len(drove)} nights it can't be measured",
    "the calculation that decides": f"| **117** | **{a_} of {n_a}**, or {100 * a_ / n_a:.0f}% | {b_} of {n_b}, or {100 * b_ / n_b:.0f}% |",
    "the other guards": "| 204 and 231 | {} of {} | {} of {}, or {:.0f}% |".format(*CROSS[False, True], *CROSS[False, False], 100 * CROSS[False, False][0] / CROSS[False, False][1]),
    "how many times more": "**eight times** more common" if 7.5 < (a_ / n_a) / (b_ / n_b) < 8.5 else "?", "nights with no death": f"**of the {a_} nights, {a_ - 4} have no death at all**",
    "sheets with no number": f"On {len(no_name)} Halloran Yards nights", "nights of 204": f"**{len(grady)} nights** with the number 204",
    "the calculation in the request": "That is **{} of {}** with people on foot on the sidewalk, and **{} of {}** on the other nights".format(a_ + CROSS[False, True][0], n_a + CROSS[False, True][1], b_ + CROSS[False, False][0], n_b + CROSS[False, False][1]),
    "each one's manner": f"204 does {MANNER['Grady'][0]:.2f} miles in {MANNER['Grady'][1]:.0f} minutes. 117 does {MANNER['Hargrove'][0]:.2f} in {MANNER['Hargrove'][1]:.0f}",
    "the manner on the night of Marcus": f"**Marcus**: {mean[FOUR['V1']][0]:.2f} miles in {mean[FOUR['V1']][1]:.0f} minutes",
    **{f"miles on the night of {v}": f"| {SHORT[v]} | {drove[n]:.1f} |" for v, n in FOUR.items()},
    "center of the four": f"some **{round(1000 * km(tuple(sum(BODY[v][i] for v in FOUR) / 4 for i in (0, 1)), house), -1):.0f} meters** from the house",
    "highway tows": "there are **seven tows** on the highway" if sum(s[3] > 57.4 for s in tow) == 7 else "?",
    "tow truck": f"**{len(late)} of the {len(NIGHTS)} nights**, {100 * len(late) / len(NIGHTS):.0f}% of the time",
    "tow truck and connection": f"on {len(late & MISSED)} of {len(MISSED)}. On the others, on {len(late - MISSED)} of {len(NIGHTS) - len(MISSED)}",
    "tow truck coincidence": f"one in {round(math.comb(len(NIGHTS), 4) / math.comb(len(late), 4))}", "tow truck on the others": f"on {len(late) - 4} more",
    **{f"the tow truck on {v}": f"| {SHORT[v]} | {hour(CAL[v][1])} | {m} | {CAL[v][3]:.1f} | {floor[v]:.1f} |"
       for v, m in (("V1", "*there is none*"), ("V3", "23:44"), ("V4", "23:46"), ("V5", "*there is none*"))},
    **{f"report from {q}": f"| {day(n)} | yes | {f'**{drove[n]:.1f}**' if drove[n] > 1 or not drove[n] else f'{drove[n]:.1f}'}" for q, n in reports.items()},
    **{f"the tow truck on the night of {q}": f"left at {hour(next(s[1] for s in tow if night_of(s[1]) == n and s[1].hour == 23))}" for q, n in (("Kayla", reports["Kayla"]), ("Ruth Ann", reports["Ruth Ann"]), ("Dale", SUPER_BOWL))},
    "the Labor Day van": f"from {hour(van[0][1])} to {hour(van[0][2])}", "Wendy's report": f"| {day(LABOR)} | **no** | **0.0** |",
    "Dale's report": f"| {day(SUPER_BOWL)} | **no** | **0.0** |",
    "uses of Hannah's card": f"**{sum(shift(y[0]) > FOUR['V3'] for y in used[OWNER['V3']])} times**",
    "June's card": f"card {junes[0]}", "Peter's cards": f"**{peter[0]}** stops on March 11, 2025, and **{peter[1]}**",
    "fuel slips": "On the other ten slips" if len(pins) == 11 else "?",
    "points in Tableau": f"# {len(calls) + len(taps) + len(finds):,}",
    "click: hotel": f"**{len(marlow)}** calls, **{place_at_night['Hotel Marlow']}** between 22:00 and 4:00",
    "click: park": f"**{near_finds}** objects, **{sum(km(PLACE['Cravens parking lot'], p) <= RADIUS and q == 'Walter Boone' for p, q in finds)}** from Walter",
    "click: buses": f"**{friday4}** boardings", "click: wrong answers": f"{friday4_lost} is the answer of whoever lost the code `04`, and {friday4_repeated}, of whoever",
    "click: sheriff": f"**{by_place[0][0]}: {by_place[0][1]}**",
    "the other end of the list": f"have {kiosk} and {yard} calls in the whole day, and **zero** at night, with {around['Halloran Yards']:,} boardings around",
}
if not sol:
    check("the solution exists", False)
mistaken = [f"{n} = {v}" for n, v in sentences.items() if v not in sol]
check("the numbers in the solution are the ones in the database", not mistaken, "; ".join(mistaken) or f"{len(sentences)} sentences")
quoted = {p: q for p, q in {
    "Rosa Delgado": ["under the whale"], "Earl Simmons": ["in front of the neon duck"], "Tasha Reed": ["at the door of the old piano factory"], "Samuel Price": ["about forty minutes", "midnight round for Wednesday the 20th"],
    "Robert Whitfield": ["that rock that faces west", "sits up there until six sharp and is back at the car by seven, with light to spare"], "Kelly Rourke": ["I talked to him on Saturday, at seven thirty. He was still at the store"],
    "Monica Okafor": ["Found a ride"], "Kayla Brooks": ["chain swinging in the back"], "Dale Purvis": ["I'd been drinking"], "Curtis Bell": ["I just heard an engine start"], "Cal Dugan": ["at midnight the bars empty out"],
    "Renata Prado": ["three memos about the night"], "Dana Pruitt": ["et leaves on the edge", "you get everybody's"], "Dr. Helen Zhou": ["the lack of an answer"],
    "Det. Paul Renner": ["He found two of the bodies.", "Five of the six victims lived within minutes of him.", "That leaves time to spare."]}.items()}
misquoted = [(p, q) for p, l in quoted.items() for q in l if q not in said_by[p] or q not in sol]
check("the quotes in the solution are what the people said", not misquoted, misquoted or f"{sum(map(len, quoted.values()))} quotes")
check("at night, only the stop and the mountain have no calls", no_calls - {"June's Kiosk", "Halloran Yards"} <= {"Cravens parking lot", "Sunset Rock", "Boone residence"}
      and {"June's Kiosk", "Halloran Yards"} <= no_calls, no_calls)
check("and on the mountain nobody boards", all(around[l] == 0 for l in no_calls - {"June's Kiosk", "Halloran Yards"}))
check("the first on the sheriff's list wins by a margin", by_place[0][1] > by_place[1][1] + 3, by_place[:3])
check("the three answers for line 4 are different", len({friday4, friday4_lost, friday4_repeated}) == 3, (friday4, friday4_lost, friday4_repeated))
check("every card mentioned in the solution exists", set(re.findall(r"\b\d{4}-\d{4}\b", sol)) - {"2024-2025"} <= set(cards))
RECEIPTS = {r for r, in sql("SELECT receipt FROM receipts")} | {l["receipt"] for l in kept}
BAIT = "R44"                                                             # the false story in the sheets leans on this receipt
check("every receipt mentioned in the solution exists, except the bait", set(re.findall(r"\bR\d\d\b", sol)) - RECEIPTS == {BAIT})

# The same distance has more than one honest calculation: the notebook's, the dashboard's and the sphere's.
WAYS = {
    "the notebook's": km,
    "111 km per degree": lambda a, b: math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0]))),
    "sphere": lambda a, b: 2 * 6371.0088 * math.asin(math.sqrt(
        math.sin(math.radians(b[0] - a[0]) / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0]))
        * math.sin(math.radians(b[1] - a[1]) / 2) ** 2)),
}
counts = {n: [sum(f(q, x) <= RADIUS for x in calls) for q in [*PLACE.values(), *STOP_AT.values()]]
          + [sum(f(q, x) <= RADIUS for x, _ in finds) for q in PLACE.values()] for n, f in WAYS.items()}
differ = {n: sum(a != b for a, b in zip(l, counts["the notebook's"])) for n, l in counts.items()}
check("the answers to the click test don't change with the distance formula",
      all(counts[n][:len(PLACE)] == counts["the notebook's"][:len(PLACE)]
          and counts[n][-len(PLACE):] == counts["the notebook's"][-len(PLACE):] for n in WAYS), differ)

for (table,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'"):
    n = sql(f"SELECT count(*) FROM {table}")[0][0]
    m = re.search(rf"^\| `{table}` \| ([\d,]+) rows", guide, re.M)
    if not m or m.group(1) != f"{n:,}":
        check(f"the guide counts the rows of {table}", False, f"{n:,}")

SHEETS = ["cal", "diego", "harold", "june", "leon", "mabel", "monica", "patrick", "walter"]
GUARDS = {"neal": "117", "otis": "204", "bobby": "231"}                  # these three only arrive with the sheets
secrets = "|".join([*OWNER.values(), peter[0], junes[0]]) + (
    r"|30,337|\b43 (?:of|in|out|nights)|4,627|23:50|11:50|23:47|00:58|57\.4|\b8\.1\b|4\.2 miles|18 of 29|4471|2068|\b0?1:34|23:58|time zone|Central Time|Eastern|"
    r"line 6's clock|clock on line|ltrim|line code|code of the line|(?:not|nobody|never) (?:written|wrote) (?:it )?down")
HELP = ["READ-FIRST", "nudges", "sql", "python", "dashboard"]
leaks = {f: re.findall(secrets, text(f), re.I) for f in ["README.md", "notebook.ipynb", "map-on-the-dashboard.md"] + [f"interviews/{n}.md" for n in ["how-to-use", *SHEETS]]
         + [f"help/{n}.md" for n in HELP]}
leaks = {f: v for f, v in leaks.items() if v}
check("no student file gives the solution away", not leaks, leaks or "")
aside = re.findall(r"Neal|Walter|Hargrove|Halloran|line 6|receipt", text("help/outside-the-data.md"))
check("the file about what is outside the data talks about the world, not about the case", not aside, aside or "")
people = [p.split()[0] for p, in sql("SELECT name FROM victims")] + ["Neal", "Hargrove", "Otis", "June", "Walter", "Halloran", "truck", "pickup", " ride"]
boxes = {n: [g for g in people if g in text(f"{n}.md")] for n in ("help/sql", "help/python", "help/dashboard", "map-on-the-dashboard")}
check("the toolboxes don't talk about the case", not any(boxes.values()), boxes)
loose = re.sub(r"<details>.*?</details>", "", text("help/nudges.md") + text("help/outside-the-data.md"), flags=re.S)
map_limits = [m in text("map-on-the-dashboard.md") and m in guide for m in ("-85.385", "-85.235", "34.982", "35.080")]
check("the limits of the map are the same in the guide and in the map file", all(map_limits), map_limits)
check("every nudge is closed", "?" not in loose.replace("What is outside the data", ""), re.findall(r"[^\n]*\?", loose))
portion = [s.count("<details>") for s in text("help/nudges.md").split("\n## ")[1:]]
check("there are two nudges per question, one that works for all and one for the request sent back", portion == [2, 2, 2, 2, 1, 1] and "one that works for all of them" in text("help/READ-FIRST.md"), portion)
check("the guide warns that nobody standardized anything, without saying what", "nobody standardized anything" in guide)
given = re.findall(r"\bcards?\b|\bbus\b|\bvoid\b|time zone|\bobjects?\b|\bzero\b|odometer|tow truck|night of [A-Z]\w+", text("help/nudges.md"))
check("no nudge gives the answer", not given, given or "")
hints = re.findall(r"n[o']t\*?\*? happen|no stop\b|ordinary things|duplicat|missed connection|last trip of each", guide)
check("the guide doesn't tell the method", not hints, hints or "")
one = {n: text(f"interviews/{n}.md") for n in SHEETS} | {n: DRAWER[f"badge-{x}.md"] for n, x in GUARDS.items()}
gendered = {n: len(re.findall(r"\b(?:sir|ma'am|madam|miss)\b", f, re.I)) for n, f in {**one, "letter": letter["letter-for-june.md"]}.items()}
check("no sheet assumes the detective's gender", not any(gendered.values()), gendered)
limits = {n: re.findall(r"`\(answer \d of (\d)\)`", f) for n, f in one.items()}
check("each sheet says how many answers it has", all(len(set(v)) == 1 for v in limits.values()), limits)
check("there are twelve people, with four answers each", len(limits) == 12 and {x for v in limits.values() for x in v} == {"4"})
check("and how-to-use says the same about the nine in plain sight", all(re.search(rf"\({n}\.md\) \|[^|]*\| {limits[n][0]} \|", text("interviews/how-to-use.md")) for n in SHEETS))
check("every sheet refuses a double question and a broad question", all("One question at a time" in f and "Broad question" in f for f in one.values()))
DRIVES = {"cal": "DT-1", "mabel": "SP-4", "leon": "SP-4", "diego": "SB-1", "patrick": "SB-1", "harold": "RL-3", "neal": "HY-2", "otis": "HY-2", "bobby": "HY-2"}
check("every driver knows the code of their own vehicle, which is what the tables call it", all(v in one[n] for n, v in DRIVES.items()), [n for n, v in DRIVES.items() if v not in one[n]] or "")
check("117's sheet doesn't offer the alibi, and doesn't carry his name", "Don't offer an alibi" in one["neal"] and "**don't make one up**" in one["neal"])
check("every sheet says when the conversation takes place", all("This conversation takes place in November 2025." in f for f in one.values()))
check("every sheet gives back the small talk, and the student knows what that means",
      all("`(outside the story, didn't count)`" in f for f in one.values()) and "Outside the story, didn't count" in text("interviews/how-to-use.md"))
naming = [n for n, f in one.items() if re.search("Neal|Hargrove", f)]
check("none of the twelve sheets says his name", not naming, naming or "")
check("only the letter does, and only to whoever asks", "Neal Hargrove" in letter["letter-for-june.md"] and letter["letter-for-june.md"].count("Only if they ask") >= 3)
check("June doesn't say it, and shows what she is afraid of", "**don't make one up**" in one["june"] and "no contract" in one["june"] and "letter from Sergeant Kessler" in one["june"])
mentioned = {n: set(re.findall(r"\bR\d\d\b", f)) - RECEIPTS for n, f in one.items()}
check("the twelve sheets have the same bait, on a receipt that doesn't exist", all(v == {BAIT} for v in mentioned.values()) and all("Quigg" in f for f in one.values()), mentioned)
the_students = ["README.md", "notebook.ipynb", "map-on-the-dashboard.md", "interviews/how-to-use.md"] + [f"help/{n}.md" for n in ("READ-FIRST", "nudges", "sql", "python", "dashboard", "outside-the-data")]
check("the bait only shows up in the sheets and in the solution", not [f for f in the_students if re.search(f"Quigg|{BAIT}", text(f))] and "Quigg" in sol
      and not re.search("Quigg", everything) and not any("Quigg" in p for p, *_ in rec))
sentence = "Nobody's coming back for this one"
check("the sentence June tells is in the letter and in the solution, and not on her sheet", sentence in letter["letter-for-june.md"] and sentence in sol and sentence not in one["june"])
WHERE = r"Halloran|tow truck|Dugan Towing|Scenic Parks|Linen|\bguards?\b|trail"
check("how-to-use doesn't say who works where", not re.search(WHERE, text("interviews/how-to-use.md")), re.findall(WHERE, text("interviews/how-to-use.md")) or "")
check("only five conversations, in the guide and in how-to-use", "only have time for five" in text("interviews/how-to-use.md") and "You only have time to hear five" in guide)
# what the sheets tell has to be in the records
listed_rl = vehicles["RL-3"]
jumps = {date.fromordinal(b[1].date().toordinal() - 1) for a, b in zip(listed_rl, listed_rl[1:]) if round(b[5] - a[6], 1) > 0}   # the night that ends that early morning
facts = {
    "otis": sheet[date(2024, 12, 3)] == "Grady" and any(s[3] == 5.6 and s[4] == "part" for s in of_the_night[date(2024, 12, 3)]),
    "june": sheet[date(2025, 3, 1)] == "Hargrove" and date(2025, 3, 1).weekday() == 5,
    "the receipts mentioned": {i: p for p, i in sql("SELECT person, receipt FROM receipts WHERE receipt IN ('R05', 'R10', 'R17')")} == {"R05": "Cal Dugan", "R10": "Cal Dugan", "R17": "Leon Tate"}
    and next(l for l in kept if l["receipt"] == "R11")["payment"] == "credit card, cardholder N. H.",
    "bobby's bank": any(s[0] == "Kemp" and f"{s[1]:%Y-%m-%d %H:%M}" == "2025-07-24 01:35" and s[4] == "bank" and s[3] == 6.8 for s in vehicles["HY-2"]),
    "the card's first time": min(y[0] for y in used[OWNER["V3"]] if shift(y[0]) > FOUR["V3"]).date() == date(2025, 3, 1),
    "the end of the closing": all(f"{s[2]:%H:%M}" < "19:00" for s in park if s[2].month == 12) and any(f"{s[2]:%H:%M}" > "22:00" for s in park if s[2].month == 6),
    "walter's walk": all(max(km(PLACE[l], p) for p, q in finds if q == "Walter Boone") > 1.5 for l in ("Boone residence", "Cravens parking lot"))
                     and "It isn't always the same way" in one["walter"],
    "the van that runs by day": "During the day the company uses the van" in one["harold"] and len(jumps) == 319 and len(listed_rl) == 549
                                and sum(n in MISSED for n in jumps) == 27 and {v for v, n in FOUR.items() if n in jumps} == {"V3", "V5"}
                                and all(t in sol for t in ("319 of the 548 days", "27 of the 43 nights", "292 of the other 505"))
                                and sum("pickup" in said_by[p] for p in TIPS) == 6 and "white van" not in everything,
    "harold's return": all("05:30" <= f"{s[2]:%H:%M}" <= "06:15" for s in vehicles["RL-3"]),
    "bobby": sheet[date(2025, 7, 27)] == "Kemp" and date(2025, 7, 27) in MISSED and drove[date(2025, 7, 27)] < 0.3,
    "cal": "Kayla" in on_the_street and bool(tow_on_the_street(SUPER_BOWL)),
    "diego": any(night_of(s[1]) == FOUR["V1"] and f"{s[1]:%H:%M}" == "23:05" for s in vehicles["SB-1"]) and bool(van),
    "leon": any(r[0] == "Leon Tate" and night_of(r[3]) == FOUR["V5"] for r in rec),
    "mabel": {s[0] for s in park if night_of(s[1]) in (FOUR["V1"], FOUR["V5"])} == {"Osei"},
}
check("what the interview sheets tell is in the records", all(facts.values()), {k for k, v in facts.items() if not v} or "")

print("\n== What the student receives in the open")
in_the_open = {f: text(f) for f in [*the_students, "kessler.py", "kessler.dat", *(f"interviews/{n}.md" for n in SHEETS)]}
in_the_open["case22.db"] = "\n".join(str(l) for tab, in sql("SELECT name FROM sqlite_master WHERE type = 'table'") for l in sql(f"SELECT * FROM {tab}"))
names_ = {f: re.findall(r"\bNeal\b|Hargrove|\bOtis\b|\bGrady\b|\bBobby\b|\bKemp\b|N\. H\.", x) for f, x in in_the_open.items()}
check("the name of none of the three guards is in an open file", not any(names_.values()), {f: v for f, v in names_.items() if v} or f"{len(in_the_open)} files")
numbers = {f: re.findall(r"badge (?:n[.o]* ?|number |#)?\d|\b0?(?:117|204|231)\b(?! *(?:calls|rows))|HY-\d{3}|\b(?:4471|2068|3950)\b", x) for f, x in in_the_open.items() if f not in ("kessler.dat", "case22.db")}
check("nor the badge number, nor the PIN", not any(numbers.values()), {f: v for f, v in numbers.items() if v} or "")
in_the_database = [l for l in in_the_open["case22.db"].splitlines() if re.search(r"HY-(?:117|204|231)|'0?(?:117|204|231)'|PIN \d", l)]
check("and neither does the database have them", not in_the_database, in_the_database[:2] or "")
check("the notebook downloads the drawer and teaches how to ask", all(x in text("notebook.ipynb") for x in ("kessler.py", "kessler.dat", "from kessler import request, my_requests")))
check("the guide says how many requests there are, and what not to open", "**five times**" in guide and kessler.LIMIT == 5 and "`locked.py`" in guide)
MADE = locked.lock_everything(DRAWER["halloran_sheets.csv"], DRAWER["fuel_card.csv"], {"117": of_117["receipts_117.csv"], "204": of_204["receipts_204.csv"]})
check("kessler.dat is what locked.py writes today", MADE == text("kessler.dat"))

print(f"\n{'ALL GOOD' if not failures else str(failures) + ' FAILURE(S)'}")
sys.exit(bool(failures))
