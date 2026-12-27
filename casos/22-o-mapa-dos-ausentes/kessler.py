"""Caso 22: os pedidos à sargento Kessler.

Há papéis que a força-tarefa recebeu e não pode mostrar. Para abrir um deles, a sargento precisa de um
motivo que um juiz aceite: números tirados dos registros. São cinco pedidos até sexta-feira.

No caderno:   from kessler import pedir, pedidos
              pedir("quem", ["um motivo", "outro motivo"])
No terminal:  py kessler.py
"""
import base64, hashlib, hmac, json, re, sys, unicodedata, zlib
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LIMITE = 5
PRIMO = 2 ** 127 - 1
# de quem são os papéis de cada um
PAPEIS = {
    "Halloran Yards": "Halloran Yards", "Dugan Towing": "Dugan Towing", "Scenic Parks": "Scenic Parks",
    "Hospital St. Brendan": "Hospital St. Brendan", "River City Linen": "River City Linen",
    "Cal Dugan": "Dugan Towing", "Leon Tate": "Scenic Parks", "Mabel Osei": "Scenic Parks",
    "Diego Ruiz": "Hospital St. Brendan", "Patrick Lyle": "Hospital St. Brendan", "Harold Moss": "River City Linen",
    "Walter Boone": "Walter Boone", "June Albright": "June Albright", "Grant Sewell": "Grant Sewell",
}
MESES = "janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro".split()

COMO = """De quem: uma das cinco empresas, uma pessoa que esteja nos registros, ou um crachá, pelo número.
Por quê: até três motivos, um em cada linha, com o número que os registros mostram:
  uma contagem de noites (3 de 10), uma distância em milhas (3,1), uma data (31/12/2025),
  uma hora (0h30), um cartão de ônibus (1234-5678) ou um recibo (R99)."""


def limpa(texto):
    sem = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", sem).strip()


def valores(motivo):
    """Os valores que aparecem num motivo, sempre escritos do mesmo jeito."""
    t, achados = limpa(motivo)[:300], []

    def tira(padrao, forma):
        nonlocal t
        achados.extend(forma(m) for m in re.finditer(padrao, t))
        t = re.sub(padrao, " ", t)

    tira(r"\b(\d{4})-(\d{2})-(\d{2})\b", lambda m: m[0])
    tira(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", lambda m: f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}")
    tira(rf"\b(\d{{1,2}})o? de ({'|'.join(MESES)}) de (\d{{4}})\b",
         lambda m: f"{m[3]}-{MESES.index(m[2]) + 1:02d}-{int(m[1]):02d}")
    tira(r"\b\d{4}-\d{4}\b", lambda m: m[0])
    tira(r"\br ?(\d{1,2})\b", lambda m: f"r{int(m[1]):02d}")
    tira(r"\bcracha (?:n[.o]* ?|numero )?0*(\d{2,3})\b", lambda m: f"cracha {m[1]}")
    conta = r"(?<![-\w.,:])(\d{1,3})(?: [a-z]+)? ?(?:d[eao]s?|em|n[ao]s|/) ?(\d{1,3})\b(?![.,:]\d)"
    achados.extend(f"{int(m[1])} de {int(m[2])}" for m in re.finditer(f"(?={conta})", t))
    t = re.sub(conta, " ", t)
    tira(r"\b(\d{1,2}) ?[h:] ?(\d{2})(?::\d{2})?(?: ?([ap])\.?m\b|\b)",
         lambda m: f"{int(m[1]) % 12 + 12 * (m[3] == 'p') if m[3] else int(m[1]) % 24}h{m[2]}")
    tira(r"\b(\d+)[.,](\d)\d*\b", lambda m: f"{int(m[1])},{m[2]}")
    tira(r"\b0?(\d{3})\b", lambda m: f"cracha {m[1]}")
    tira(r"\b\d{4}\b", lambda m: m[0])
    return achados[:12]


def chave(texto, sal):
    return hashlib.pbkdf2_hmac("sha256", texto.encode(), sal, 10_000)


def etiqueta(k):
    return hashlib.sha256(k + b"etiqueta").hexdigest()[:20]


