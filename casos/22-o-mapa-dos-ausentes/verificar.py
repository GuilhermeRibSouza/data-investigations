"""Tenta derrubar o gabarito do Caso 22. Conta o final: não abra antes de terminar.

Um registro só serve de prova se for raro. Por isso cada pista é medida duas vezes:
nas noites do caso e em todas as outras. Se o estranho acontece sempre, ele não prova
nada, e o caso está quebrado. E como este caso esconde a resposta em dados sujos, há
três réguas a mais: quem lê só os depoimentos não chega ao nome, quem não limpa os dados
erra, e tudo o que o gabarito afirma sai do que o detetive recebe. Use depois de rodar
o gerar_dados.py:

    python verificar.py
"""

import itertools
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
print("\n== O caminhão")


def folha_do(veiculo):
    return [(q.strip(), dt(a), dt(b), round(o2 - o1, 1), m.strip().lower(), o1, o2) for q, a, b, o1, o2, m in
            sql("SELECT motorista, saida, volta, hodometro_saida, hodometro_volta, motivo FROM saidas_veiculos WHERE veiculo = ? ORDER BY saida", veiculo)]


def lacunas(lista):
    """(noite, volta de uma, saída da seguinte, milhas que ninguém anotou)"""
    return [(noite_de(a[1]), a[2], b[1], round(b[5] - a[6], 1)) for a, b in zip(lista, lista[1:]) if round(b[5] - a[6], 1) != 0]


saidas = folha_do("HY-2")
carros = {v: folha_do(v) for v, in sql("SELECT DISTINCT veiculo FROM saidas_veiculos")}
confere("nenhum hodômetro anda para trás e nenhuma saída começa antes de a anterior acabar",
        all(g[3] > 0 for l in carros.values() for g in lacunas(l)) and all(a[2] <= b[1] for l in carros.values() for a, b in zip(l, l[1:])))
folha = {}
for s in saidas:
    folha.setdefault(noite_de(s[1]), s[0])
antes, depois = {}, {}
for s in saidas:
    n = noite_de(s[1])
    if s[1] < datetime(n.year, n.month, n.day, 23, 10):
        antes[n] = s[6]
    if s[1] >= datetime(n.year, n.month, n.day) + timedelta(hours=24, minutes=20):
        depois.setdefault(n, s[5])
rodou = {n: round(depois[n] - antes[n], 1) for n in antes if n in depois}
longe = {n for n, m in rodou.items() if m > 2}
curto = {n for n, m in rodou.items() if 0.25 < m < 1.1}
rondas_da = Counter(noite_de(s[1]) for s in saidas if s[4] == "ronda")
faltam_duas = {n for n in longe if rondas_da[n] <= 2}
confere("nas quatro noites o caminhão andou muito entre as rondas", set(QUATRO.values()) <= longe, {v: rodou[n] for v, n in QUATRO.items()})
confere("isso é raro nas outras noites", (len(longe & FALHA), len(longe - FALHA)) == (12, 8), f"{len(rodou)} noites medidas")
confere("duas das vinte são de rondas esquecidas", len(faltam_duas) == 2 and {folha[n] for n in faltam_duas} == {"O. Grady"}, faltam_duas)
certas = longe - faltam_duas
confere("sobram 11 contra 7", (len(certas & FALHA), len(certas - FALHA)) == (11, 7))
confere("de 0,3 a 1 milha, só em cinco noites, todas de atraso e de quem ligou", curto <= FALHA and curto == set(relatos.values()) - {relatos["Priya"]},
        {f"{n:%d/%m/%y}": rodou[n] for n in curto})
paradas_ = sum(rodou[n] <= 0.2 for n in rodou if n not in FALHA) / sum(n not in FALHA for n in rodou)
confere("nas noites comuns ele quase não sai do lugar", paradas_ > 0.85, f"{100 * paradas_:.0f}%")
de_outros = {n for n in FALHA if folha[n] != "N. Hargrove" and n != QUATRO["V5"]}
confere("com outro vigia, nenhuma viagem longa em noite de atraso", not de_outros & (certas | curto), len(de_outros) + 1)
confere("na noite do Super Bowl o caminhão não saiu do lugar", rodou[SUPER_BOWL] == 0)
por_dia = defaultdict(list)
for s in saidas:
    por_dia[noite_de(s[1])].append(s)
