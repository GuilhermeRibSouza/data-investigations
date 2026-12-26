"""Tenta derrubar o gabarito do Caso 22. Conta o final: não abra antes de terminar.

Um registro só serve de prova se for raro. Por isso cada pista é medida duas vezes:
nas noites do caso e em todas as outras. Se o estranho acontece sempre, ele não prova
nada, e o caso está quebrado. Use depois de rodar o gerar_dados.py:

    python verificar.py
"""

import itertools
import json
import math
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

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

# ------------------------------------------------------- o vazio do mapa ----
print("\n== O vazio")
chamados = [(la, lo) for la, lo in sql("SELECT latitude, longitude FROM chamados")]
embarques = Counter(p for p, in sql("SELECT parada FROM validacoes"))
RAIO = 0.5
perto_de = {p: sum(km(q, x) < RAIO for x in chamados) for p, q in PARADA.items()}
zeros = {p for p, n in perto_de.items() if n == 0}
confere("o ponto da Broad com a 27th não tem chamado nenhum por perto", FIM6 in zeros, [NOME[p] for p in zeros])
confere("e é um dos dois pontos com mais embarques da noite", FIM6 in dict(embarques.most_common(2)),
        [(NOME[p], n) for p, n in embarques.most_common(3)])
outros = [perto_de[p] for p, _ in embarques.most_common(15) if p != FIM6]
confere("os outros pontos movimentados têm chamados", min(outros) >= 2, sorted(outros))
confere("os outros vazios quase não têm passageiro", all(embarques[p] < 200 for p in zeros - {FIM6}),
        {NOME[p]: embarques[p] for p in zeros})
confere("todo chamado e todo objeto cabem no quadro do mapa",
        all(34.982 <= p[0] <= 35.080 and -85.385 <= p[1] <= -85.235 for p in chamados + [a for a, _ in achados]))
anel = [sum(a <= km(PONTO, x) < b for x in chamados) / (math.pi * (b * b - a * a)) for a, b in ((0.5, 0.65), (0.9, 1.2))]
confere("a borda do vazio não é um corte de compasso", anel[0] < 0.6 * anel[1], [round(x, 1) for x in anel])
confere("nenhum chamado entre a rodovia e o riacho, dos dois lados da Broad",
        not any(35.0222 <= la <= 35.0291 and -85.3200 <= lo <= -85.3112 for la, lo in chamados))

# --------------------------------------------------------------- cartões ----
print("\n== Os cartões")
valid = defaultdict(list)
for cartao, t, linha, parada in sql("SELECT * FROM validacoes ORDER BY data_hora"):
    valid[cartao].append((dt(t), linha, parada))
cartoes = {l[0]: l[1:] for l in sql("SELECT * FROM cartoes")}


def candidatos(filtro):
    return [x for x, l in cartoes.items() if filtro(x, l)]


def usa(cartao, linha, ponto):
    return sum(l == linha and km(PARADA[p], ponto) < 0.12 for _, l, p in valid[cartao])


M = candidatos(lambda x, l: x.endswith("0619"))
H = candidatos(lambda x, l: l[2] == "2024-10-01")
D = candidatos(lambda x, l: x.endswith("0707"))
P = candidatos(lambda x, l: l[1] == "Hotel Marlow")
confere("há mais de um cartão para cada pista", (len(M), len(H), len(D), len(P)) == (2, 3, 2, 6), (len(M), len(H), len(D), len(P)))
marcus = [x for x in M if usa(x, "6", LUGAR["Hospital St. Brendan"])]
hannah = [x for x in H if usa(x, "6", LUGAR["Ducky Wash & Dry"])]
denise = [x for x in D if usa(x, "6", LUGAR["Edifício Corwin"])]
peter = [x for x in P if usa(x, "6", LUGAR["Hotel Marlow"]) and valid[x][-1][0].date() < date(2025, 9, 1)]
confere("mas só um serve em cada caso", [len(x) for x in (marcus, hannah, denise, peter)] == [1, 1, 1, 1])
DONO = {"V1": marcus[0], "V3": hannah[0], "V4": denise[0], "V5": peter[0]}
confere("os outros cartões do hotel continuam em uso até o fim de outubro",
        all(valid[x][-1][0].date() > date(2025, 10, 20) for x in P if x != peter[0]))
