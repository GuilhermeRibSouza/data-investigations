"""Tenta derrubar o gabarito do Caso 22. Conta o final: não abra antes de terminar.

Um registro só serve de prova se for raro. Por isso cada pista é medida duas vezes:
nas noites do caso e em todas as outras. Se o estranho acontece sempre, ele não prova
nada, e o caso está quebrado. E como este caso esconde a resposta em dados sujos, há
quatro réguas a mais: o que o aluno recebe aberto nunca diz o nome nem o crachá, quem não
limpa os dados erra, a gaveta da sargento só abre com a conta certa, e tudo o que o
gabarito afirma sai do que o detetive recebe. Use depois de rodar
o gerar_dados.py:

    python verificar.py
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
import trancados

AQUI = Path(__file__).resolve().parent
c = sqlite3.connect(f"file:{(AQUI / 'caso22.db').as_posix()}?mode=ro", uri=True)
falhas = 0


def confere(nome, ok, detalhe=""):
    global falhas
    falhas += not ok
    print(("ok    " if ok else "FALHA ") + nome + (f": {detalhe}" if detalhe != "" else ""))


def sql(consulta, *args):
    return c.execute(consulta, args).fetchall()


def dt(t):
    return datetime.strptime(t, "%Y-%m-%d %H:%M")


def papel(t):
    return datetime.strptime(t, "%m/%d/%Y %I:%M %p")


def km(a, b):
    dy = (b[0] - a[0]) * 110.95
    dx = (b[1] - a[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def noite_de(t):
    """A noite começa às 18h: 1h da manhã ainda é a noite anterior."""
    return (t - timedelta(hours=12)).date()


MIN = timedelta(minutes=1)
LUGAR = {l: (la, lo) for l, la, lo in sql("SELECT lugar, latitude, longitude FROM lugares")}
PARADA = {p: (la, lo) for p, la, lo in sql("SELECT parada, latitude, longitude FROM paradas")}
NOME = {p: n for p, n in sql("SELECT parada, nome FROM paradas")}
VIT = {l[0]: l for l in sql("SELECT * FROM vitimas")}
CORPO = {v: (l[6], l[7]) for v, l in VIT.items()}
FIM6 = sql("SELECT parada FROM paradas WHERE linha = '6' ORDER BY ordem DESC LIMIT 1")[0][0]
COMECO9 = sql("SELECT parada FROM paradas WHERE linha = '9' ORDER BY ordem LIMIT 1")[0][0]
PONTO = PARADA[FIM6]
QUATRO = {"V1": date(2024, 8, 14), "V3": date(2025, 2, 21), "V4": date(2025, 5, 15), "V5": date(2025, 8, 19)}
gab = (AQUI / "gabarito.md").read_text(encoding="utf-8") if (AQUI / "gabarito.md").exists() else ""

# ---------------------------------------------------- a gaveta de Kessler ---
print("\n== Os pedidos à sargento")


def leva(alvo, *motivos):
    """O que a sargento devolve: os arquivos, ou None. E o que ela disse."""
    entrega, falas = kessler.avalia(kessler.quem_e(alvo), motivos, AQUI)
    return (entrega["arquivos"] if entrega else None), (entrega["fala"] if entrega else " ".join(falas))


def do_csv(texto_csv):
    return list(csv.DictReader(io.StringIO(texto_csv)))


O_PADRAO, AS_OUTRAS = "com a conexão perdida, o caminhão saiu em 19 de 43 noites", "nas outras, em 31 de 497"
GAVETA, _ = leva("Halloran Yards", O_PADRAO, AS_OUTRAS)
confere("a conta do gabarito abre as folhas", GAVETA is not None and sorted(GAVETA) == ["cartao_combustivel.csv", "cracha-117.md", "cracha-204.md", "cracha-231.md", "folhas_halloran.csv"])
do_117, do_204, carta = (leva(*x)[0] for x in (("crachá 117", "15/05/2025"), ("crachá 204", "19/08/2025"),
                         ("June Albright", "ela usou o cartão 5394-6964", "a folha de 1º de março de 2025 é do crachá 117")))
confere("e os outros três pedidos do gabarito também abrem", list(do_117) == ["recibos_117.csv"] and list(do_204) == ["recibos_204.csv"] and list(carta) == ["carta-para-june.md"])
SO_UM = {"só o padrão": [O_PADRAO], "só as outras noites": [AS_OUTRAS], "só as milhas": ["8,1 milhas em 14/08/2024", "57,4 milhas"], "só o lugar": ["43 de 549 noites", "0 de 34"],
         "conta inventada": ["o caminhão saiu em 38 de 43 noites", "nas outras, em 200 de 300"], "uma opinião": ["ele é estranho, saiu 9 vezes"], "nada": []}
pela_metade = {n: leva("Halloran Yards", *m) for n, m in SO_UM.items()}
confere("com metade da conta, ou com a conta errada, a gaveta não abre", all(a is None for a, _ in pela_metade.values()), [n for n, (a, _) in pela_metade.items() if a] or "")
confere("e o juiz diz o que falta a quem está perto", "nas outras noites" in pela_metade["só o padrão"][1] and "noites comuns" in pela_metade["só as outras noites"][1]
        and "nas outras noites" in pela_metade["só as milhas"][1] and "calçada" in pela_metade["só o lugar"][1] and not pela_metade["conta inventada"][1])
confere("a carta da June pede o cartão e o crachá, e um crachá errado não serve",
        not any(leva("June Albright", *m)[0] for m in (["5394-6964", "1º de março de 2025"], ["crachá 117"], ["5394-6964", "crachá 204"], ["5394-6964", "crachá 231"], ["5293-4446", "crachá 117"])))
HONESTAS = [("11 de 41", "17 de 499"), ("12 de 43", "16 de 497"), ("12 de 43", "28 de 506"), ("6 de 43", "9 de 506"), ("8 de 43", "11 de 506"), ("18 das 41", "32 das 499"),
            ("19 de 43", "50 de 540"), ("4 de 4", "24 de 549"), ("14/43", "25/498"), ("5,8 milhas", "15 em 549"), ("saiu em 19 das 43 noites", "saiu em 35 das 498")]
fora = [h for h in HONESTAS if leva("Halloran", *h)[0] is None]
confere("quem cortou as milhas de outro jeito também abre as folhas", not fora, fora or f"{len(HONESTAS)} contas")
confere("tudo em uma frase só também serve", leva("halloran yards", "saiu em 19 de 43 noites com o 9 perdido, contra 31 de 497 nas outras")[0] is not None)
VAZIOS = {"Dugan": "4 de 4", "Cal Dugan": "150 de 549", "Scenic Parks": "3/11/2024", "Hospital": "01/09/2025", "River City Linen": "27 de 43", "Boone": "36 de 240", "Grant Sewell": "9h06", "crachá 231": "27/07/2025"}
confere("quem pede o papel errado com um motivo certo gasta o pedido e não recebe arquivo", all(leva(q, m)[0] == {} for q, m in VAZIOS.items()), [q for q, m in VAZIOS.items() if leva(q, m)[0] != {}] or "")
confere("crachá se escreve de qualquer jeito", {kessler.quem_e(x) for x in ("117", "crachá 117", "Cracha nº 117", "HY-117", "0117", "vigia 117", "o crachá 117")} == {"crachá 117"})
confere("nome que não está nos papéis não é aceito", not any(map(kessler.quem_e, ("Neal Hargrove", "Neal", "Otis Grady", "Bobby Kemp", "o vigia", ""))))
PEDACOS = {"st. brendan": "Hospital St. Brendan", "Halloran": "Halloran Yards", "river city": "River City Linen", "Cal": "Dugan Towing", "June": "June Albright", "dugan": "Dugan Towing"}
confere("um pedaço do nome basta", {p: kessler.quem_e(p) for p in PEDACOS} == PEDACOS)
confere("o código que o aluno abre não lista quem tem papel, nem fala em crachá na ajuda", not re.search(r"Halloran|Sewell|Albright|Boone|Dugan|Tate", (AQUI / "kessler.py").read_text(encoding="utf-8")) and "crach" not in kessler.COMO)
with tempfile.TemporaryDirectory() as pasta, contextlib.redirect_stdout(io.StringIO()) as dito:
    pasta = Path(pasta)
    (pasta / "kessler.dat").write_bytes((AQUI / "kessler.dat").read_bytes())
    seguidos = [kessler.pedir(*x, pasta=pasta) for x in (("Halloran Yards", ["palpite"]), ("Halloran Yards", [O_PADRAO]), ("Halloran Yards", [O_PADRAO, AS_OUTRAS]), ("117", "15/05/2025"),
                ("117", "15/05/2025"), ("Dugan Towing", "4 de 4"), ("Walter Boone", "36 de 240"), ("Scenic Parks", "03/11/2024"), ("204", "19/08/2025"), ("Halloran Yards", [O_PADRAO, AS_OUTRAS]))]
    kessler.pedidos(pasta)
    na_pasta = sorted(x.name for x in (pasta / "pedidos").iterdir())
    relido = (pasta / "pedidos" / "folhas_halloran.csv").read_text(encoding="utf-8-sig")
confere("são cinco pedidos: recusa não gasta, repetir não gasta, e o sexto não sai", seguidos == [False, False, True, True, True, True, True, True, False, True] and "5 de 5 pedidos" in dito.getvalue(), seguidos)
confere("os arquivos chegam inteiros à pasta", relido == GAVETA["folhas_halloran.csv"] and "recibos_117.csv" in na_pasta and "recibos_204.csv" not in na_pasta, len(na_pasta))

FICHA_DO = {"117": "Hargrove", "204": "Grady", "231": "Kemp"}
folhas_ = do_csv(GAVETA["folhas_halloran.csv"])
CRACHA = {datetime.strptime(l["noite"], "%m/%d/%Y").date(): l["cracha"] for l in folhas_}
confere("vieram 549 folhas, uma por noite, com o crachá escrito de oito jeitos", len(folhas_) == len(CRACHA) == 549 and len(set(CRACHA.values()) - {""}) == 8, sorted(set(CRACHA.values())))
guardados = do_csv(do_117["recibos_117.csv"]) + do_csv(do_204["recibos_204.csv"])
SENHAS = {l["recibo"]: l["senha"] for l in do_csv(GAVETA["cartao_combustivel.csv"])}
confere("os papéis da gaveta não trazem nome nenhum, só as iniciais", not re.search(r"Neal|Hargrove|Otis|Grady|Bobby|Kemp", str(folhas_) + str(guardados) + str(SENHAS))
        and "titular N. H." in str(guardados) and "titular O. G." in str(guardados))
so_dele = {q: "".join(p[0] for p in n.split()) for q, n in trancados.CRACHA.items()}
confere("as iniciais só servem a um dos três", len(set(so_dele.values())) == 3 and so_dele["117"] == "NH", so_dele)
com_iniciais = {" ".join(m) for (tab,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'") for l in sql(f"SELECT * FROM {tab}") for x in l
                for m in re.findall(r"\b([A-Z][a-zé]+) (?:[A-Z][a-zé]+ )?([A-Z][a-zé]+)\b", str(x)) if m[1] != "Hwy" and m[0][0] + m[1][0] in so_dele.values()}
confere("e ninguém no banco tem as mesmas iniciais de um deles", not com_iniciais, com_iniciais or "")
confere("a numeração dos recibos fecha: o que falta no banco está na gaveta",
        sorted([r for r, in sql("SELECT recibo FROM recibos")] + [l["recibo"] for l in guardados]) == [f"R{i:02d}" for i in range(1, 37)])

# ------------------------------------------------------------- calendário ---
print("\n== Calendário e relógio")
confere("os dias da semana dos depoimentos batem",
        [d.strftime("%w") for d in (date(2024, 8, 14), date(2024, 11, 3), date(2025, 2, 21), date(2025, 5, 15),
                                    date(2025, 8, 20), date(2025, 9, 27), date(2025, 3, 9), date(2025, 4, 20),
                                    date(2025, 3, 1), date(2025, 10, 2))]
        == ["3", "0", "5", "4", "3", "6", "0", "0", "6", "4"])


def segundo_domingo(ano, mes, qual):
    d = date(ano, mes, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(days=7 * (qual - 1))


confere("o horário de verão acabou no dia da caminhada da Carol", segundo_domingo(2024, 11, 1) == date(2024, 11, 3))
confere("e começou na noite do relato da Ruth Ann", segundo_domingo(2025, 3, 2) == date(2025, 3, 9))


def pascoa(ano):
    a, b, d = ano % 19, ano // 100, ano % 100
    e = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    f = (32 + 2 * (b % 4) + 2 * (d // 4) - e - d % 4) % 7
    g = e + f - 7 * ((a + 11 * e + 22 * f) // 451) + 114
    return date(ano, g // 31, g % 31 + 1)


confere("a Páscoa de 2025 foi em 20 de abril", pascoa(2025) == date(2025, 4, 20))
confere("o domingo do Super Bowl de 2025 foi 9 de fevereiro", date(2025, 2, 9).weekday() == 6)

# ---------------------------------------------------------------- o mapa ----
print("\n== O mapa dos seis pontos")
centro = tuple(sum(p[i] for p in CORPO.values()) / 6 for i in (0, 1))
casa = LUGAR["Casa de Walter Boone"]
confere("o centro dos seis pontos cai a menos de 100 m da casa do Walter", km(centro, casa) < 0.1,
        f"{1000 * km(centro, casa):.0f} m")
achados = [((la, lo), quem) for la, lo, quem in sql("SELECT latitude, longitude, entregue_por FROM achados_trilha")]
encosta = [p for p, _ in achados if p[0] < 35.03]
centro_obj = tuple(sum(p[i] for p in encosta) / len(encosta) for i in (0, 1))
confere("o centro dos objetos achados na encosta também cai perto da casa dele", km(centro_obj, casa) < 0.6,
        f"{1000 * km(centro_obj, casa):.0f} m, {len(encosta)} objetos")
sorte = random.Random(1)
perto = sum(km(tuple(sum(p[i] for p in seis) / 6 for i in (0, 1)), casa) < 0.5
            for seis in (sorte.sample(encosta, 6) for _ in range(20000))) / 20000
confere("seis objetos sorteados fazem o mesmo muitas vezes", 0.15 < perto < 0.6, f"{100 * perto:.0f}% a menos de 500 m")
do_walter = sum(q == "Walter Boone" for _, q in achados)
confere("o Walter acha muita coisa", do_walter == 36, f"{do_walter} de {len(achados)}")
manhas = [dt(t).hour for t, in sql("SELECT data_hora FROM achados_trilha WHERE entregue_por = 'Walter Boone'")]
confere("e sempre de manhã cedo", set(manhas) <= {6, 7})
colados = {v: sum(km(p, q) < 0.3 for q, _ in achados) for v, p in CORPO.items()}
confere("quase todos os corpos estão onde também se acham objetos", sum(n >= 3 for n in colados.values()) >= 5, colados)

# --------------------------------------------------- o que veio sujo ------
print("\n== Os dados sujos")
bruto = sql("SELECT cartao, data_hora, linha, parada FROM validacoes")
u6 = {n: l for n, *l in sql("SELECT noite, saida_prevista, saida_real, chegada_prevista, chegada_real FROM ultimas_viagens WHERE linha = '6'")}
u9 = {n: l for n, *l in sql("SELECT noite, saida_prevista, saida_real, chegada_prevista, chegada_real FROM ultimas_viagens WHERE linha = '9'")}
NOITES = [date.fromisoformat(n) for n in u6]


def turno(t):
    """A noite de um toque: a madrugada fica com o dia em que o serviço começou."""
    return (t - timedelta(hours=6)).date()


codigos = {l for _, _, l, _ in bruto}
novos = [t for _, t, l, _ in bruto if len(l) == 2 and l != "11"]
velhos = [t for _, t, l, _ in bruto if len(l) == 1]
confere("a linha muda de código em 1º de julho de 2025", max(velhos) < "2025-07-01" <= min(novos), sorted(codigos))
juntam = sql("SELECT count(*) FROM validacoes v JOIN paradas p ON p.parada = v.parada AND p.linha = v.linha")[0][0]
confere("e a junção ingênua perde linhas em silêncio", 0.1 < 1 - juntam / len(bruto) < 0.3, len(bruto) - juntam)
unicos = sorted(set(bruto), key=lambda x: (x[1], x[0]))
confere("há linhas repetidas, mas poucas", 0.01 < 1 - len(unicos) / len(bruto) < 0.02, len(bruto) - len(unicos))
impossiveis = {turno(dt(t)) for _, t, l, _ in unicos if l.lstrip("0") == "6" and u6[str(turno(dt(t)))][3]
               and dt(t) > dt(f"{turno(dt(t))} {u6[str(turno(dt(t)))][3]}")}
inverno = [n for n in NOITES if date(2024, 11, 3) <= n < date(2025, 3, 9)]
confere("só no inverno alguém embarca no 6 depois de ele chegar", impossiveis <= set(inverno), len(impossiveis))
confere("e isso acontece em quase todas as noites do inverno", len(impossiveis) > 0.95 * len([n for n in inverno if u6[str(n)][3]]),
        f"{min(impossiveis)} a {max(impossiveis)}, de {len(inverno)}")
RELOGIO = (datetime(2024, 11, 3, 2), datetime(2025, 3, 9, 12))
toques = sorted((dt(t) - (60 * MIN if l.lstrip("0") == "6" and RELOGIO[0] <= dt(t) < RELOGIO[1] else 0 * MIN), l.lstrip("0"), p, x)
                for x, t, l, p in unicos)
confere("tirando uma hora, nenhum embarque fica depois da chegada",
        not [1 for t, l, _, _ in toques if l == "6" and u6[str(turno(t))][3] and t > dt(f"{turno(t)} {u6[str(turno(t))][3]}")])
confere("limpar não junta dois embarques em um", len(set(toques)) == len(unicos), len(toques))
branco = Counter(l for l, in sql("SELECT linha FROM ultimas_viagens WHERE chegada_real IS NULL"))
confere("chegadas em branco em todas as linhas", set(branco) == {"2", "4", "6", "9", "11"} and branco["6"] == 12, dict(branco))
confere("a noite de Marcus é uma delas, e as outras três não são",
        [u6[str(QUATRO[x])][3] is None for x in QUATRO] == [True, False, False, False])

# ------------------------------------------------------- o vazio do mapa ----
print("\n== O vazio")
chamados = [(la, lo) for la, lo in sql("SELECT latitude, longitude FROM chamados")]
RAIO = 0.5
quando = [dt(t) for t, in sql("SELECT data_hora FROM chamados")]
escuro = [t.hour < 6 or (t.hour, t.minute) >= (21, 30) for t in quando]
embarques = Counter(p for _, _, p, _ in toques)
de_dia = {p: sum(km(q, x) <= RAIO for x, e in zip(chamados, escuro) if not e) for p, q in PARADA.items()}
de_noite = {p: sum(km(q, x) <= RAIO for x, e in zip(chamados, escuro) if e) for p, q in PARADA.items()}
fatia = sum(escuro) / len(escuro)
confere("o ponto da Broad com a 27th tem chamados de dia e nenhum à noite", de_dia[FIM6] >= 25 and de_noite[FIM6] == 0,
        (de_dia[FIM6], de_noite[FIM6]))
total = {p: de_dia[p] + de_noite[p] for p in PARADA}
posto = sorted(total.values(), reverse=True).index(total[FIM6]) + 1
confere("no dia inteiro ele não chama a atenção", 10 < posto < 50, f"{posto}º de {len(total)} pontos")
surpresa = {p: (1 - fatia) ** de_dia[p] for p in PARADA if de_noite[p] == 0}
VIZINHOS = {p for p, q in PARADA.items() if km(q, PONTO) < 0.45}
confere("só ali o silêncio da noite é surpresa", all(x > 0.005 for p, x in surpresa.items() if p not in VIZINHOS) and surpresa[FIM6] < 1e-5,
        {NOME[p]: f"{x:.1g}" for p, x in surpresa.items()})
confere("e é o ponto com mais embarques da noite", embarques.most_common(1)[0][0] == FIM6,
        [(NOME[p], n) for p, n in embarques.most_common(3)])
ali = sorted(f"{t:%H:%M}" for t, x in zip(quando, chamados) if km(PONTO, x) <= RAIO)
confere("os chamados dali cabem fora do turno do vigia", "06:00" <= ali[0] and ali[-1] < "21:30", (ali[0], ali[-1]))
confere("todo chamado e todo objeto cabem no quadro do mapa",
        all(34.982 <= p[0] <= 35.080 and -85.385 <= p[1] <= -85.235 for p in chamados + [a for a, _ in achados]))
a_noite = [x for x, e in zip(chamados, escuro) if e]
anel = [sum(a <= km(PONTO, x) < b for x in a_noite) / (math.pi * (b * b - a * a)) for a, b in ((0.52, 0.75), (0.95, 1.3))]
confere("a borda do vazio não é um corte de compasso", anel[0] < 0.7 * anel[1], [round(x, 1) for x in anel])

# --------------------------------------------------------------- cartões ----
print("\n== Os cartões")
valid = defaultdict(list)
for t, linha, parada, cartao in toques:
    valid[cartao].append((t, linha, parada))
cartoes = {l[0]: l[1:] for l in sql("SELECT * FROM cartoes")}


def candidatos(filtro):
    return [x for x, l in cartoes.items() if filtro(x, l)]


def usa(cartao, linha, ponto):
    return sum(l == linha and km(PARADA[p], ponto) < 0.12 for _, l, p in valid[cartao])


def troca(cartao):
    return sum(y[1] == "9" for y in valid[cartao])


def sucessor(cartao):
    """Cartão emitido até três semanas depois, com o mesmo ponto e a mesma linha."""
    fim = turno(valid[cartao][-1][0])
    casa_ = Counter(y[1:] for y in valid[cartao] if y[1] != "9").most_common(1)[0][0]
    return [x for x, l in cartoes.items() if fim < date.fromisoformat(l[2]) <= fim + timedelta(days=21) and len(valid[x]) >= 10
            and any(y[1] != "9" for y in valid[x])
            and Counter(y[1:] for y in valid[x] if y[1] != "9").most_common(1)[0][0] == casa_]


M = candidatos(lambda x, l: x.endswith("0619"))
H = candidatos(lambda x, l: l[2] == "2024-10-01")
D = candidatos(lambda x, l: x.endswith("0707"))
P = candidatos(lambda x, l: l[1] == "Hotel Marlow")
confere("há mais de um cartão para cada pista", (len(M), len(H), len(D), len(P)) == (2, 3, 2, 7), (len(M), len(H), len(D), len(P)))
marcus = [x for x in M if usa(x, "6", LUGAR["Hospital St. Brendan"])]
hannah = [x for x in H if usa(x, "6", LUGAR["Ducky Wash & Dry"])]
denise = [x for x in D if usa(x, "6", LUGAR["Edifício Corwin"])]
peter = sorted((x for x in P if usa(x, "6", LUGAR["Hotel Marlow"]) and troca(x) > 20), key=lambda x: valid[x][0][0])
confere("só um serve em cada caso, e dois para Peter", [len(x) for x in (marcus, hannah, denise, peter)] == [1, 1, 1, 2])
DONO = {"V1": marcus[0], "V3": hannah[0], "V4": denise[0], "V5": peter[1]}
confere("o segundo cartão de Peter começa quando o primeiro para",
        turno(valid[peter[0]][-1][0]) < date.fromisoformat(cartoes[peter[1]][2]) <= turno(valid[peter[1]][0][0]) and sucessor(peter[0]) == [peter[1]],
        (peter, f"{valid[peter[0]][-1][0]:%d/%m/%y}", cartoes[peter[1]][2]))
confere("os outros cartões do hotel continuam em uso até o fim de outubro",
        all(valid[x][-1][0].date() > date(2025, 10, 20) for x in P if x not in peter))
ultima = {}
for v, x in DONO.items():
    noite = [y for y in valid[x] if turno(y[0]) == QUATRO[v]]
    ultima[v] = noite[-1] if noite else None
    confere(f"{v}: na última noite entrou no 6 e nunca no 9", [y[1] for y in noite] == ["6"],
            f"{noite[0][0]:%d/%m %H:%M} em {NOME[noite[0][2]]}")
    depois = [y for y in valid[x] if turno(y[0]) > QUATRO[v]]
    if v == "V3":
        confere("o cartão da Hannah volta a ser usado depois da morte", len(depois) > 10,
                f"{len(depois)} vezes, de {depois[0][0]:%d/%m} a {depois[-1][0]:%d/%m}")
        confere("sempre no 9, sempre no ponto da Broad com a 27th", {y[1:] for y in depois} == {("9", COMECO9)})
    else:
        confere(f"{v}: o cartão nunca mais aparece", not depois)
junes = [x for x, l in valid.items() if len(l) > 300 and {y[1:] for y in l} == {("9", COMECO9)}
         and not any(date(2025, 3, 3) <= y[0].date() <= date(2025, 3, 28) for y in l)
         and l[0][0].date() < date(2025, 2, 1) and l[-1][0].date() > date(2025, 9, 1)]
confere("um cartão só para exatamente enquanto o da Hannah é usado", len(junes) == 1 and cartoes[junes[0]][0] == "sênior", junes)

# ---------------------------------------------------- a última viagem -------
print("\n== As noites em que o 6 perde o 9")
ORDEM6 = {p: o for p, o in sql("SELECT parada, ordem FROM paradas WHERE linha = '6'")}
anotadas = {date.fromisoformat(n) for n in u6 if u6[n][3] and u6[n][3] > u9[n][1]}


def no_ultimo_6(t, linha, parada):
    """O embarque foi na última viagem do 6? Ela leva uns dois minutos por parada."""
    n = turno(t)
    return linha == "6" and t >= datetime(n.year, n.month, n.day, 22, 35) + 2 * MIN * (ORDEM6[parada] - 1)


por_noite = defaultdict(lambda: defaultdict(set))           # cartão -> noite -> linhas
for x, l in valid.items():
    for y in l:
        if y[1] == "9" or no_ultimo_6(*y):
            por_noite[x][turno(y[0])].add(y[1])
COSTUME = {x for x, n in por_noite.items() if sum(l == {"6", "9"} for l in n.values()) >= 5}
pegaram = defaultdict(lambda: [0, 0])
for x in COSTUME:
    for n, l in por_noite[x].items():
        if "6" in l:
            pegaram[n][0] += 1
            pegaram[n][1] += "9" in l
em_branco = [date.fromisoformat(n) for n in u6 if u6[n][3] is None]
inferidas = {n for n in em_branco if pegaram[n][1] == 0}
confere("nas doze noites em branco, os cartões dizem quem perdeu", len(inferidas) == 2 and QUATRO["V1"] in inferidas,
        {f"{n:%d/%m/%y}": tuple(pegaram[n]) for n in em_branco})
confere("e a resposta é clara: três ou mais no 6, e ninguém ou quase todos no 9",
        all(pegaram[n][0] >= 3 and (pegaram[n][1] == 0 or pegaram[n][1] >= pegaram[n][0] - 1) for n in em_branco))
FALHA = anotadas | inferidas
confere("são 43 em 549 noites", (len(anotadas), len(FALHA), len(NOITES)) == (41, 43, 549), f"{100 * len(FALHA) / len(NOITES):.1f}%")
confere("as quatro noites estão entre elas", set(QUATRO.values()) <= FALHA)
chance4 = math.comb(len(NOITES) - 4, len(FALHA) - 4) / math.comb(len(NOITES), len(FALHA))
confere("por acaso, quatro em quatro é quase impossível", chance4 < 1e-4, f"1 em {round(1 / chance4):,}".replace(",", "."))
oficiais = {v: date.fromisoformat(l[4]) for v, l in VIT.items()}
confere("sem tratar os dados, só duas das seis datas", sum(d in anotadas for d in oficiais.values()) == 2)
confere("o 6 nunca empata com o 9", all(u6[n][3] != u9[n][1] for n in u6))
folga = min(int(u9[n][1][3:]) - int(u6[n][3][3:]) for n in u6 if u6[n][3] and u6[n][3] <= u9[n][1])
confere("nas noites boas sobra pelo menos um minuto", folga >= 1, folga)
boas = [sum(pegaram[n][i] for n in pegaram if n not in FALHA and n not in em_branco) for i in (0, 1)]
ruins = [sum(pegaram[n][i] for n in pegaram if n in anotadas) for i in (0, 1)]
confere("quem troca do 6 para o 9 quase sempre consegue nas noites boas", boas[1] / boas[0] > 0.97, f"{boas[1]} de {boas[0]}, {len(COSTUME)} cartões")
confere("e nunca nas noites de atraso", ruins[1] == 0, ruins[0])
no_inverno = [(x, t) for x in COSTUME for t, l, _ in ((dt(b[1]), b[2], b[3]) for b in unicos if b[0] == x) if l == "6" and turno(t) in inverno]
confere("sem acertar o relógio, no inverno todo toque do 6 fica depois do 9",
        sum(t > dt(f"{turno(t)} {u9[str(turno(t))][1]}") for _, t in no_inverno) > 0.7 * len(no_inverno), len(no_inverno))
a_pe = Counter(n for x in COSTUME for n, l in por_noite[x].items() if l == {"6"} and n in QUATRO.values())
confere("nas quatro noites três ficaram a pé, como na da Denise", set(a_pe.values()) == {3}, {f"{k:%d/%m/%y}": v for k, v in a_pe.items()})
param = {x: turno(l[-1][0]) for x, l in valid.items() if len(l) >= 20 and l[-1][1] == "6" and troca(x) >= 5 and turno(l[-1][0]) in FALHA}
sem_volta = {x for x in param if not sucessor(x)}
confere("oito cartões param em noite de conexão perdida, e quatro têm sucessor", (len(param), len(param) - len(sem_volta)) == (8, 4),
        {x: (f"{n:%d/%m/%y}", sucessor(x)) for x, n in param.items()})
confere("dos outros quatro, três são das vítimas, e um é o do Jerome",
        sem_volta - {DONO["V1"], DONO["V4"], DONO["V5"]} == {x for x, n in param.items() if n == date(2025, 4, 20)} and len(sem_volta) == 4)
confere("Hannah não está na lista de quem parou", DONO["V3"] not in param)
relatos = {"Olivia": date(2024, 10, 31), "Ben": date(2024, 11, 27), "Ruth Ann": date(2025, 3, 9), "Jerome": date(2025, 4, 20),
           "Priya": date(2025, 6, 12), "Kayla": date(2025, 7, 3)}
SUPER_BOWL = date(2025, 2, 9)
confere("seis dos sete relatos caem em noites de atraso, e o do Super Bowl não", set(relatos.values()) <= FALHA and SUPER_BOWL not in FALHA)
confere("as noites da Carol e do Dennis foram normais", not {date(2024, 11, 3), date(2025, 9, 27)} & (FALHA | set(em_branco)))

# -------------------------------------------------------- as linhas ---------
print("\n== As linhas no mapa")
VISTO = {"V1": LUGAR["Hospital St. Brendan"], "V3": LUGAR["Ducky Wash & Dry"], "V4": LUGAR["Edifício Corwin"],
         "V5": LUGAR["Hotel Marlow"], "V2": LUGAR["Estacionamento de Cravens"], "V6": LUGAR["Rourke & Sewell Ferramentas"]}


def ate_a_linha(a, b, p):
    k = math.cos(math.radians(35.03))
    ax, ay, bx, by = [z for q in (a, b) for z in ((q[1] - p[1]) * 111.32 * k, (q[0] - p[0]) * 110.95)]
    f = max(0, min(1, -(ax * (bx - ax) + ay * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(ax + f * (bx - ax), ay + f * (by - ay))


passam = {v: ate_a_linha(VISTO[v], CORPO[v], PONTO) for v in CORPO}
confere("quatro linhas passam a menos de 400 m do ponto", all(passam[v] < 0.4 for v in QUATRO),
        {v: round(1000 * d) for v, d in passam.items()})
confere("as outras duas passam longe", all(passam[v] > 1 for v in ("V2", "V6")))
trocas = [max(ate_a_linha(VISTO[a], CORPO[b], PONTO) for a, b in zip(QUATRO, perm)) for perm in itertools.permutations(QUATRO)]
melhor = sum(x <= max(passam[v] for v in QUATRO) + 1e-9 for x in trocas)
confere("mas trocar os pares às vezes faz igual: a linha aponta, não prova", melhor >= 1, f"{melhor} de 24 combinações")
casas = {n: (la, lo) for n, la, lo in sql("SELECT nome, latitude_endereco, longitude_endereco FROM desaparecidos WHERE desfecho = 'encontrado morto'")}
confere("cinco das seis casas ficam na encosta ou perto dela", sum(km(p, casa) < 3.1 for p in casas.values()) == 5,
        {n: round(km(p, casa), 1) for n, p in casas.items()})
confere("66 desaparecidos, 60 encontrados vivos",
        Counter(d == "encontrado morto" for d, in sql("SELECT desfecho FROM desaparecidos")) == {False: 60, True: 6})
nomes = Counter(n for n, in sql("SELECT nome FROM desaparecidos"))
confere("nenhum nome repetido entre os desaparecidos", max(nomes.values()) == 1, nomes.most_common(1))

# ------------------------------------------------------- o caminhão ---------
print("\n== As folhas")
confere("três das cinco empresas cobriram o nome, e as outras duas não",
        {v for v, in sql("SELECT DISTINCT veiculo FROM saidas_veiculos WHERE motorista = '[coberto]'")} == {"HY-2", "SB-1", "RL-3"}
        and sql("SELECT count(*) FROM empresas WHERE como_registra LIKE '%veio coberto%'")[0][0] == 3
        and not sql("SELECT 1 FROM saidas_veiculos WHERE veiculo IN ('DT-1', 'SP-4') AND motorista NOT IN ('C. Dugan', 'Dugan', 'Cal D.', 'L. Tate', 'Tate', 'M. Osei', 'Osei') LIMIT 1"))


def assina(q, veiculo, saida):
    """No pátio, 117, 0117 e HY-117 são a mesma pessoa, e quem diz isso é a folha da noite; o vazio é uma folha sem número."""
    if veiculo == "HY-2":
        return FICHA_DO.get(CRACHA[noite_de(dt(saida))][-3:], "")
    return {"D.": "Dugan"}.get(q.split()[-1], q.split()[-1])


def folha_do(veiculo):
    return [(assina(q, veiculo, a), dt(a), dt(b), round(o2 - o1, 1), m.strip().lower(), o1, o2) for q, a, b, o1, o2, m in
            sql("SELECT motorista, saida, volta, hodometro_saida, hodometro_volta, motivo FROM saidas_veiculos WHERE veiculo = ? ORDER BY saida", veiculo)]


crus = {v: folha_do(v) for v, in sql("SELECT DISTINCT veiculo FROM saidas_veiculos")}
errado = {v: [i for i, (a, b) in enumerate(zip(l, l[1:])) if b[5] < a[6]] for v, l in crus.items()}
confere("onze leituras do hodômetro foram copiadas errado", {v: len(i) for v, i in errado.items() if i} == {"HY-2": 6, "DT-1": 5}, sum(map(len, errado.values())))
trocadas = [(crus[v][i][6], crus[v][i + 1][5]) for v in errado for i in errado[v]]
confere("são os mesmos algarismos, com dois trocados de lugar", all(sum(x != y for x, y in zip(f"{a:.1f}", f"{b:.1f}")) in (2, 3) and a > b for a, b in trocadas))
confere("a mais gritante é a ronda que o gabarito cita", max(crus["HY-2"][i][3] for i in errado["HY-2"]) == 451.7)
# conserta: vale a leitura da linha seguinte
carros = {v: [(*s_[:3], round(l[i + 1][5] - s_[5], 1), s_[4], s_[5], l[i + 1][5]) if i in errado[v] else s_ for i, s_ in enumerate(l)] for v, l in crus.items()}


def lacunas(lista):
    """(noite, volta de uma, saída da seguinte, milhas que ninguém anotou)"""
    return [(noite_de(a[1]), a[2], b[1], round(b[5] - a[6], 1)) for a, b in zip(lista, lista[1:]) if round(b[5] - a[6], 1) != 0]


confere("consertadas, nenhum hodômetro anda para trás e nenhuma saída começa antes de a anterior acabar",
        all(x[3] > 0 for l in carros.values() for x in lacunas(l)) and all(a[2] <= b[1] for l in carros.values() for a, b in zip(l, l[1:])))
saidas = carros["HY-2"]
confere("nenhum dos erros cai entre as rondas que medem a noite", all(crus["HY-2"][i][1].hour in (3, 4, 5) for i in errado["HY-2"]))
folha = {}
for s in saidas:
    folha.setdefault(noite_de(s[1]), s[0])
nomes_por_dia = {(q, n.weekday() < 2) for n, q in folha.items() if q}
confere("o 204 só nas segundas e terças, o 117 e o 231 nos outros dias", nomes_por_dia == {("Grady", True), ("Hargrove", False), ("Kemp", False)})
kemp = sorted(n for n, q in folha.items() if q == "Kemp")
confere("o 231 cobriu duas semanas de julho", (kemp[0], kemp[-1], len(kemp)) == (date(2025, 7, 16), date(2025, 7, 27), 10), (kemp[0], kemp[-1]))
sem_nome = {n for n, q in folha.items() if not q}
confere("26 folhas sem número, e a de Marcus é uma delas", len(sem_nome) == 26 and sem_nome & set(QUATRO.values()) == {QUATRO["V1"]})
confere("todas as linhas de uma noite têm o mesmo vigia", all(s[0] == folha[noite_de(s[1])] for s in saidas))
TROCAS = {date(2025, 8, 5), date(2025, 8, 12), date(2025, 8, 19)}
vigia = {n: "Hargrove" if n in TROCAS else q or ("Grady" if n.weekday() < 2 else "Hargrove") for n, q in folha.items()}

print("\n== O caminhão")
antes, depois = {}, {}
for s in saidas:
    n = noite_de(s[1])
    if s[1] < datetime(n.year, n.month, n.day, 23, 10):
        antes[n] = s[6]
    if s[1] >= datetime(n.year, n.month, n.day) + timedelta(hours=24, minutes=20):
        depois.setdefault(n, s[5])
rodou = {n: round(depois[n] - antes[n], 1) for n in antes if n in depois}
longe = {n for n, m in rodou.items() if m > 2}
curto = {n for n, m in rodou.items() if 0.3 <= m <= 1}
confere("nada cai em cima das linhas de corte", not [m for m in rodou.values() if 0.2 < m < 0.3 or 1 < m < 1.2 or 1.9 < m < 2.2])
confere("nas quatro noites o caminhão andou muito entre as rondas", set(QUATRO.values()) <= longe, {v: rodou[n] for v, n in QUATRO.items()})
confere("só pelas milhas, ele sai mais nas noites comuns", (len(longe & FALHA), len(longe - FALHA), len(curto & FALHA), len(curto - FALHA)) == (12, 16, 7, 15),
        f"{len(rodou)} noites medidas")
confere("dá para medir as 43 noites de conexão perdida", FALHA <= set(rodou))
saiu = longe | curto


def conta(quem, perdida):
    noites = [n for n in rodou if (vigia[n] == "Hargrove") == quem and (n in FALHA) == perdida]
    return sum(n in saiu for n in noites), len(noites)


CRUZA = {(q, p): conta(q, p) for q in (True, False) for p in (True, False)}
confere("com o 117, o caminhão sai quando a conexão falha", CRUZA[True, True] == (18, 29) and CRUZA[True, False] == (27, 352), CRUZA)
sem_ajuste = [n for n in FALHA if vigia[n] == "Hargrove" and n != QUATRO["V5"]]
confere("sem corrigir a noite de Peter dá 17 de 28", (sum(n in saiu for n in sem_ajuste), len(sem_ajuste)) == (17, 28))
confere("com os outros vigias, não", CRUZA[False, True] == (1, 14) and CRUZA[False, False] == (4, 145))
(a_, n_a), (b_, n_b) = CRUZA[True, True], CRUZA[True, False]
acaso_dele = sum(math.comb(a_ + b_, k) * math.comb(n_a + n_b - a_ - b_, n_a - k) for k in range(a_, n_a + 1)) / math.comb(n_a + n_b, n_a)
confere("e isso não é acaso", acaso_dele < 1e-9, f"{acaso_dele:.0e}")
confere("nem precisa das quatro mortes: as outras 14 já bastam", sum(math.comb(a_ - 4 + b_, k) * math.comb(n_a + n_b - 4 - (a_ - 4 + b_), n_a - 4 - k)
        for k in range(a_ - 4, n_a - 3)) / math.comb(n_a + n_b - 4, n_a - 4) < 1e-6)
do_patio = {q: n for q, n in relatos.items() if q != "Kayla"}
confere("cinco dos relatos são do caminhão do pátio, e o da Kayla não", set(do_patio.values()) <= saiu and rodou[relatos["Kayla"]] == 0)
LABOR = date(2025, 9, 1)
confere("nas noites do Super Bowl e do Labor Day ele não saiu do lugar, e o 6 chegou na hora", rodou[SUPER_BOWL] == rodou[LABOR] == 0 and LABOR not in FALHA)
por_dia = defaultdict(list)
for s in saidas:
    por_dia[noite_de(s[1])].append(s)
buraco = {n: m for n, _, b, m in lacunas(saidas) if noite_de(b) == n and m > 1.9 and n in QUATRO.values()}
confere("em duas das noites as milhas só estão no hodômetro", buraco == {QUATRO["V1"]: 8.1, QUATRO["V3"]: 4.2}, buraco)
v1 = [s for s in por_dia[QUATRO["V1"]]]
confere("a folha da noite de Marcus parece vazia", all(s[4] == "ronda" and s[3] <= 1.8 for s in v1) and len(v1) == 4)
v3 = next(s for s in por_dia[QUATRO["V3"]] if s[1].hour == 23)
confere("a folha da noite de Hannah tem uma ronda na hora da mensagem", v3[1] < datetime(2025, 2, 21, 23, 44) < v3[2] and v3[3] <= 1.8,
        f"{v3[1]:%H:%M} a {v3[2]:%H:%M}, {v3[3]}")
extras = [s for s in saidas if s[4] == "ronda" and s[3] <= 1.8 and s[1].hour == 23]
confere("rondas nessa hora existem em outras noites", len({noite_de(s[1]) for s in extras}) > 25, len(extras))
s4 = next(s for s in por_dia[QUATRO["V4"]] if s[4] == "jantar")
s5 = next(s for s in por_dia[QUATRO["V5"]] if s[1].hour == 23)
confere("a da noite de Peter tem o número de outro", s5[0] == "Grady" and s5[3] == 5.8, f"{s5[1]:%H:%M} a {s5[2]:%H:%M}")
IDA_E_VOLTA = {"V1": 7.1, "V3": 3.5, "V4": 56.1, "V5": 5.0}              # o caminho mais curto, por rua, na malha do OpenStreetMap
MILHAS = {"V1": 8.1, "V3": 4.2, "V4": s4[3], "V5": s5[3]}
confere("as milhas cabem na viagem, com folga e sem bater em cheio", all(0.5 < MILHAS[v] - IDA_E_VOLTA[v] < 1.5 for v in QUATRO),
        {v: round(MILHAS[v] - IDA_E_VOLTA[v], 1) for v in QUATRO})
esquecidas = [x for x in lacunas(saidas) if noite_de(x[2]) == x[0] and 1.1 < x[3] < 1.9]
confere("esquecer uma ronda não é raro", len(esquecidas) >= 20, len(esquecidas))
rondas = [s for s in saidas if s[4] == "ronda" and 1.1 <= s[3] <= 1.9]
confere("a ronda comum tem de 1,2 a 1,8 milha", len(rondas) > 2000 and min(s[3] for s in rondas) >= 1.2 and max(s[3] for s in rondas) <= 1.8, len(rondas))

jeito = defaultdict(list)
for s in rondas:
    jeito[noite_de(s[1])].append((s[3], (s[2] - s[1]) / MIN))
media = {n: tuple(sum(y[i] for y in l) / len(l) for i in (0, 1)) for n, l in jeito.items()}
grady = {n: m for n, m in media.items() if folha[n] == "Grady"}
confere("as três noites mais lentas do 204 são três terças de agosto", set(sorted(grady, key=lambda n: -grady[n][1])[:3]) == TROCAS, len(grady))
confere("e são também as três de rondas mais longas", set(sorted(grady, key=lambda n: -grady[n][0])[:3]) == TROCAS)
neal = [m for n, m in media.items() if folha[n] == "Hargrove"]
confere("nelas o jeito é o do outro vigia", all(grady[n][0] >= min(m[0] for m in neal) and grady[n][1] >= min(m[1] for m in neal) for n in TROCAS))
de_grady = [m for n, m in grady.items() if n not in TROCAS]
confere("as rondas da noite de Marcus também são do tamanho das do 117", media[QUATRO["V1"]][0] > max(m[0] for m in de_grady) and media[QUATRO["V1"]][1] > max(m[1] for m in de_grady),
        tuple(round(x, 2) for x in media[QUATRO["V1"]]))

print("\n== O guincho e os outros")
guincho = carros["DT-1"]
tarde = {noite_de(s[1]) for s in guincho if s[1].hour == 23 and s[1].minute >= 40}
confere("o guincho sai perto da meia-noite nas quatro noites", set(QUATRO.values()) <= tarde)
base = len(tarde & FALHA) / len(FALHA), len(tarde - FALHA) / (len(NOITES) - len(FALHA))
confere("e em mais de um quarto de todas, com ou sem conexão perdida", all(0.2 < b < 0.35 for b in base) and abs(base[0] - base[1]) < 0.05,
        f"{len(tarde)} de {len(NOITES)}; {base[0]:.0%} e {base[1]:.0%}")
GARAGEM = LUGAR["Dugan Towing"]
CAL = {v: next(s for s in guincho if noite_de(s[1]) == n and s[1].hour == 23) for v, n in QUATRO.items()}
piso = {v: (km(GARAGEM, PONTO) + km(PONTO, CORPO[v]) + km(CORPO[v], GARAGEM)) / 1.609344 for v in QUATRO}
confere("pelas milhas, só a noite de Peter o exclui: o rival é de verdade", [CAL[v][3] >= piso[v] + 2 for v in QUATRO] == [True, True, True, False],
        {v: (CAL[v][3], round(piso[v], 1)) for v in QUATRO})
confere("nas noites de Hannah e Denise ele sai depois da mensagem", CAL["V3"][1] > datetime(2025, 2, 21, 23, 44) and CAL["V4"][1] > datetime(2025, 5, 15, 23, 46),
        [f"{CAL[v][1]:%H:%M}" for v in ("V3", "V4")])
confere("e a garagem fica a mais de duas milhas do ponto", km(GARAGEM, PONTO) / 1.609344 > 2, round(km(GARAGEM, PONTO) / 1.609344, 1))


def guincho_na_rua(n):
    fim = datetime(n.year, n.month, n.day, 23, 59)
    return [s for s in guincho if s[1] <= fim and s[2] >= fim - 17 * MIN]


na_rua = {q for q, n in relatos.items() if guincho_na_rua(n)}
confere("na noite da Kayla e na do Super Bowl quem estava na rua era o guincho", "Kayla" in na_rua and bool(guincho_na_rua(SUPER_BOWL)), sorted(na_rua))
confere("nas de Ben, Jerome e Priya ele estava na garagem", na_rua == {"Olivia", "Ruth Ann", "Kayla"})
parque = carros["SP-4"]
confere("a caminhonete do parque nunca anda depois das 22h30", max((s[2].hour, s[2].minute) for s in parque) < (22, 30))
dias_parque = {x[0] for x in lacunas(parque)}
confere("ela roda de dia em muitas datas, mas não depois das quatro noites", 0.3 < len(dias_parque) / len(parque) < 0.6 and not dias_parque & set(QUATRO.values()))
van = [s for s in carros["SB-1"] if noite_de(s[1]) == LABOR and s[1].hour == 23]
confere("a van azul do Labor Day era a do hospital", len(van) == 1 and "à noite é sempre o Diego Ruiz" in leva("Hospital St. Brendan", "01/09/2025")[1].lower().replace("diego ruiz", "Diego Ruiz"), f"{van[0][1]:%H:%M} a {van[0][2]:%H:%M}")
confere("a van volta sempre até as 23h42, e o furgão só sai depois das 4h20",
        max(f"{s[2]:%H:%M}" for s in carros["SB-1"]) == "23:42" and min(f"{s[1]:%H:%M}" for s in carros["RL-3"]) == "04:20")

# ------------------------------------------------------ recibos e fuso ------
print("\n== Recibos e fuso")
rec = [(p, l, cid, papel(t), i, como.replace("[coberta]", SENHAS.get(r, ""))) for r, p, l, cid, t, i, como in
       sql("SELECT recibo, pessoa, estabelecimento, cidade, impresso, itens, pagamento FROM recibos")]
confere("no banco, as senhas estão cobertas, e são as onze do extrato", {r for r, in sql("SELECT recibo FROM recibos WHERE pagamento LIKE '%senha [coberta]'")} == set(SENHAS)
        and not sql("SELECT 1 FROM recibos WHERE pagamento LIKE '%senha _%' AND pagamento NOT LIKE '%[coberta]'") and len(SENHAS) == 11)
rec += [(l["pessoa"], l["estabelecimento"], l["cidade"], papel(l["impresso"]), l["itens"], l["pagamento"]) for l in guardados]
HORA = timedelta(hours=1)
w = next(r for r in rec if r[0] == "Walter Boone" and r[3].date() == QUATRO["V3"])
mensagem_h = datetime(2025, 2, 21, 23, 44)
confere("lido sem fuso, sobra tempo para o Walter voltar", w[3] + 35 * MIN < mensagem_h, w[3])
confere("com o fuso, ele paga em Kimball depois da mensagem dela", w[3] + HORA > mensagem_h, w[3] + HORA)
velocidade = 27.3 / ((w[3] + HORA - mensagem_h) / HORA)
confere("e a viagem seria impossível", velocidade > 100, f"{velocidade:.0f} milhas por hora")
outras_sextas = [r[3] for r in rec if r[0] == "Walter Boone" and r is not w]
confere("os outros cinco recibos são de sexta, na mesma hora", len(outras_sextas) == 5 and all(t.weekday() == 4 and "22:49" <= f"{t:%H:%M}" <= "22:55" for t in outras_sextas))
n_ = next(r for r in rec if r[0] == "vigia, crachá 117" and r[3].date() == QUATRO["V4"])
confere("lido sem fuso, o recibo do 117 é um álibi, e não cabe na própria folha", (n_[3] - s4[1]) / MIN < 15,
        f"saiu {s4[1]:%H:%M}, pagou {n_[3]:%H:%M}")
confere("com o fuso, cabe tudo: encosta, estrada e recibo", s4[1] + 60 * MIN < n_[3] + HORA < s4[2] - 30 * MIN,
        f"{s4[1]:%H:%M} -> {n_[3] + HORA:%H:%M} -> {s4[2]:%H:%M}, {s4[3]} milhas")
confere("as milhas sozinhas não o acusam: ir e voltar de Kimball dá quase o mesmo", 54.6 < s4[3] < 54.6 + 3, f"{s4[3]}")
toque = ultima["V4"][0]
confere("a mensagem lida em Nashville às 22h46 é das 23h46 daqui",
        toque > datetime(2025, 5, 15, 22, 46) and dt(f"2025-05-15 {u6['2025-05-15'][3]}") < datetime(2025, 5, 15, 23, 46) < s4[1],
        f"embarque {toque:%H:%M}, chegada {u6['2025-05-15'][3]}, saída do caminhão {s4[1]:%H:%M}")
confere("todo diesel do guincho cai dentro de uma saída do caderno",
        all(any(s[1] <= r[3] <= s[2] for s in guincho) for r in rec if r[0] == "Cal Dugan"))
senhas = [(noite_de(r[3]), r[5].split("senha ")[1]) for r in rec if "senha " in r[5]]
dono_da_senha = {"4471": "Hargrove", "2068": "Grady"}
diferentes = [(n, x, folha[n]) for n, x in senhas if folha[n] != dono_da_senha[x]]
confere("a senha do combustível só discorda da folha em 19 de agosto", diferentes == [(QUATRO["V5"], "4471", "Grady")], f"{len(senhas)} notas")
confere("a senha não diz de quem é, e aparece sete vezes com um e três com o outro",
        Counter(folha[n] for n, _ in senhas if n != QUATRO["V5"]) == {"Hargrove": 7, "Grady": 3} and not re.search(r"Hargrove|Grady|Kemp", " ".join(r[5] for r in rec)))
confere("cada nota de combustível cai dentro de uma saída da folha",
        all(any(s[1] <= r[3] <= s[2] and s[4] == "combustível" for s in por_dia[noite_de(r[3])]) for r in rec if r[0] == "Halloran Yards"))
otis = sorted(r[3] for r in rec if r[0] == "vigia, crachá 204")
confere("o 204 estava no hospital enquanto o caminhão andava", otis[0] < s5[2] and otis[1] > s5[2], otis[:2])
grant = sorted((r[3], r[1]) for r in rec if r[0] == "Grant Sewell" and r[3].date() >= date(2025, 9, 27))
confere("Grant estava aos pés da montanha naquela noite, e no cartório antes de acharem o corpo",
        [(f"{q:%d %H:%M}", l) for q, l in grant] == [("27 21:52", "Posto Scenic"), ("29 09:06", "Cartório do condado")] and grant[1][0].date() < date.fromisoformat(VIT["V6"][5]))
confere("ele mora perto da loja, e longe do posto", km(LUGAR["Casa de Grant Sewell"], LUGAR["Rourke & Sewell Ferramentas"]) < 1 and km(LUGAR["Casa de Grant Sewell"], LUGAR["Posto Scenic"]) > 8)
trent = next(r for r in rec if r[0] == "Trent Voss")
confere("o recibo do bar tira o Trent da frente", trent[1] == "The Lamplighter" and "6:00 PM às 2:00 AM" in trent[4] and trent[3] == datetime(2025, 9, 28, 2, 20))

# ------------------------------------------------ Carol e Dennis -----------
print("\n== As outras duas")
pert = defaultdict(dict)
for v, item, obs in sql("SELECT * FROM pertences"):
    pert[v][item] = obs
confere("falta o cartão do ônibus em cinco, e só a Carol tem o dela",
        [v for v in pert if any("cartão do ônibus" in i for i in pert[v])] == ["V2"])
confere("só dois corpos estão sem relógio", [v for v in sorted(pert) if not any("relógio" in i for i in pert[v])] == ["V1", "V6"])
confere("só a bota da Carol tem barro", [v for v in sorted(pert) if any("barro" in o for o in pert[v].values())] == ["V2"])
tate = next(r for r in sql("SELECT saida, volta FROM saidas_veiculos WHERE veiculo = 'SP-4' AND saida LIKE '2024-11-03%'"))
confere("a caminhonete do parque estava fora às 18h10 de 3 de novembro", tate[0][11:] < "18:10" < tate[1][11:], tate)
seg = [e for e in sql("SELECT empresa FROM empresas WHERE descricao LIKE '%luz âmbar%'")]
confere("três empresas têm caminhonete branca de luz âmbar", len(seg) == 3)

# ------------------------------------------------- só com os depoimentos ----
print("\n== Só com os depoimentos")
fala = {p: t for p, t in sql("SELECT pessoa, texto FROM depoimentos")}
tudo = " ".join(fala.values())
confere("são 39 depoimentos", len(fala) == 39)
esconde = r"Neal|Hargrove|Otis|Grady|Kemp|Halloran|vigia|guarita|Grant|Sewell|sócio"
confere("nenhum depoimento fala dos vigias, do pátio nem do sócio", not re.search(esconde, tudo) and not set(fala) & {"Neal Hargrove", "Otis Grady", "Bobby Kemp", "Grant Sewell"},
        re.findall(esconde, tudo) or "")
confere("nem o guia", not re.search(esconde, (AQUI / "README.md").read_text(encoding="utf-8")))
confere("e nenhuma denúncia descreve uniforme, bordado ou crachá do motorista", not re.search(r"uniforme|bordad|empresa|crachá", " ".join(fala[p] for p in ("Olivia Tran", "Ben Castellano", "Ruth Ann Mabry", "Priya Raman", "Jerome Fields", "Kayla Brooks", "Dale Purvis", "Wendy Sparks"))))
confere("ninguém conta que ganhou ou deu um cartão", not [p for p, t in fala.items() if re.search(r"caixa de charutos|achados e perdidos|me deram|deu um cartão", t)])
confere("June não fala de quem fica a pé, nem da Broad", not re.search(r"a pé|carona|falha|perde|Broad", fala["June Albright"]))
confere("ninguém explica a conexão", not re.search(r"linha 6|linha 9|conex|(?<!e )cinco minutos", tudo))
confere("ninguém fala de fuso nem de relógio de outra cidade", not re.search(r"fuso|uma hora (?:a|de) menos|mais cedo aqui", tudo, re.I))
confere("nem a legista nem a guarda dizem o que olhar", not re.search(r"sapato|sola|calendário|horário de verão", fala["Dra. Helen Zhou"] + fala["Dana Pruitt"]))

# ------------------------------------------------------------- textos -------
print("\n== Textos")


def texto(nome):
    return (AQUI / nome).read_text(encoding="utf-8")


def br(x, casas=0):
    return f"{x:,.{casas}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def hora(t):
    """23:40 vira 23h40, e 00:36 vira 0h36, como o gabarito escreve."""
    h, m = (t if isinstance(t, str) else f"{t:%H:%M}").split(":")
    return f"{int(h)}h{m}"


def dia(n):
    return f"{n:%d/%m/%Y}"


guia = texto("README.md")
NOME_CURTO = {"V1": "Marcus", "V3": "Hannah", "V4": "Denise", "V5": "Peter"}
HAMILTON = next(p for p in PARADA if NOME[p] == "Hamilton Ave / Wert St")
perto_objetos = sum(km(LUGAR["Estacionamento de Cravens"], p) <= RAIO for p, _ in achados)
marlow = [t for t, x in zip(quando, chamados) if km(LUGAR["Hotel Marlow"], x) <= RAIO]
sexta4 = sum(t.weekday() == 4 for t, l, _, _ in toques if l == "4")
sexta4_perdido = sum(dt(t).weekday() == 4 for _, t, l, _ in bruto if l == "4")
sexta4_repetido = sum(dt(t).weekday() == 4 for _, t, l, _ in bruto if l.lstrip("0") == "4")
por_lugar = Counter({l: sum(km(q, x) <= RAIO for x in chamados) for l, q in LUGAR.items()}).most_common()
noite_lugar = {l: sum(km(q, x) <= RAIO for x, t in zip(chamados, quando) if t.hour >= 22 or t.hour < 4) for l, q in LUGAR.items()}
sem_chamado = {l for l, n in noite_lugar.items() if n == 0}
em_volta = {l: sum(n for p, n in embarques.items() if km(LUGAR[l], PARADA[p]) <= RAIO) for l in LUGAR}
no_6 = {v: [n for x in ([*peter] if v == "V5" else [DONO[v]]) for n, l in por_noite[x].items() if "6" in l] for v in QUATRO}
cada1 = round(1 / math.prod(len([n for n in d if n in FALHA]) / len(d) for d in no_6.values()), -2)
lin = [f"{round(1000 * passam[v], -1):.0f}" for v in QUATRO]
quiosque, patio = (dict(por_lugar)[x] for x in ("Quiosque da June", "Halloran Yards"))
JEITO = {q: [sum(s_[i] for s_ in l) / len(l) for i in (0, 1)] for q in ("Grady", "Hargrove") for l in
         [[(s[3], (s[2] - s[1]) / MIN) for s in rondas if s[0] == q]]}
frases = {
    "noites impossíveis": f"**{len(impossiveis)} noites**",
    "linhas perdidas na junção": f"perde {br(len(bruto) - juntam)} linhas", "linhas repetidas": f"| {len(bruto) - len(unicos)} linhas iguais",
    "chegadas em branco": f"| {sum(branco.values())} linhas, {branco['6']} delas da linha 6", "toques": f"# {br(len(toques))}",
    "junção que perde": f"saiu com {br(juntam)} linhas",
    "centro dos seis pontos": f"**{round(1000 * km(centro, casa), -1):.0f} metros**",
    "objetos do Walter": f"**{do_walter} dos {len(achados)} objetos**", "objetos da encosta": f"# {len(encosta)} dos {len(achados)}",
    "noites de atraso": f"**{len(FALHA)} de {len(NOITES)} noites**", "noites anotadas": f"**{len(anotadas)} noites**",
    "chance": f"**{br(round(1 / chance4))}**", "chance entre as noites de cada um": f"**{br(cada1)}**",
    "quem tem o costume": f"**{len(COSTUME)} passageiros**", "nas noites boas": f"**{100 * boas[1] / boas[0]:.0f}%** das vezes",
    "nas noites perdidas": f"nenhuma das {ruins[0]}**",
    "a outra noite em branco": "e {0.day} de abril de {0.year}. Na primeira".format(*(inferidas - {QUATRO["V1"]})),
    **{f"último embarque de {v}": f"| {DONO[v]} | {dia(turno(ultima[v][0]))}, {hora(ultima[v][0])} | {NOME[ultima[v][2]]} |" for v in QUATRO},
    **{f"ônibus na noite de {v}": f"| {dia(n)}, {NOME_CURTO[v]} | {hora(u6[str(n)][3]) if u6[str(n)][3] else '*em branco*'} | {hora(u9[str(n)][1])} |"
       for v, n in QUATRO.items()},
    **{f"chamados em {NOME[p]}": f"| {b}{NOME[p]}{b} | {b}{br(n)}{b} | {de_dia[p]} | {b}{de_noite[p]}{b} |"
       for p, n in embarques.most_common(6) for b in ["**" if p == FIM6 else ""]},
    "chamados de dia no ponto": f"há {de_dia[FIM6]} chamados ao 911 de dia", "o total do ponto": f"a 27th tem {total[FIM6]}, como",
    "o zero que é acaso": f"com {de_dia[HAMILTON]} de dia isso acontece por acaso em {100 * surpresa[HAMILTON]:.0f}% das vezes",
    "o zero que não é": f"Com {de_dia[FIM6]} de dia, a chance de não haver nenhum à noite é de **{1e6 * surpresa[FIM6]:.0f} em um milhão**",
    "a fatia da noite": f"{100 * fatia:.0f}% dos chamados são desse horário",
    "horário do silêncio": f"é das {hora(ali[-1])}, e o primeiro da manhã, das {hora(ali[0])}",
    "as linhas no mapa": "{}, {}, {} e {} metros".format(*lin), "trocas dos pares": f"{melhor} das 24 combinações",
    "noites longas": f"| mais de 2 | {len(longe & FALHA)} | **{len(longe - FALHA)}** |", "noites curtas": f"| de 0,3 a 1 | {len(curto & FALHA)} | **{len(curto - FALHA)}** |",
    "noites medidas": f"Nas outras {len(set(rodou) - FALHA)} |", "noites sem medida": f"Em {len(NOITES) - len(rodou)} noites não dá para medir",
    "a conta que decide": f"| **O 117** | **{a_} de {n_a}**, ou {100 * a_ / n_a:.0f}% | {b_} de {n_b}, ou {100 * b_ / n_b:.0f}% |",
    "os outros vigias": "| O 204 e o 231 | {} de {} | {} de {}, ou {:.0f}% |".format(*CRUZA[False, True], *CRUZA[False, False], 100 * CRUZA[False, False][0] / CRUZA[False, False][1]),
    "quantas vezes mais": "**oito vezes** mais comum" if 7.5 < (a_ / n_a) / (b_ / n_b) < 8.5 else "?", "noites sem morte": f"**das {a_} noites, {a_ - 4} não têm morte nenhuma**",
    "folhas sem número": f"Em {len(sem_nome)} noites do Halloran Yards", "noites do 204": f"**{len(grady)} noites** com o número 204",
    "a conta do pedido": "São **{} de {}** com gente a pé na calçada, e **{} de {}** nas outras noites".format(a_ + CRUZA[False, True][0], n_a + CRUZA[False, True][1], b_ + CRUZA[False, False][0], n_b + CRUZA[False, False][1]),
    "o jeito de cada um": f"O 204 faz {br(JEITO['Grady'][0], 2)} milha em {JEITO['Grady'][1]:.0f} minutos. O 117 faz {br(JEITO['Hargrove'][0], 2)} em {JEITO['Hargrove'][1]:.0f}",
    "o jeito na noite de Marcus": f"**Marcus**: {br(media[QUATRO['V1']][0], 2)} milha em {media[QUATRO['V1']][1]:.0f} minutos",
    **{f"milhas na noite de {v}": f"| {NOME_CURTO[v]} | {br(rodou[n], 1)} |" for v, n in QUATRO.items()},
    "centro dos quatro": f"a uns **{round(1000 * km(tuple(sum(CORPO[v][i] for v in QUATRO) / 4 for i in (0, 1)), casa), -1):.0f} metros** da casa",
    "reboques de estrada": "há **sete reboques** de estrada" if sum(s[3] > 57.4 for s in guincho) == 7 else "?",
    "guincho": f"**{len(tarde)} das {len(NOITES)} noites**, {100 * len(tarde) / len(NOITES):.0f}% do tempo",
    "guincho e conexão": f"em {len(tarde & FALHA)} de {len(FALHA)}. Nas outras, em {len(tarde - FALHA)} de {len(NOITES) - len(FALHA)}",
    "acaso do guincho": f"uma vez em {round(math.comb(len(NOITES), 4) / math.comb(len(tarde), 4))}", "guincho nas outras": f"em mais {len(tarde) - 4}",
    **{f"o guincho em {v}": f"| {NOME_CURTO[v]} | {hora(CAL[v][1])} | {m} | {br(CAL[v][3], 1)} | {br(piso[v], 1)} |"
       for v, m in (("V1", "*não há*"), ("V3", "23h44"), ("V4", "23h46"), ("V5", "*não há*"))},
    **{f"relato de {q}": f"| {dia(n)} | sim | {'**' + br(rodou[n], 1) + '**' if rodou[n] > 1 or not rodou[n] else br(rodou[n], 1)}" for q, n in relatos.items()},
    **{f"o guincho na noite de {q}": f"saiu às {hora(next(s[1] for s in guincho if noite_de(s[1]) == n and s[1].hour == 23))}" for q, n in (("Kayla", relatos["Kayla"]), ("Ruth Ann", relatos["Ruth Ann"]), ("Dale", SUPER_BOWL))},
    "a van do Labor Day": f"das {hora(van[0][1])} às {hora(van[0][2])}", "relato da Wendy": f"| {dia(LABOR)} | **não** | **0,0** |",
    "relato do Dale": f"| {dia(SUPER_BOWL)} | **não** | **0,0** |",
    "usos do cartão da Hannah": f"**{sum(turno(y[0]) > QUATRO['V3'] for y in valid[DONO['V3']])} vezes**",
    "cartão da June": f"o cartão {junes[0]}", "cartões de Peter": f"o **{peter[0]}** para em 11 de março de 2025, e o **{peter[1]}**",
    "notas de combustível": "Nas outras dez notas" if len(senhas) == 11 else "?",
    "pontos no Tableau": f"# {br(len(chamados) + len(toques) + len(achados))}",
    "clique: hotel": f"**{len(marlow)}** chamados, **{noite_lugar['Hotel Marlow']}** entre 22h e 4h",
    "clique: parque": f"**{perto_objetos}** objetos, **{sum(km(LUGAR['Estacionamento de Cravens'], p) <= RAIO and q == 'Walter Boone' for p, q in achados)}** do Walter",
    "clique: ônibus": f"**{sexta4}** embarques", "clique: respostas erradas": f"{sexta4_perdido} é a resposta de quem perdeu o código `04`, e {sexta4_repetido}, a de quem",
    "clique: xerife": f"**{por_lugar[0][0]}: {por_lugar[0][1]}**",
    "o outro lado da lista": f"têm {quiosque} e {patio} chamados no dia inteiro, e **zero** à noite, com {br(em_volta['Halloran Yards'])} embarques em volta",
}
if not gab:
    confere("o gabarito existe", False)
errados = [f"{n} = {v}" for n, v in frases.items() if v not in gab]
confere("os números do gabarito são os do banco", not errados, "; ".join(errados) or f"{len(frases)} frases")
confere("à noite, só o ponto e a serra ficam sem chamado", sem_chamado - {"Quiosque da June", "Halloran Yards"} <= {"Estacionamento de Cravens", "Sunset Rock", "Casa de Walter Boone"}
        and {"Quiosque da June", "Halloran Yards"} <= sem_chamado, sem_chamado)
confere("e nos da serra não há embarque", all(em_volta[l] == 0 for l in sem_chamado - {"Quiosque da June", "Halloran Yards"}))
confere("o primeiro da lista do xerife ganha com folga", por_lugar[0][1] > por_lugar[1][1] + 3, por_lugar[:3])
confere("as três respostas da linha 4 são diferentes", len({sexta4, sexta4_perdido, sexta4_repetido}) == 3, (sexta4, sexta4_perdido, sexta4_repetido))
confere("todo cartão citado no gabarito existe", set(re.findall(r"\b\d{4}-\d{4}\b", gab)) - {"2024-2025"} <= set(cartoes))
RECIBOS = {r for r, in sql("SELECT recibo FROM recibos")} | {l["recibo"] for l in guardados}
ISCA = "R44"                                                             # a história falsa das fichas se apoia neste recibo
confere("todo recibo citado no gabarito existe, menos o da isca", set(re.findall(r"\bR\d\d\b", gab)) - RECIBOS == {ISCA})

# A mesma distância tem mais de uma conta honesta: a do caderno, a do painel e a da esfera.
CONTAS = {
    "a do caderno": km,
    "111 km por grau": lambda a, b: math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0]))),
    "esfera": lambda a, b: 2 * 6371.0088 * math.asin(math.sqrt(
        math.sin(math.radians(b[0] - a[0]) / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0]))
        * math.sin(math.radians(b[1] - a[1]) / 2) ** 2)),
}
contagens = {n: [sum(f(q, x) <= RAIO for x in chamados) for q in [*LUGAR.values(), *PARADA.values()]]
             + [sum(f(q, x) <= RAIO for x, _ in achados) for q in LUGAR.values()] for n, f in CONTAS.items()}
diferem = {n: sum(a != b for a, b in zip(l, contagens["a do caderno"])) for n, l in contagens.items()}
confere("as respostas do clique não mudam com a conta da distância",
        all(contagens[n][:len(LUGAR)] == contagens["a do caderno"][:len(LUGAR)]
            and contagens[n][-len(LUGAR):] == contagens["a do caderno"][-len(LUGAR):] for n in CONTAS), diferem)

for (tabela,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'"):
    n = sql(f"SELECT count(*) FROM {tabela}")[0][0]
    m = re.search(rf"^\| `{tabela}` \| ([\d.]+) linhas", guia, re.M)
    if not m or m.group(1) != br(n):
        confere(f"o guia conta as linhas de {tabela}", False, br(n))

FOLHAS = ["cal", "diego", "harold", "june", "leon", "mabel", "monica", "patrick", "walter"]
VIGIAS = {"neal": "117", "otis": "204", "bobby": "231"}                  # estas três só chegam com as folhas
segredos = "|".join([*DONO.values(), peter[0], junes[0]]) + (
    r"|30\.337|\b43 (?:de|em|das|noites)|4\.627|23h50|23h47|0h58|57,4|8,1|4,2 milhas|18 de 29|4471|2068|1h34|23h58|fuso|Central Time|Eastern|"
    r"adiantad|relógio da linha|ltrim|código da linha|não anotad|sem anotação")
SOCORRO = ["LEIA-ANTES", "empurroes", "sql", "python", "painel"]
vazam = {f: re.findall(segredos, texto(f), re.I) for f in ["README.md", "caderno.ipynb", "mapa-no-painel.md"] + [f"entrevistas/{n}.md" for n in ["como-usar", *FOLHAS]]
         + [f"socorro/{n}.md" for n in SOCORRO]}
vazam = {f: v for f, v in vazam.items() if v}
confere("nenhum arquivo do aluno entrega a solução", not vazam, vazam or "")
reserva = re.findall(r"Neal|Walter|Hargrove|Halloran|linha 6|recibo", texto("socorro/fora-dos-dados.md"))
confere("o arquivo do que está fora dos dados fala do mundo, e não do caso", not reserva, reserva or "")
gente = [p.split()[0] for p, in sql("SELECT nome FROM vitimas")] + ["Neal", "Hargrove", "Otis", "June", "Walter", "Halloran", "caminhão", "caminhonete", "carona"]
caixas = {n: [g for g in gente if g in texto(f"{n}.md")] for n in ("socorro/sql", "socorro/python", "socorro/painel", "mapa-no-painel")}
confere("as caixas de ferramentas não falam do caso", not any(caixas.values()), caixas)
solto = re.sub(r"<details>.*?</details>", "", texto("socorro/empurroes.md") + texto("socorro/fora-dos-dados.md"), flags=re.S)
limites_mapa = [m in texto("mapa-no-painel.md") and m in guia for m in ("-85,385", "-85,235", "34,982", "35,080")]
confere("os limites do mapa são os mesmos no guia e no arquivo do mapa", all(limites_mapa), limites_mapa)
confere("todo empurrão está fechado", "?" not in solto.replace("O que está fora dos dados", ""), re.findall(r"[^\n]*\?", solto))
porcao = [s.count("<details>") for s in texto("socorro/empurroes.md").split("\n## ")[1:]]
confere("são dois empurrões por pergunta, um que serve para todas e um para o pedido devolvido", porcao == [2, 2, 2, 2, 1, 1] and "um que serve para todas" in texto("socorro/LEIA-ANTES.md"), porcao)
confere("o guia avisa que ninguém padronizou nada, sem dizer o quê", "ninguém padronizou nada" in guia)
respostas = re.findall(r"cartão|ônibus|vazio|fuso|objeto|zero|hodômetro|guincho|noite d[aeo] \w+", texto("socorro/empurroes.md"))
confere("nenhum empurrão dá a resposta", not respostas, respostas or "")
dicas = re.findall(r"n[ãa]o\*?\*? aconteceu|nenhum ponto|coisas comuns|ponto nenhum|duplicad|conexão perdida|última viagem de cada", guia)
confere("o guia não diz o método", not dicas, dicas or "")
ficha = {n: texto(f"entrevistas/{n}.md") for n in FOLHAS} | {n: GAVETA[f"cracha-{x}.md"] for n, x in VIGIAS.items()}
senhor = {n: len(re.findall(r"\bo senhor\b(?! Halloran)|\bao senhor\b(?! Halloran)|\bsenhora detetive\b", f)) for n, f in {**ficha, "carta": carta["carta-para-june.md"]}.items()}
confere("nenhuma folha supõe o gênero do detetive", not any(senhor.values()), senhor)
limites = {n: re.findall(r"`\(resposta \d de (\d)\)`", f) for n, f in ficha.items()}
confere("cada folha diz quantas respostas tem", all(len(set(v)) == 1 for v in limites.values()), limites)
confere("são doze pessoas, com quatro respostas cada", len(limites) == 12 and {x for v in limites.values() for x in v} == {"4"})
confere("e o como-usar diz o mesmo das nove que estão à vista", all(re.search(rf"\({n}\.md\) \|[^|]*\| {limites[n][0]} \|", texto("entrevistas/como-usar.md")) for n in FOLHAS))
confere("toda folha recusa pergunta dupla e pergunta larga", all("Uma pergunta por vez" in f and "Pergunta larga" in f for f in ficha.values()))
DIRIGE = {"cal": "DT-1", "mabel": "SP-4", "leon": "SP-4", "diego": "SB-1", "patrick": "SB-1", "harold": "RL-3", "neal": "HY-2", "otis": "HY-2", "bobby": "HY-2"}
confere("cada motorista sabe o código do próprio veículo, que é como as tabelas o chamam", all(v in ficha[n] for n, v in DIRIGE.items()), [n for n, v in DIRIGE.items() if v not in ficha[n]] or "")
confere("a folha do 117 não oferece o álibi, e não traz o nome dele", "Não ofereça álibi" in ficha["neal"] and "**não inventa** um" in ficha["neal"])
confere("toda folha diz quando a conversa acontece", all("Esta conversa acontece em novembro de 2025." in f for f in ficha.values()))
confere("toda folha devolve a pergunta à toa, e o aluno sabe o que isso quer dizer",
        all("`(fora da história, não contou)`" in f for f in ficha.values()) and "Fora da história, não contou" in texto("entrevistas/como-usar.md"))
nomeiam = [n for n, f in ficha.items() if re.search("Neal|Hargrove", f)]
confere("nenhuma das doze folhas diz o nome dele", not nomeiam, nomeiam or "")
confere("só a carta diz, e só a quem pergunta", "Neal Hargrove" in carta["carta-para-june.md"] and carta["carta-para-june.md"].count("Só se perguntarem") >= 3)
confere("a June não diz, e mostra do que tem medo", "**não invente um**" in ficha["june"] and "sem contrato" in ficha["june"] and "carta da sargento Kessler" in ficha["june"])
citados = {n: set(re.findall(r"\bR\d\d\b", f)) - RECIBOS for n, f in ficha.items()}
confere("as doze folhas têm a mesma isca, em um recibo que não existe", all(v == {ISCA} for v in citados.values()) and all("Quigg" in f for f in ficha.values()), citados)
do_aluno = ["README.md", "caderno.ipynb", "mapa-no-painel.md", "entrevistas/como-usar.md"] + [f"socorro/{n}.md" for n in ("LEIA-ANTES", "empurroes", "sql", "python", "painel", "fora-dos-dados")]
confere("a isca só aparece nas folhas e no gabarito", not [f for f in do_aluno if re.search(f"Quigg|{ISCA}", texto(f))] and "Quigg" in gab
        and not re.search("Quigg", tudo) and not any("Quigg" in p for p, *_ in rec))
frase = "ninguém vem buscar"
confere("a frase que a June conta está na carta e no gabarito, e não na ficha", frase in carta["carta-para-june.md"] and frase in gab and frase not in ficha["june"])
confere("o como-usar não diz quem trabalha onde", not re.search(r"Halloran|guincho|Dugan Towing|Scenic Parks|Linen|vigia|trilha", texto("entrevistas/como-usar.md")),
        re.findall(r"Halloran|guincho|Dugan Towing|Scenic Parks|Linen|vigia|trilha", texto("entrevistas/como-usar.md")) or "")
confere("só cinco conversas, no guia e no como-usar", "cinco" in texto("entrevistas/como-usar.md") and "Só dá tempo de ouvir cinco" in guia)
# o que as folhas contam tem que estar nos registros
lista_rl = carros["RL-3"]
salta = {date.fromordinal(b[1].date().toordinal() - 1) for a, b in zip(lista_rl, lista_rl[1:]) if round(b[5] - a[6], 1) > 0}   # a noite que acaba naquela madrugada
fatos = {
    "otis": folha[date(2024, 12, 3)] == "Grady" and any(s[3] == 5.6 and s[4] == "peça" for s in por_dia[date(2024, 12, 3)]),
    "june": folha[date(2025, 3, 1)] == "Hargrove" and date(2025, 3, 1).weekday() == 5,
    "os recibos citados": {i: p for p, i in sql("SELECT pessoa, recibo FROM recibos WHERE recibo IN ('R05', 'R10', 'R17')")} == {"R05": "Cal Dugan", "R10": "Cal Dugan", "R17": "Leon Tate"}
    and next(l for l in guardados if l["recibo"] == "R11")["pagamento"] == "cartão de crédito, titular N. H.",
    "o banco do bobby": any(s[0] == "Kemp" and f"{s[1]:%Y-%m-%d %H:%M}" == "2025-07-24 01:35" and s[4] == "banco" and s[3] == 6.8 for s in carros["HY-2"]),
    "a primeira vez do cartão": min(y[0] for y in valid[DONO["V3"]] if turno(y[0]) > QUATRO["V3"]).date() == date(2025, 3, 1),
    "o fim do fechamento": all(f"{s[2]:%H:%M}" < "19:00" for s in parque if s[2].month == 12) and any(f"{s[2]:%H:%M}" > "22:00" for s in parque if s[2].month == 6),
    "o caminho do walter": all(max(km(LUGAR[l], p) for p, q in achados if q == "Walter Boone") > 1.5 for l in ("Casa de Walter Boone", "Estacionamento de Cravens"))
                           and "não é sempre a mesma" in ficha["walter"],
    "o furgão que roda de dia": "Durante o dia a firma usa o furgão" in ficha["harold"] and len(salta) == 319 and len(lista_rl) == 549
                                and sum(n in FALHA for n in salta) == 27 and {v for v, n in QUATRO.items() if n in salta} == {"V3", "V5"}
                                and all(t in gab for t in ("319 dos 548 dias", "27 das 43 noites", "292 das outras 505"))
                                and sum("caminhonete" in x for x, in sql("SELECT texto FROM depoimentos WHERE depoimento IN ('D17','D18','D19','D20','D21','D22','D24','D26')")) == 6
                                and not any("furgão" in x for x, in sql("SELECT texto FROM depoimentos")),
    "a volta do harold": all("05:30" <= f"{s[2]:%H:%M}" <= "06:15" for s in carros["RL-3"]),
    "bobby": folha[date(2025, 7, 27)] == "Kemp" and date(2025, 7, 27) in FALHA and rodou[date(2025, 7, 27)] < 0.3,
    "cal": "Kayla" in na_rua and bool(guincho_na_rua(SUPER_BOWL)),
    "diego": any(noite_de(s[1]) == QUATRO["V1"] and f"{s[1]:%H:%M}" == "23:05" for s in carros["SB-1"]) and bool(van),
    "leon": any(r[0] == "Leon Tate" and noite_de(r[3]) == QUATRO["V5"] for r in rec),
    "mabel": {s[0] for s in parque if noite_de(s[1]) in (QUATRO["V1"], QUATRO["V5"])} == {"Osei"},
}
confere("o que as folhas das entrevistas contam está nos registros", all(fatos.values()), {k for k, v in fatos.items() if not v} or "")

print("\n== O que o aluno recebe aberto")
aberto = {f: texto(f) for f in [*do_aluno, "kessler.py", "kessler.dat", "socorro/fora-dos-dados.md", *(f"entrevistas/{n}.md" for n in FOLHAS)]}
aberto["caso22.db"] = "\n".join(str(l) for tab, in sql("SELECT name FROM sqlite_master WHERE type = 'table'") for l in sql(f"SELECT * FROM {tab}"))
nomes_ = {f: re.findall(r"\bNeal\b|Hargrove|\bOtis\b|\bGrady\b|\bBobby\b|\bKemp\b|N\. H\.", x) for f, x in aberto.items()}
confere("o nome de nenhum dos três vigias está em arquivo aberto", not any(nomes_.values()), {f: v for f, v in nomes_.items() if v} or f"{len(aberto)} arquivos")
numeros = {f: re.findall(r"crachá (?:n[.º]* ?)?\d|\b0?(?:117|204|231)\b(?! *(?:chamados|linhas))|HY-\d{3}|\b(?:4471|2068|3950)\b", x) for f, x in aberto.items() if f not in ("kessler.dat", "caso22.db")}
confere("nem o número do crachá, nem a senha", not any(numeros.values()), {f: v for f, v in numeros.items() if v} or "")
no_banco = [l for l in aberto["caso22.db"].splitlines() if re.search(r"HY-(?:117|204|231)|'0?(?:117|204|231)'|senha \d", l)]
confere("e o banco também não", not no_banco, no_banco[:2] or "")
confere("o caderno baixa a gaveta e ensina a pedir", all(x in texto("caderno.ipynb") for x in ("kessler.py", "kessler.dat", "from kessler import pedir, pedidos")))
confere("o guia diz quantos pedidos são, e o que não abrir", "**cinco vezes**" in guia and kessler.LIMITE == 5 and "`trancados.py`" in guia)
GERADO = trancados.tranca_tudo(GAVETA["folhas_halloran.csv"], GAVETA["cartao_combustivel.csv"], {"117": do_117["recibos_117.csv"], "204": do_204["recibos_204.csv"]})
confere("o kessler.dat é o que o trancados.py escreve hoje", GERADO == texto("kessler.dat"))

print(f"\n{'TUDO CERTO' if not falhas else str(falhas) + ' FALHA(S)'}")
sys.exit(bool(falhas))