buraco = {n: m for n, _, b, m in lacunas(saidas) if noite_de(b) == n and m > 1.9 and n in QUATRO.values()}
confere("em duas das noites as milhas só estão no hodômetro", buraco == {QUATRO["V1"]: 7.2, QUATRO["V3"]: 3.6}, buraco)
v1 = [s for s in por_dia[QUATRO["V1"]]]
confere("a folha da noite de Marcus parece vazia", all(s[4] == "ronda" and s[3] <= 1.8 for s in v1) and len(v1) == 4)
v3 = next(s for s in por_dia[QUATRO["V3"]] if s[1].hour == 23)
confere("a folha da noite de Hannah tem uma ronda na hora da mensagem", v3[1] < datetime(2025, 2, 21, 23, 44) < v3[2] and v3[3] <= 1.8,
        f"{v3[1]:%H:%M} a {v3[2]:%H:%M}, {v3[3]}")
extras = [s for s in saidas if s[4] == "ronda" and s[3] <= 1.8 and s[1].hour == 23]
confere("rondas nessa hora existem em outras noites", len({noite_de(s[1]) for s in extras}) > 25, len(extras))
s4 = next(s for s in por_dia[QUATRO["V4"]] if s[4] == "jantar")
s5 = next(s for s in por_dia[QUATRO["V5"]] if s[1].hour == 23)
confere("a da noite de Peter tem o nome de outro", s5[0] == "O. Grady" and s5[3] == 5.1, f"{s5[1]:%H:%M} a {s5[2]:%H:%M}")
IDA_E_VOLTA = {"V1": 7.1, "V3": 3.5, "V5": 5.0}              # por rua, na malha do OpenStreetMap
for v, m in (("V1", 7.2), ("V3", 3.6), ("V5", s5[3])):
    reta = 2 * km(PONTO, CORPO[v]) / 1.609344
    confere(f"{v}: as milhas cabem na ida e volta até onde o corpo foi achado", 1.0 < m / reta < 2.0 and 0 <= m - IDA_E_VOLTA[v] < 0.2,
            f"{m} milhas, {reta:.1f} em linha reta, {IDA_E_VOLTA[v]} por rua")
esquecidas = [g for g in lacunas(saidas) if noite_de(g[2]) == g[0] and 1.1 < g[3] < 1.9]
confere("esquecer uma ronda não é raro", len(esquecidas) >= 20, len(esquecidas))
rondas = [s for s in saidas if s[4] == "ronda" and 1.1 <= s[3] <= 1.9]
confere("a ronda comum tem de 1,2 a 1,8 milha", len(rondas) > 2000 and min(s[3] for s in rondas) >= 1.2 and max(s[3] for s in rondas) <= 1.8, len(rondas))

jeito = defaultdict(list)
for s in rondas:
    jeito[s[0], noite_de(s[1])].append((s[3], (s[2] - s[1]) / MIN))
media = {k: tuple(sum(y[i] for y in l) / len(l) for i in (0, 1)) for k, l in jeito.items()}
grady = {n: m for (q, n), m in media.items() if q == "O. Grady"}
TROCAS = {date(2025, 8, 5), date(2025, 8, 12), date(2025, 8, 19)}
confere("as três noites mais lentas de Grady são três terças de agosto", set(sorted(grady, key=lambda n: -grady[n][1])[:3]) == TROCAS, len(grady))
confere("e são também as três de rondas mais longas", set(sorted(grady, key=lambda n: -grady[n][0])[:3]) == TROCAS)
neal = [m for (q, n), m in media.items() if q == "N. Hargrove"]
confere("nelas o jeito é o do outro vigia", all(grady[n][0] >= min(m[0] for m in neal) and grady[n][1] >= min(m[1] for m in neal) for n in TROCAS))

print("\n== O guincho e os outros")
guincho = carros["DT-1"]
tarde = {noite_de(s[1]) for s in guincho if s[1].hour == 23 and s[1].minute >= 40}
confere("o guincho sai perto da meia-noite nas quatro noites", set(QUATRO.values()) <= tarde)
base = (len(tarde & FALHA) - 4) / (len(FALHA) - 4), len(tarde - FALHA) / (len(NOITES) - len(FALHA))
confere("e em um terço de todas as outras, com ou sem atraso", all(0.28 < b < 0.42 for b in base) and abs(base[0] - base[1]) < 0.05,
        f"{len(tarde)} de {len(NOITES)}; {base[0]:.0%} e {base[1]:.0%}")
GARAGEM = LUGAR["Dugan Towing"]
CAL = {v: next(s for s in guincho if noite_de(s[1]) == n and s[1].hour == 23) for v, n in QUATRO.items()}
piso = {v: (km(GARAGEM, PONTO) + km(PONTO, CORPO[v]) + km(CORPO[v], GARAGEM)) / 1.609344 for v in QUATRO}
confere("em duas das quatro ele não rodou o bastante, nem em linha reta", [CAL[v][3] >= piso[v] for v in QUATRO] == [True, False, True, False],
        {v: (CAL[v][3], round(piso[v], 1)) for v in QUATRO})