ultima = {}
for v, x in DONO.items():
    noite = [y for y in valid[x] if noite_de(y[0]) == QUATRO[v]]
    ultima[v] = noite[-1] if noite else None
    confere(f"{v}: na última noite entrou no 6 e nunca no 9", [y[1] for y in noite] == ["6"],
            f"{noite[0][0]:%d/%m %H:%M} em {NOME[noite[0][2]]}")
    depois = [y for y in valid[x] if noite_de(y[0]) > QUATRO[v]]
    if v == "V3":
        confere("o cartão da Hannah volta a ser usado depois da morte", len(depois) > 10,
                f"{len(depois)} vezes, de {depois[0][0]:%d/%m} a {depois[-1][0]:%d/%m}")
        confere("sempre no 9, sempre no ponto da Broad com a 27th", {y[1:] for y in depois} == {("9", COMECO9)})
        uso_depois = {y[0].date() for y in depois}
    else:
        confere(f"{v}: o cartão nunca mais aparece", not depois)
junes = [x for x, l in valid.items() if len(l) > 300 and {y[1:] for y in l} == {("9", COMECO9)}
         and not any(date(2025, 3, 3) <= y[0].date() <= date(2025, 3, 28) for y in l)
         and l[0][0].date() < date(2025, 2, 1) and l[-1][0].date() > date(2025, 9, 1)]
confere("um cartão só para exatamente enquanto o da Hannah é usado", len(junes) == 1, junes)
confere("o primeiro sábado de março de 2025 é dia 1º", date(2025, 3, 1).weekday() == 5)

# ---------------------------------------------------- a última viagem -------
print("\n== As noites em que o 6 perde o 9")
u6 = {n: l for n, *l in sql("SELECT noite, saida_prevista, saida_real, chegada_prevista, chegada_real FROM ultimas_viagens WHERE linha = '6'")}
u9 = {n: l for n, *l in sql("SELECT noite, saida_prevista, saida_real, chegada_prevista, chegada_real FROM ultimas_viagens WHERE linha = '9'")}
FALHA = {date.fromisoformat(n) for n in u6 if u6[n][3] > u9[n][1]}
NOITES = [date.fromisoformat(n) for n in u6]
confere("são 43 em 549 noites", (len(FALHA), len(NOITES)) == (43, 549), f"{100 * len(FALHA) / len(NOITES):.1f}%")
confere("as quatro noites estão entre elas", set(QUATRO.values()) <= FALHA)
chance4 = math.comb(len(NOITES) - 4, len(FALHA) - 4) / math.comb(len(NOITES), len(FALHA))
confere("por acaso, quatro em quatro é quase impossível", chance4 < 1e-4, f"1 em {round(1 / chance4):,}".replace(",", "."))
oficiais = {v: date.fromisoformat(l[4]) for v, l in VIT.items()}
confere("pelas datas oficiais, só três das seis", sum(d in FALHA for d in oficiais.values()) == 3)
confere("o 6 nunca empata com o 9", all(u6[n][3] != u9[n][1] for n in u6))
folga = min(int(u9[n][1][3:]) - int(u6[n][3][3:]) for n in u6 if u6[n][3] <= u9[n][1])
confere("nas noites boas sobra pelo menos um minuto", folga >= 1, folga)
ANDADO = [0.0]                       # km de linha até cada parada do 6
par6 = [p for p, in sql("SELECT parada FROM paradas WHERE linha = '6' ORDER BY ordem")]
for a, b in zip(par6, par6[1:]):
    ANDADO.append(ANDADO[-1] + km(PARADA[a], PARADA[b]))


def no_ultimo_6(t, linha, parada):
    """O embarque foi na última viagem do 6, e não na de meia hora antes?"""
    if linha != "6":
        return False
    n = noite_de(t)
    previsto = datetime(n.year, n.month, n.day, 22, 50) + 41 * MIN * (ANDADO[par6.index(parada)] / ANDADO[-1])
    return t > previsto - 12 * MIN


trocam = defaultdict(lambda: [0, 0])
for x, l in valid.items():
    por_noite = defaultdict(list)
    for t, linha, parada in l:
        por_noite[noite_de(t)].append((t, linha, parada))
    habito = sum({"6", "9"} <= {y[1] for y in n} for n in por_noite.values())
    if habito < 5:
        continue
    for n, ys in por_noite.items():
        if any(no_ultimo_6(*y) for y in ys):
            trocam[n in FALHA][0] += 1
            trocam[n in FALHA][1] += "9" not in {y[1] for y in ys}