def cifra(k, dados):
    fio = b"".join(hashlib.sha256(k + i.to_bytes(4, "big")).digest() for i in range(len(dados) // 32 + 1))
    return bytes(a ^ b for a, b in zip(dados, fio))


def abre(k, trancado):
    bruto = base64.b64decode(trancado)
    dados = cifra(k, bruto[12:])
    if not hmac.compare_digest(hmac.new(k, dados, "sha256").digest()[:12], bruto[:12]):
        raise ValueError("o arquivo kessler.dat está estragado: baixe de novo")
    return json.loads(zlib.decompress(dados))


def junta(partes):
    """Com duas partes diferentes a tranca abre. Com uma só, não se descobre nada."""
    (x1, y1), (x2, y2) = sorted(partes.items())[:2]
    segredo = (y1 * x2 - y2 * x1) * pow(x2 - x1, -1, PRIMO) % PRIMO
    return hashlib.sha256(segredo.to_bytes(16, "big")).digest()


def quem_e(nome):
    """De quem são os papéis que essa palavra pede, ou None."""
    n = limpa(nome)
    numero = re.fullmatch(r"(?:[a-z]+[ ,-]+)*(?:n[.o]* ?)?0*(\d{2,3})", n)
    if numero:
        return f"crachá {numero[1]}"
    certos = {de for quem, de in PAPEIS.items() if n and (n == limpa(quem) or n in limpa(quem).split())}
    return certos.pop() if len(certos) == 1 else None


def avalia(alvo, motivos, pasta=PASTA):
    """Devolve (entrega, falas): o que o juiz liberou, ou o que ele respondeu a cada motivo que conferiu."""
    d = json.loads((pasta / "kessler.dat").read_text(encoding="utf-8"))
    sal, trancas, falas = bytes.fromhex(d["sal"]), {}, []
    for v in dict.fromkeys(v for m in motivos for v in valores(m)):
        k = chave(f"{limpa(alvo)}|{v}", sal)
        if etiqueta(k) in d["motivos"]:
            partes, fala = abre(k, d["motivos"][etiqueta(k)])
            for tranca, x, y in partes:
                trancas.setdefault(tranca, {})[x] = int(y)
            if fala:
                falas.append(abre(bytes.fromhex(fala), d["falas"][etiqueta(bytes.fromhex(fala))]))
    for partes in trancas.values():
        if len(partes) >= 2:
            k = junta(partes)
            return abre(k, d["entregas"][etiqueta(k)]), []
    return None, list(dict.fromkeys(falas))


def lidos(pasta=PASTA):
    guardados = pasta / "pedidos" / "pedidos.json"
    return json.loads(guardados.read_text(encoding="utf-8")) if guardados.exists() else []


def pedir(quem, motivos=(), pasta=PASTA):
    motivos = [str(m) for m in ([motivos] if isinstance(motivos, str) else motivos) if str(m).strip()][:3]
    feitos, alvo = lidos(pasta), quem_e(quem)
    repetido = alvo in [p["de"] for p in feitos]
    if alvo is None:
        print('Kessler: "Esse nome não está nos papéis que eu tenho. Se está em um deles por um número, peça pelo número."')
        return False
    if len(feitos) >= LIMITE and not repetido:
        print('Kessler: "Foram cinco. O juiz já apagou a luz da sala. Agora é com o que você tem."')
        return False
    if not any(valores(m) for m in motivos):
        print('Kessler: "Sem número não é motivo, é palpite. O juiz nem abre."\n\n' + COMO)
        return False
    entrega, falas = avalia(alvo, motivos, pasta)
    if entrega is None:
        print('Kessler: "' + ("\n\n".join(falas) or "O juiz foi conferir e não achou nada disso nos registros dele. Refaça a conta, "
                              "e conte noites, e não saídas.") + '"')
        print("\nEste não contou como pedido.")
        return False
    destino = pasta / "pedidos"
    destino.mkdir(exist_ok=True)
    for nome, conteudo in entrega["arquivos"].items():
        (destino / nome).write_text(conteudo, encoding="utf-8-sig" if nome.endswith(".csv") else "utf-8", newline="\n")
    if not repetido:
        feitos.append({"de": alvo, "motivos": motivos})
        (destino / "pedidos.json").write_text(json.dumps(feitos, ensure_ascii=False, indent=1), encoding="utf-8")
    print('Kessler: "' + entrega["fala"] + '"')
    if entrega["arquivos"]:
        print("\nNa pasta pedidos:\n" + "\n".join(f"  {n}{'   (é para a sua IA: não abra)' if n.endswith('.md') else ''}" for n in entrega["arquivos"]))
    print(f"\nPedido {[p['de'] for p in feitos].index(alvo) + 1} de {LIMITE}.")
    return True


def pedidos(pasta=PASTA):
    """O que você já pediu, para a sua entrega."""
    feitos = lidos(pasta)
    for i, p in enumerate(feitos, 1):
        print(f"{i}. {p['de']}: " + " | ".join(p["motivos"]))
    print(f"{len(feitos)} de {LIMITE} pedidos usados.")


if __name__ == "__main__":
    for lado in (sys.stdout, sys.stdin):
        lado.reconfigure(encoding="utf-8")
    pedidos()
    print("\n" + COMO + "\n")
    nome, porques = input("De quem: "), []
    while nome.strip() and len(porques) < 3:
        porques.append(input(f"Motivo {len(porques) + 1}: "))
        if not porques[-1].strip():
            break
    if nome.strip():
        print()
        pedir(nome, porques)