confere("nas outras duas caberia: o rival é de verdade", all(CAL[v][3] > piso[v] + 2 for v in ("V1", "V4")))
pula = {g[0] for g in lacunas(guincho) if noite_de(g[2]) == g[0]}
confere("o caderno dele também tem falhas, mas não nessas noites", len(pula) > 30 and not pula & set(QUATRO.values()), len(pula))
na_rua = [q for q, n in relatos.items() if any(s[1] <= datetime(n.year, n.month, n.day, 23, 59) and s[2] >= datetime(n.year, n.month, n.day, 23, 42) for s in guincho)]
confere("em cinco das seis noites dos relatos o guincho estava na garagem", len(na_rua) == 1, na_rua)
confere("e saiu na noite errada do Dale", SUPER_BOWL in tarde)
parque = carros["SP-4"]
confere("a caminhonete do parque nunca anda depois das 22h30", max((s[2].hour, s[2].minute) for s in parque) < (22, 30))
dias_parque = {g[0] for g in lacunas(parque)}
confere("ela roda de dia em muitas datas, mas não depois das quatro noites", 0.3 < len(dias_parque) / len(parque) < 0.6 and not dias_parque & set(QUATRO.values()))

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
outras_sextas = [r[3] for r in rec if r[0] == "Walter Boone" and r is not w]
confere("os outros cinco recibos são de sexta, na mesma hora", len(outras_sextas) == 5 and all(t.weekday() == 4 and "22:49" <= f"{t:%H:%M}" <= "22:55" for t in outras_sextas))
n_ = next(r for r in rec if r[0] == "Neal Hargrove" and r[3].date() == QUATRO["V4"])
confere("lido sem fuso, o recibo do Neal é um álibi, e não cabe na própria folha", (n_[3] - s4[1]) / MIN < 15,
        f"saiu {s4[1]:%H:%M}, pagou {n_[3]:%H:%M}")
confere("com o fuso, cabe tudo: encosta, estrada e recibo", s4[1] + 60 * MIN < n_[3] + HORA < s4[2] - 30 * MIN,
        f"{s4[1]:%H:%M} -> {n_[3] + HORA:%H:%M} -> {s4[2]:%H:%M}, {s4[3]} milhas")
confere("as milhas passam das 54,6 de ir e voltar de Kimball", s4[3] > 54.6 + 1, f"{s4[3]}")
toque = ultima["V4"][0]
confere("a mensagem lida em Nashville às 22h46 é das 23h46 daqui",
        toque > datetime(2025, 5, 15, 22, 46) and dt(f"2025-05-15 {u6['2025-05-15'][3]}") < datetime(2025, 5, 15, 23, 46) < s4[1],
        f"embarque {toque:%H:%M}, chegada {u6['2025-05-15'][3]}, saída do caminhão {s4[1]:%H:%M}")
confere("todo diesel do guincho cai dentro de uma saída do caderno",
        all(any(s[1] <= r[3] <= s[2] for s in guincho) for r in rec if r[0] == "Cal Dugan"))
senhas = [(noite_de(r[3]), r[5].split("senha de ")[1]) for r in rec if "senha de" in r[5]]
diferentes = [(n, s, folha[n]) for n, s in senhas if folha[n] != s]
confere("a senha do combustível só discorda da folha em 19 de agosto",
        diferentes == [(QUATRO["V5"], "N. Hargrove", "O. Grady")], f"{len(senhas)} notas")
confere("há notas dos dois vigias", {s for _, s in senhas} == {"N. Hargrove", "O. Grady"}, Counter(s for _, s in senhas))
confere("cada nota de combustível cai dentro de uma saída da folha",
        all(any(s[1] <= r[3] <= s[2] and s[4] == "combustível" for s in por_dia[noite_de(r[3])]) for r in rec if r[0] == "Halloran Yards"))
otis = sorted(r[3] for r in rec if r[0] == "Otis Grady")
confere("o Otis estava no hospital enquanto o caminhão andava", otis[0] < s5[2] and otis[1] > s5[2], otis[:2])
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

# ------------------------------------------------- só com os depoimentos ----
print("\n== Só com os depoimentos")
fala = {p: t for p, t in sql("SELECT pessoa, texto FROM depoimentos")}
confere("são 39 depoimentos", len(fala) == 39)
citam = [p for p, t in fala.items() if re.search(r"\bNeal\b|Hargrove", t)]
confere("só o colega de turno diz o nome do vigia", citam == ["Otis Grady"], citam)
confere("ninguém conta que ganhou ou deu um cartão", not [p for p, t in fala.items() if re.search(r"caixa|achados e perdidos|me deram|deu um cartão", t) and "cartão" in t])
confere("Neal não oferece álibi, hora nem recibo", not re.search(r"Kimball|jantar|recibo|maio|onze", fala["Neal Hargrove"]))
confere("June e Otis não falam de quem fica a pé", not re.search(r"a pé|carona|falha|perde", fala["June Albright"] + fala["Otis Grady"]))
confere("ninguém explica a conexão, só pede cinco minutos", [p for p, t in fala.items() if "pedindo cinco minutos" in t] == ["Renata Prado"]
        and not re.search(r"linha 6|linha 9|conex", " ".join(fala.values())))