confere("quem troca do 6 para o 9 falha pouco nas noites boas", trocam[False][1] / trocam[False][0] < 0.03,
        f"{trocam[False][1]} de {trocam[False][0]}")
confere("e falha sempre nas noites de atraso", trocam[True][1] == trocam[True][0], trocam[True][0])
a_pe = Counter()
for x, l in valid.items():
    for t, linha, parada in l:
        if no_ultimo_6(t, linha, parada) and noite_de(t) in QUATRO.values() and sum(y[1] == "9" for y in l) >= 5:
            a_pe[noite_de(t)] += 1
confere("nas quatro noites no máximo três ficaram a pé, e na da Denise foram três",
        max(a_pe.values()) <= 3 and a_pe[QUATRO["V4"]] == 3, {f"{k:%d/%m/%y}": v for k, v in a_pe.items()})
sumidos = []
for x, l in valid.items():
    t, linha, _ = l[-1]
    if len(l) >= 20 and linha == "6" and noite_de(t) in FALHA and t.hour >= 22 and sum(y[1] == "9" for y in l) >= 5:
        sumidos.append((x, noite_de(t)))
confere("cartões que param numa noite de atraso são poucos", len(sumidos) <= 6,
        [(x, f"{n:%d/%m/%y}") for x, n in sumidos])
relatos = [date(2024, 10, 31), date(2024, 11, 27), date(2025, 3, 9), date(2025, 6, 12), date(2025, 4, 20), date(2025, 7, 3)]
confere("os seis relatos da linha de denúncias caem em noites de atraso", set(relatos) <= FALHA)
confere("as noites da Carol e do Dennis foram normais", not {date(2024, 11, 3), date(2025, 9, 27)} & FALHA)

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
print("\n== O caminhão")
saidas = [(q, dt(a), dt(b), round(o2 - o1, 1), m, o1, o2) for q, a, b, o1, o2, m in
          sql("SELECT motorista, saida, volta, hodometro_saida, hodometro_volta, motivo FROM saidas_veiculos WHERE veiculo = 'HY-2' ORDER BY saida")]
buracos = 0
for (v,) in sql("SELECT DISTINCT veiculo FROM saidas_veiculos"):
    l = sql("SELECT hodometro_saida, hodometro_volta, saida, volta FROM saidas_veiculos WHERE veiculo = ? ORDER BY saida", v)
    buracos += sum(a[1] != b[0] or a[3] > b[2] for a, b in zip(l, l[1:]))
confere("nenhum hodômetro pula e nenhuma saída começa antes de a anterior acabar", buracos == 0, buracos)


def folha_de(n):
    return next(s[0] for s in saidas if noite_de(s[1]) == n)


def janela(t):
    return t.hour == 23 and t.minute >= 40


tarde = [s for s in saidas if janela(s[1])]
nas_falhas = {noite_de(s[1]) for s in tarde if noite_de(s[1]) in FALHA}
nas_boas = {noite_de(s[1]) for s in tarde if noite_de(s[1]) not in FALHA}
confere("nas quatro noites o caminhão sai entre 23h40 e meia-noite", set(QUATRO.values()) <= nas_falhas,
        {v: next(f"{s[1]:%H:%M}-{s[2]:%H:%M} {s[3]}mi {s[0]} {s[4]}" for s in tarde if noite_de(s[1]) == n) for v, n in QUATRO.items()})
confere("saídas assim são raras nas noites boas", len(nas_boas) / (len(NOITES) - len(FALHA)) < 0.02,
        f"{len(nas_falhas)} de {len(FALHA)} noites de atraso, {len(nas_boas)} de {len(NOITES) - len(FALHA)} das outras")
for v in ("V1", "V3", "V5"):
    s = next(x for x in tarde if noite_de(x[1]) == QUATRO[v])
    reta = 2 * km(PONTO, CORPO[v]) / 1.609344
    confere(f"{v}: as milhas cabem na ida e volta até onde o corpo foi achado", 1.0 < s[3] / reta < 2.0,
            f"{s[3]} milhas, {reta:.1f} em linha reta")
    confere(f"{v}: o ônibus chegou antes de o caminhão sair",
            0 < (s[1] - dt(f"{QUATRO[v]} {u6[str(QUATRO[v])][3]}")) / MIN < 16, u6[str(QUATRO[v])][3])
param = {x: n for x, n in sumidos if n in nas_falhas and x not in DONO.values()}
confere("numa noite em que o caminhão saiu, só para mais um cartão: o do Jerome, que comprou um carro",
        list(param.values()) == [date(2025, 4, 20)], param)