confere("ninguém fala de fuso nem de relógio de outra cidade", not re.search(r"fuso|uma hora (?:a|de) menos|mais cedo aqui", " ".join(fala.values()), re.I))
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
JEITO = {q: [sum(s_[i] for s_ in l) / len(l) for i in (0, 1)] for q in ("O. Grady", "N. Hargrove") for l in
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
    "noites longas": f"| mais de 2 | **{len(longe & FALHA)}** | {len(longe - FALHA)} |", "noites curtas": f"| de 0,3 a 1 | **{len(curto)}** | 0 |",
    "noites sem medida": f"Em {len(NOITES) - len(rodou)} noites não dá para medir",
    "a proporção": f"{100 * len(certas & FALHA) / len(FALHA & set(rodou)):.0f}% contra {br(100 * len(certas - FALHA) / len(set(rodou) - FALHA), 1)}%",
    "noites paradas": f"em {100 * paradas_:.0f}% das vezes",
    "noites de Grady": f"**{len(grady)} noites** com o nome de Grady",
    "o jeito de cada um": f"Otis faz {br(JEITO['O. Grady'][0], 2)} milha em {JEITO['O. Grady'][1]:.0f} minutos. Neal faz {br(JEITO['N. Hargrove'][0], 2)} em {JEITO['N. Hargrove'][1]:.0f}",
    "guincho": f"**{len(tarde)} das {len(NOITES)} noites**, {100 * len(tarde) / len(NOITES):.0f}% do tempo",
    "acaso do guincho": f"uma vez em {round(math.comb(len(NOITES), 4) / math.comb(len(tarde), 4))}", "guincho nas outras": f"em mais {len(tarde) - 4}",
    **{f"milhas do guincho em {v}": f"| {NOME_CURTO[v]} | {br(CAL[v][3], 1)} | {br(piso[v], 1)} |" for v in QUATRO},
    **{f"relato de {q}": f"| {dia(n)} | sim | {'**' + br(rodou[n], 1) + '**' if rodou[n] > 1 else br(rodou[n], 1)}" for q, n in relatos.items()},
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
segredos = "|".join([*DONO.values(), peter[0], junes[0]]) + (
    r"|30\.337|\b43 (?:de|em|das|noites)|4\.627|23h50|23h47|0h58|56,3|7,2|3,6 milhas|1h34|23h58|fuso|Central Time|Eastern|"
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
respostas = re.findall(r"cartão|ônibus|vazio|fuso|objeto|zero|hodômetro|guincho|noite d[aeo] \w+", texto("socorro/empurroes.md"))
confere("nenhum empurrão dá a resposta", not respostas, respostas or "")
dicas = re.findall(r"n[ãa]o\*?\*? aconteceu|nenhum ponto|coisas comuns|ponto nenhum|duplicad|conexão perdida|última viagem de cada", guia)
confere("o guia não diz o método", not dicas, dicas or "")
senhor = {n: len(re.findall(r"\bo senhor\b(?! Halloran)|\bao senhor\b(?! Halloran)|\bsenhora detetive\b", texto(f"entrevistas/{n}.md"))) for n in FOLHAS}
confere("nenhuma folha supõe o gênero do detetive", not any(senhor.values()), senhor)
limites = {n: re.findall(r"`\(resposta \d de (\d)\)`", texto(f"entrevistas/{n}.md")) for n in FOLHAS}
confere("cada folha diz quantas respostas tem", all(len(set(v)) == 1 for v in limites.values()), limites)
confere("e o como-usar diz o mesmo", all(re.search(rf"\({n}\.md\) \|[^|]*\| {limites[n][0]} \|", texto("entrevistas/como-usar.md")) for n in FOLHAS))
confere("toda folha recusa pergunta dupla e pergunta larga", all("Uma pergunta por vez" in texto(f"entrevistas/{n}.md") and "Pergunta larga" in texto(f"entrevistas/{n}.md") for n in FOLHAS))
confere("a folha do Neal não oferece o álibi", "Não ofereça álibi" in texto("entrevistas/neal.md"))

print(f"\n{'TUDO CERTO' if not falhas else str(falhas) + ' FALHA(S)'}")
sys.exit(bool(falhas))