confere("nas seis noites dos relatos a folha mostra o caminhão saindo", set(relatos) <= nas_falhas)
de_outros = {n for n in FALHA if folha_de(n) != "N. Hargrove" and n != QUATRO["V5"]}
confere("com outro vigia de serviço, ele nunca sai nas noites de atraso", not de_outros & nas_falhas, len(de_outros))
largas = []
for a, b in ((700, 719), (695, 719), (630, 780)):
    longe = {noite_de(s[1]) for s in saidas if s[3] > 2 and a <= (s[1].hour * 60 + s[1].minute - 720) % 1440 <= b}
    largas.append((len(longe & FALHA), len(longe - FALHA)))
confere("as saídas longas resistem a janelas maiores", largas == [(11, 2), (11, 3), (11, 4)], largas)
confere("nenhuma ronda do Otis passa de 1,8 milha",
        not [s for s in saidas if s[0] == "O. Grady" and s[4] == "ronda" and s[3] > 1.8 and noite_de(s[1]) != QUATRO["V5"]])
rondas = [s[3] for s in saidas if s[4] == "ronda" and not janela(s[1]) and s[1].hour != 1]
confere("a ronda comum tem de 1,2 a 1,8 milha", sorted(rondas)[len(rondas) // 100] >= 1.2 and sorted(rondas)[-len(rondas) // 100] <= 1.8,
        f"{min(rondas)} a {max(rondas)}")
guincho = [(dt(a), dt(b)) for a, b in sql("SELECT saida, volta FROM saidas_veiculos WHERE veiculo = 'DT-1'")]
livre = {}
for v, n in QUATRO.items():
    t = dt(f"{n} {u6[str(n)][3]}")
    livre[v] = not any(a < t + 25 * MIN and b > t for a, b in guincho)
confere("o guincho estava em serviço nas quatro noites", not any(livre.values()))
fora = [n for n in relatos if not any(a <= (s := next(x[1] for x in tarde if noite_de(x[1]) == n)) <= b for a, b in guincho)]
confere("o guincho estava na garagem em três das seis noites dos relatos", len(fora) == 3, len(fora))
horas = Counter(f"{a:%H:%M}" for a, _ in guincho if noite_de(a) in QUATRO.values())
confere("as noites do caso não repetem horários no caderno do guincho", max(horas.values()) == 1, horas.most_common(2))
parque = [dt(b) for b, in sql("SELECT volta FROM saidas_veiculos WHERE veiculo = 'SP-4'")]
confere("a caminhonete do parque nunca anda depois das 22h30", max(t.hour * 60 + t.minute for t in parque) < 22 * 60 + 30)

# ------------------------------------------------------ recibos e fuso ------
print("\n== Recibos e fuso")
rec = [(p, l, cid, papel(t), i, como) for p, l, cid, t, i, como in
       sql("SELECT pessoa, estabelecimento, cidade, impresso, itens, pagamento FROM recibos")]
HORA = timedelta(hours=1)
w = next(r for r in rec if r[0] == "Walter Boone" and r[3].date() == QUATRO["V3"])
mensagem_h = datetime(2025, 2, 21, 23, 44)
confere("lido sem fuso, sobra tempo para o Walter voltar", w[3] + 35 * MIN < mensagem_h, w[3])
confere("com o fuso, ele paga em Kimball depois da mensagem dela", w[3] + HORA > mensagem_h, w[3] + HORA)
velocidade = 27.3 / ((w[3] + HORA - mensagem_h) / HORA)
confere("e a viagem seria impossível", velocidade > 100, f"{velocidade:.0f} milhas por hora")
n_ = next(r for r in rec if r[0] == "Neal Hargrove" and r[3].date() == QUATRO["V4"])
s4 = next(s for s in tarde if noite_de(s[1]) == QUATRO["V4"])
confere("lido sem fuso, o álibi do Neal desmente a própria folha", (n_[3] - s4[1]) / MIN < 15,
        f"saiu {s4[1]:%H:%M}, pagou {n_[3]:%H:%M}")
confere("com o fuso, cabe tudo: encosta, estrada e recibo", s4[1] + 60 * MIN < n_[3] + HORA < s4[2] - 30 * MIN,
        f"{s4[1]:%H:%M} -> {n_[3] + HORA:%H:%M} -> {s4[2]:%H:%M}, {s4[3]} milhas")
confere("as milhas passam das 54,6 de ir e voltar de Kimball", s4[3] > 54.6 + 1, f"{s4[3]}")
toque = ultima["V4"][0]
confere("a mensagem lida em Nashville às 22h46 é das 23h46 daqui",
        toque > datetime(2025, 5, 15, 22, 46) and dt(f"2025-05-15 {u6['2025-05-15'][3]}") < datetime(2025, 5, 15, 23, 46) < s4[1],
        f"embarque {toque:%H:%M}, chegada {u6['2025-05-15'][3]}, saída do caminhão {s4[1]:%H:%M}")
confere("todo diesel do guincho cai dentro de uma saída do caderno",
        all(any(a <= r[3] <= b for a, b in guincho) for r in rec if r[0] == "Cal Dugan"))
senhas = [(noite_de(r[3]), r[5].split("senha de ")[1]) for r in rec if "senha de" in r[5]]
folha = {noite_de(s[1]): s[0] for s in saidas}
diferentes = [(n, s, folha[n]) for n, s in senhas if folha[n] != s]
confere("a senha do combustível só discorda da folha em 19 de agosto",
        diferentes == [(QUATRO["V5"], "N. Hargrove", "O. Grady")], f"{len(senhas)} notas")
confere("há notas dos dois vigias", {s for _, s in senhas} == {"N. Hargrove", "O. Grady"}, Counter(s for _, s in senhas))
notas_ok = all(any(noite_de(s[1]) == noite_de(r[3]) and s[1] <= r[3] <= s[2] and s[4] == "combustível" for s in saidas)
               for r in rec if r[0] == "Halloran Yards")
confere("cada nota de combustível cai dentro de uma saída da folha", notas_ok)
otis = sorted(r[3] for r in rec if r[0] == "Otis Grady")
s5 = next(s for s in tarde if noite_de(s[1]) == QUATRO["V5"])
confere("o Otis estava no hospital enquanto o caminhão andava", otis[0] < s5[2] and otis[1] > s5[2], otis[:2])
confere("na folha, o Neal estava de serviço no sábado do cartão", folha[date(2025, 3, 1)] == "N. Hargrove")
grant = [r[3] for r in rec if r[0] == "Grant Sewell" and r[3].date() == date(2025, 9, 27)]
confere("o recibo desmente o 'fui direto para casa' do Grant", grant and grant[0].hour == 21, grant)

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
CASAL = {v: next(s for s in tarde if noite_de(s[1]) == n) for v, n in QUATRO.items()}
NOME_CURTO = {"V1": "Marcus", "V3": "Hannah", "V4": "Denise", "V5": "Peter"}
por_ponto = [(p, n) for p, n in embarques.most_common(6)]
perto_objetos = sum(km(LUGAR["Estacionamento de Cravens"], p) <= RAIO for p, _ in achados)
marlow = [dt(t) for t, la, lo in sql("SELECT data_hora, latitude, longitude FROM chamados")
          if km(LUGAR["Hotel Marlow"], (la, lo)) <= RAIO]
sexta4 = sum(dt(t).weekday() == 4 for t, in sql("SELECT data_hora FROM validacoes WHERE linha = '4'"))
por_lugar = Counter({l: sum(km(q, x) <= RAIO for x in chamados) for l, q in LUGAR.items()}).most_common()
sem_chamado = {l for l, n in por_lugar if n == 0}
no_6 = {v: {noite_de(y[0]) for y in valid[x] if y[1] == "6"} for v, x in DONO.items()}
frases = {
    "centro dos seis pontos": f"**{round(1000 * km(centro, casa), -1):.0f} metros**",
    "sorteio de objetos": f"**{100 * perto:.0f}%** dos sorteios",
    "objetos do Walter": f"**{do_walter} dos {len(achados)} objetos**",
    "objetos da encosta": f"# {len(encosta)} dos {len(achados)}",
    "noites de atraso": f"**{len(FALHA)} noites em {len(NOITES)}**",
    "chance": f"**{br(round(1 / chance4))}**",
    "chance entre as noites de cada um": f"**{br(round(1 / math.prod(len(d & FALHA) / len(d) for d in no_6.values())))}**",
    "rondas comuns": f"**{br(sum(1.2 <= s[3] <= 1.8 and s[4] == 'ronda' for s in saidas))} rondas**",
    "quem troca nas noites boas": f"**{100 * (1 - trocam[False][1] / trocam[False][0]):.0f}%** das vezes",
    **{f"último embarque de {v}": f"| {DONO[v]} | {dia(ultima[v][0])}, {hora(ultima[v][0])} | {NOME[ultima[v][2]]} |" for v in QUATRO},
    **{f"ônibus na noite de {v}": f"| {dia(n)}, {NOME_CURTO[v]} | {hora(u6[str(n)][3])} | {hora(u9[str(n)][1])} |"
       for v, n in QUATRO.items()},
    **{f"caminhão na noite de {v}": f"| {NOME_CURTO[v]} | {hora(u6[str(QUATRO[v])][3])} | {hora(s[1])} | {hora(s[2])} | {br(s[3], 1)} |"
       for v, s in CASAL.items()},
    **{f"embarques em {NOME[p]}": f"| {br(n)} | {perto_de[p]} |".replace("| 4.617 | 0 |", "| **4.617** | **0** |") for p, n in por_ponto},
    "as linhas no mapa": "{}, {}, {} e {} metros".format(*(f"{round(1000 * passam[v], -1):.0f}" for v in QUATRO)),
    "trocas dos pares": f"{melhor} das 24 combinações",
    "saídas tarde": f"**{len(nas_falhas)} das {len(FALHA)}** noites de conexão perdida, e em **{len(nas_boas)} das outras {len(NOITES) - len(FALHA)}**",
    "usos do cartão da Hannah": f"**{sum(noite_de(y[0]) > QUATRO['V3'] for y in valid[DONO['V3']])} vezes**",
    "cartão da June": f"o cartão {junes[0]}",
    "clique: hotel": f"**{len(marlow)}** chamados, **{sum(t.hour >= 22 or t.hour < 4 for t in marlow)}** entre 22h e 4h",
    "clique: parque": f"**{perto_objetos}** objetos, **{sum(km(LUGAR['Estacionamento de Cravens'], p) <= RAIO and q == 'Walter Boone' for p, q in achados)}** do Walter",
    "clique: ônibus": f"**{sexta4}** embarques",
    "clique: xerife": f"**{por_lugar[0][0]}: {por_lugar[0][1]}**",
}
if not gab:
    confere("o gabarito existe", False)
errados = [f"{n} = {v}" for n, v in frases.items() if v not in gab]
confere("os números do gabarito são os do banco", not errados, "; ".join(errados) or f"{len(frases)} frases")
confere("quatro lugares sem chamado nenhum",
        sem_chamado == {"Estacionamento de Cravens", "Sunset Rock", "Quiosque da June", "Halloran Yards"}, sem_chamado)
confere("o primeiro da lista do xerife ganha com folga", por_lugar[0][1] > por_lugar[1][1] + 3, por_lugar[:3])
confere("todo cartão citado no gabarito existe", set(re.findall(r"\b\d{4}-\d{4}\b", gab)) - {"2024-2025"} <= set(cartoes))
confere("todo recibo citado no gabarito existe",
        set(re.findall(r"\bR\d\d\b", gab)) <= {r for r, in sql("SELECT recibo FROM recibos")})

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

FOLHAS = ["walter", "monica", "june", "otis", "neal"]
segredos = (r"2520-0619|3864-4993|6087-0707|1186-3116|3068-5634|30\.337|\b43 (?:de|em|das|noites)|4\.617|23h50|0h58|56,3|1h34|"
            r"23h58|fuso|Central Time|Eastern")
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
respostas = re.findall(r"cartão|ônibus|vazio|fuso|objeto|zero|noite d[aeo] \w+", texto("socorro/empurroes.md"))
confere("nenhum empurrão dá a resposta", not respostas, respostas or "")
dicas = re.findall(r"n[ãa]o\*?\*? aconteceu|nenhum ponto|coisas comuns|ponto nenhum", guia)
confere("o guia não diz o método", not dicas, dicas or "")
senhor = {n: len(re.findall(r"\bo senhor\b(?! Halloran)|\bao senhor\b(?! Halloran)|\bsenhora detetive\b", texto(f"entrevistas/{n}.md"))) for n in FOLHAS}
confere("nenhuma folha supõe o gênero do detetive", not any(senhor.values()), senhor)
limites = {n: re.findall(r"`\(resposta \d de (\d)\)`", texto(f"entrevistas/{n}.md")) for n in FOLHAS}
confere("cada folha diz quantas respostas tem", all(len(set(v)) == 1 for v in limites.values()), limites)

print(f"\n{'TUDO CERTO' if not falhas else str(falhas) + ' FALHA(S)'}")
sys.exit(bool(falhas))
