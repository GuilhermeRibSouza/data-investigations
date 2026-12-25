"""Tenta derrubar o gabarito do Caso 21. Conta o final: não abra antes de terminar.

Um registro só serve de prova se for raro. Por isso cada pista é medida duas vezes:
na noite do crime e em todas as outras. Se o estranho acontece sempre, ele não prova
nada, e o caso está quebrado. Use depois de rodar o gerar_dados.py:

    python verificar.py
"""

import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
c = sqlite3.connect(f"file:{(AQUI / 'caso21.db').as_posix()}?mode=ro", uri=True)
falhas = 0


def confere(nome, ok, detalhe=""):
    global falhas
    falhas += not ok
    print(("ok    " if ok else "FALHA ") + nome + (f": {detalhe}" if detalhe != "" else ""))


def dt(t):
    return datetime.strptime(t, "%Y-%m-%d %H:%M")


def sql(consulta, *args):
    return c.execute(consulta, args).fetchall()


H = timedelta(hours=1)
MIN = timedelta(minutes=1)

# ---------------------------------------------------------------- crachá ----
print("\n== Crachá")
porta, camaras = defaultdict(list), defaultdict(list)
for t, nome, leitor, sentido in sql("SELECT * FROM cracha ORDER BY data_hora_local"):
    (porta[nome] if leitor == "portaria" else camaras[nome, leitor]).append((dt(t), sentido))

seguidas = [(n, a[0], b[0]) for n, l in porta.items() for a, b in zip(l, l[1:]) if a[1] == b[1]]
confere("só o Ivo tem duas saídas seguidas na portaria",
        [(n, a, b) for n, a, b in seguidas]
        == [("Ivo Haas", dt("2025-11-11 22:05"), dt("2025-11-12 00:31"))], len(seguidas))
confere("depois da 0h14 o crachá do Nivaldo nunca mais aparece",
        max(t for t, _ in porta["Nivaldo Brum"]) == dt("2025-11-12 00:14"))
confere("em outros dias o Ivo só vai embora depois das 23h",
        all(t.hour == 23 for t, x in porta["Ivo Haas"] if x == "saída"
            and t not in (dt("2025-11-11 22:05"), dt("2025-11-12 00:31"))))
confere("o Nivaldo nunca abriu câmara", not any(n == "Nivaldo Brum" for n, _ in camaras))

INICIO, FINAL = dt("2025-11-01 00:00"), dt("2025-11-12 23:59")


def presencas(nome):
    """Períodos dentro da fábrica, pelo crachá da portaria."""
    blocos, entrou = [], (INICIO if porta[nome][0][1] == "saída" else None)
    for t, sentido in porta[nome]:
        if sentido == "entrada":
            entrou = t
        elif entrou:
            blocos.append((entrou, t))
            entrou = None
    return blocos + ([(entrou, FINAL)] if entrou else [])


def dentro(nome, a, b=None):
    return any(x <= a and (b or a) <= y for x, y in presencas(nome))


saidas = [t for t, s in porta["Nivaldo Brum"] if s == "saída"]
cedo = [t for t in saidas if t.hour < 6]
confere("a 0h14 é a única saída do Nivaldo antes das 6h", cedo == [dt("2025-11-12 00:14")],
        f"{len(cedo)} em {len(saidas)}")
liberados = {"Ivo Haas", "Doralice Mendes", "Everaldo Rocha"}
confere("só gente liberada abre a câmara 2",
        {n for n, l in camaras if l == "câmara 2"} <= liberados)

movimentos = defaultdict(list)
par = True
for (nome, leitor), l in camaras.items():
    par &= len(l) % 2 == 0
    for a, b in zip(l[::2], l[1::2]):
        par &= a[1] == "entrada" and b[1] == "saída"
        movimentos[nome].append((a[0], b[0], leitor))
confere("toda entrada em sala tem a sua saída", par)
juntos = [n for n, l in movimentos.items()
          for i, a in enumerate(l) for b in l[i + 1:] if a[0] < b[1] and b[0] < a[1]]
confere("ninguém está em duas salas ao mesmo tempo", not juntos, len(juntos))
fora = [(n, a) for n, l in movimentos.items() for a, b, _ in l if not dentro(n, a, b)]
confere("só o Ivo abre sala sem ter entrado na fábrica",
        {n for n, _ in fora} == {"Ivo Haas"} and len(fora) == 2, len(fora))

NOITE = dt("2025-11-11 23:30")
frio = {n: any(a <= NOITE <= b and l == "câmara 1" for a, b, l in movimentos[n])
        for n in ("Everaldo Rocha", "Jair Steiner")}
confere("às 23h30 Everaldo e Jair estavam na câmara 1", all(frio.values()))
confere("às 23h30 a Doralice não estava na fábrica", not dentro("Doralice Mendes", NOITE))
depois = {n for n in porta if n != "Nivaldo Brum" and dentro(n, dt("2025-11-12 00:20"))}
confere("depois da meia-noite, com entrada registrada, só o turno da noite",
        depois == {"Jandir Possamai", "Everaldo Rocha", "Jair Steiner", "Cleusa Deon"})
confere("o vigia estava lá à meia-noite e às 5h40",
        dentro("Jandir Possamai", dt("2025-11-12 00:00"), dt("2025-11-12 05:40")))

# -------------------------------------------------------------- descargas ----
print("\n== Descargas")
D = [(i, b, dt(ch), dt(ini), dt(fim), e, br, g, conf) for i, b, ch, ini, fim, e, br, g, conf in
     sql("SELECT * FROM descargas ORDER BY chegada_local")]
novembro = [d for d in D if d[2] >= INICIO]
ausente = [d[0] for d in novembro if not dentro(d[8], d[3], d[4])]
ultima = D[-1]
confere("em novembro, só na última descarga o conferente saiu antes do fim",
        ausente == [ultima[0]], f"{len(ausente)} em {len(novembro)}")
do_nivaldo = [d for d in novembro if d[8] == "Nivaldo Brum"]
ritmo = [d[6] / ((d[4] - d[3]) / MIN - 10) for d in D]
confere("a descarga demora conforme o peso", 145 <= min(ritmo) and max(ritmo) <= 265,
        f"{min(ritmo):.0f} a {max(ritmo):.0f} kg por minuto")
confere("o Nivaldo tem outras noites de comparação", len(do_nivaldo) >= 8, len(do_nivaldo) - 1)
sobre = [(a[0], b[0]) for a, b in zip(D, D[1:]) if b[2] < a[4]]
confere("o berço nunca recebe dois barcos juntos", not sobre, len(sobre))
turno = {"Rubens Scheidt": range(7, 15), "Clóvis Mafra": range(15, 23)}
confere("o conferente é sempre o do turno",
        all((d[3].hour in turno[d[8]]) if d[8] in turno else (d[3].hour >= 23 or d[3].hour < 7)
            for d in D))
confere("nenhuma sardinha desembarca declarada no defeso",
        not [d for d in D if d[5] == "sardinha-verdadeira" and d[2] >= dt("2025-10-01 00:00")])
pct = [(d[2], 100 * d[7] / d[6]) for d in D]
VIRADA = dt("2025-09-15 00:00")
confere("o desconto de gelo vira num degrau, sem exceção",
        max(p for t, p in pct if t < VIRADA) < 11 and min(p for t, p in pct if t >= VIRADA) > 16)
esquema = {"Novo Horizonte", "Mar Aberto", "Boa Esperança"}
pesada = [d for d in D if d[5] == "mistura" and d[6] > 5000]
confere("mistura pesada só existe nos três barcos e só depois de 1º/10",
        {d[1] for d in pesada} == esquema and min(d[2] for d in pesada) >= dt("2025-10-01 00:00"),
        len(pesada))
confere("nenhuma carga escondida chega no prazo em que a lei ainda tolera desembarque",
        min(d[2] for d in pesada) >= dt("2025-10-04 00:00"), min(d[2] for d in pesada))
fabrica = {n.split()[-1] for (n,) in sql("SELECT nome FROM pessoas")}
mestres = {n.split()[-1] for (n,) in sql("SELECT mestre FROM embarcacoes")}
confere("ninguém da fábrica tem o sobrenome de um mestre", not fabrica & mestres)

# ------------------------------------------------------------- rastreador ----
print("\n== Rastreador")
BERCO = (-26.9062, -48.6531)


def km(a, b=BERCO):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111
                      * math.cos(math.radians((a[0] + b[0]) / 2)))


pos = {(r, dt(t)): (la, lo) for r, t, la, lo in sql("SELECT * FROM posicoes")}
cadastro = {b: r for b, r in sql("SELECT embarcacao, rastreador FROM embarcacoes") if r}
trocado = {**cadastro, "Novo Horizonte": "7781", "Guarapari": "4412"}
confere("uma posição por hora para cada aparelho", len(pos) == 12 * 24 * len(cadastro), len(pos))


def longe(mapa):
    erros = []
    for d in novembro:
        if d[1] in mapa:
            t = d[2].replace(minute=0) + (H if d[2].minute else 0 * H)
            while t <= d[4]:
                if km(pos[mapa[d[1]], t]) > 0.2:
                    erros.append(d[1])
                    break
                t += H
    return erros


visitas = sum(d[1] in cadastro for d in novembro)
confere("com a troca, todo barco está no berço quando descarrega", not longe(trocado),
        f"{visitas} descargas")
confere("sem a troca, só os dois barcos trocados não batem",
        set(longe(cadastro)) == {"Novo Horizonte", "Guarapari"}, len(longe(cadastro)))
noite = [dt("2025-11-11 20:00") + k * H for k in range(10)]
milhas = [km(pos["4412", t]) / 1.852 for t in noite]
confere("o 4412 passou a noite perto das 38 milhas", 34 <= min(milhas) and max(milhas) <= 43,
        f"{min(milhas):.1f} a {max(milhas):.1f}")
parado = [t for t in noite if km(pos["7781", t]) < 0.1]
confere("o 7781 ficou no berço às 23h, 0h e 1h", [t.hour for t in parado] == [23, 0, 1])
passo = max(km(pos[r, t], pos[r, t + H]) / 1.852 for r, t in pos if (r, t + H) in pos)
confere("nenhum barco dá salto", passo < 9.5, f"{passo:.1f} nós no máximo")
for t, barco, *_ in sql("SELECT * FROM combustivel"):
    if not any(d[1] == barco and d[2] <= dt(t) <= d[4] for d in D):
        confere(f"abastecimento de {barco} com o barco no berço", False, t)
oficina = defaultdict(set)
for dia, barco, _serv in sql("SELECT * FROM manutencao_rastreador"):
    oficina[dia].add(barco)
    alvo = datetime.strptime(dia, "%Y-%m-%d")
    if not any(d[1] == barco and timedelta(0) <= alvo - d[2].replace(hour=0, minute=0) <= 24 * H
               for d in D):
        confere(f"manutenção de {barco} com o barco no cais", False, dia)

confere("a troca só aparece como dois barcos na revisão no mesmo dia",
        [b for b in oficina.values() if len(b) > 1] == [{"Novo Horizonte", "Guarapari"}])

# ---------------------------------------------------------------- fábrica ----
print("\n== Fábrica")
bruto = Counter()
for d in D:
    bruto["esquema" if d in pesada else d[5]] += d[6]
criado = dict(sql("SELECT lote, data_producao FROM lotes"))
entrou, saldo, tarde = Counter(), Counter(), Counter()
negativo = []
for dia, _cam, lote, esp, cx, kg, _op, _doc in sql("SELECT * FROM estoque ORDER BY data, caixas DESC"):
    saldo[lote] += cx
    if saldo[lote] < 0:
        negativo.append((dia, lote))
    if cx > 0:
        atrasada = dia > criado[lote]
        entrou["esquema" if atrasada else esp] += kg
        tarde[lote] += cx if atrasada else 0
razao = {e: 100 * entrou[e] / bruto[e] for e in bruto}
confere("o balanço fecha igual para todas as espécies e para a carga escondida",
        all(88.5 <= r <= 92.5 for r in razao.values()),
        ", ".join(f"{e} {r:.1f}%" for e, r in sorted(razao.items())))
confere("nenhum lote vende o que não tem", not negativo, len(negativo))
vendeu = -sql("SELECT sum(caixas) FROM estoque WHERE especie LIKE 'sardinha%' AND caixas < 0 "
              "AND data >= '2025-10-01'")[0][0]
em_30_09 = sql("SELECT sum(caixas) FROM estoque WHERE especie LIKE 'sardinha%' "
               "AND data < '2025-10-01'")[0][0]
no_fim = sql("SELECT sum(caixas) FROM estoque WHERE especie LIKE 'sardinha%'")[0][0]
confere("o estoque de sardinha vende o defeso inteiro e não baixa",
        abs(no_fim - em_30_09) < 200 and vendeu > 10000, f"{em_30_09} -> {no_fim}, vendeu {vendeu}")
quatro = {l for l, n in tarde.items() if n}
confere("só quatro lotes recebem caixa depois de prontos, todos SV de setembro",
        len(quatro) == 4 and all(l.startswith("SV-09") for l in quatro), sorted(quatro))
pico = sql("SELECT max(h) FROM (SELECT sum(horas) h FROM producao GROUP BY dia, linha)")[0][0]
confere("nenhuma linha passa das 16 horas por dia", pico <= 16, f"{pico:.1f}")
confere("nenhuma linha produziu sardinha no defeso",
        not sql("SELECT 1 FROM producao WHERE especie LIKE 'sardinha%' AND dia >= '2025-10-01'"))
confere("ninguém produz nem estoca no domingo",
        not [1 for (x,) in sql("SELECT dia FROM producao UNION SELECT data FROM estoque")
             if datetime.strptime(x, "%Y-%m-%d").weekday() == 6])


def produzido_por_pago(a, b):
    """Peixe congelado dividido por peixe pago, sem as espécies do esquema."""
    fora_ = "('mistura', 'sardinha-verdadeira')"
    p = sql(f"SELECT sum(toneladas) FROM producao WHERE especie NOT IN {fora_} "
            "AND dia > ? AND dia <= ?", a, b)[0][0]
    g = sql(f"SELECT sum(peso_pago_kg) / 1000.0 FROM pagamentos JOIN descargas USING (descarga) "
            f"WHERE especie_declarada NOT IN {fora_} AND chegada_local >= ? AND chegada_local < ?",
            a, b)[0][0]
    return p / g


antes, apos = produzido_por_pago("2025-08-01", "2025-09-15"), produzido_por_pago("2025-09-15", "2025-11-12")
confere("a produção confirma a virada: antes congela o que paga, depois congela mais",
        0.96 <= antes <= 1.03 and apos >= 1.10, f"{antes:.3f} -> {apos:.3f}")

# -------------------------------------------------------------- etiquetas ----
print("\n== Etiquetas")
E = [(dt(t), l, n, u) for t, l, n, u in sql("SELECT * FROM etiquetas ORDER BY data_hora_local")]
por_lote = Counter()
for t, l, n, u in E:
    por_lote[l] += n
caixas = dict(sql("SELECT lote, sum(caixas) FROM estoque WHERE caixas > 0 GROUP BY lote"))
confere("uma etiqueta por caixa, lote por lote", dict(por_lote) == caixas)
no_dia = {(d_, l): n for d_, l, n in sql("SELECT substr(data_hora_local, 1, 10), lote, "
                                         "sum(caixas) FROM etiquetas GROUP BY 1, 2")}
entrada_no_dia = {(d_, l): n for d_, l, n in sql("SELECT data, lote, sum(caixas) FROM estoque "
                                                 "WHERE caixas > 0 GROUP BY 1, 2")}
confere("a caixa entra no estoque no dia da etiqueta", no_dia == entrada_no_dia)
nov = [e for e in E if e[0] >= INICIO]
sem = [e for e in nov if not dentro(e[3], e[0])]
confere("em novembro, só as duas tiragens do Ivo saem com o dono do login fora",
        [(e[3], e[2]) for e in sem] == [("Ivo Haas", 240), ("Ivo Haas", 180)],
        f"{len(sem)} em {len(nov)}")
atrasadas_ = [e for e in E if e[0].strftime("%Y-%m-%d") > criado[e[1]]]
resto = [e for e in E if e[1] == "SV-0930" and e[0] >= dt("2025-11-11 00:00")]
manha = next(d for d in pesada if d[1] == "Mar Aberto" and d[2] >= dt("2025-11-11 00:00"))
confere("as 420 caixas da noite são da carga do Mar Aberto, pesada de manhã",
        88.5 <= 2000 * sum(e[2] for e in resto) / manha[6] <= 92.5
        and manha[4] < resto[0][0] < ultima[4], f"{sum(e[2] for e in resto)} caixas")
dela = [e for e in atrasadas_ if e[3] == "Marlene Cardoso" and e[0].date() == dt("2025-10-24 00:00").date()]
confere("a folha da Marlene bate: 24 de outubro, quase mil, uma de manhã e outra depois do almoço",
        900 <= sum(e[2] for e in dela) < 1000 and [e[0].hour < 12 for e in dela] == [True, False]
        and dela[0][0].weekday() == 4, sum(e[2] for e in dela))
confere("o Ivo nunca imprimiu em outra data", sum(e[3] == "Ivo Haas" for e in E) == 2)
confere("fora aquela noite, ninguém imprime entre 22h e 7h",
        all(7 <= e[0].hour < 22 for e in E if e[3] != "Ivo Haas"))
confere("o Ivo não estava na câmara na hora em que imprimiu",
        not any(a <= e[0] <= b for e in sem for a, b, _ in movimentos["Ivo Haas"]))
atrasadas = [e for e in E if (e[0].date() - datetime.strptime(criado[e[1]], "%Y-%m-%d").date()).days > 2]
confere("etiqueta atrasada só nos quatro lotes, e no mesmo número das caixas",
        {e[1] for e in atrasadas} == quatro and sum(e[2] for e in atrasadas) == sum(tarde.values()),
        sum(e[2] for e in atrasadas))

# ------------------------------------------------------------------- maré ----
print("\n== Maré")
mare = [(dt(t), tipo) for t, _h, tipo in sql("SELECT * FROM mare ORDER BY data_hora_local")]
confere("a maré vaza sem parar das 23h30 às 5h40",
        any(a[1] == "preamar" and a[0] <= NOITE and b[0] >= dt("2025-11-12 05:40")
            for a, b in zip(mare, mare[1:])))
metros = dict(sql("SELECT ponto, metros_da_barra FROM pontos"))
confere("berço 2 < rampa 3 < trapiche velho, na ordem do rio",
        metros["berço 2"] < metros["rampa 3"] < metros["trapiche velho"])
visao = metros["porta das câmaras"] - metros["berço 2"]
confere("do berço se vê a porta das câmaras", visao <= 120, f"{visao} m")
volta = (metros["portaria"] - metros["berço 2"]) + visao
confere("dá para ir a pé da portaria à câmara 2 pelo cais, da 0h14 à 0h19",
        volta / 300 < 1.4, f"{volta} m, {volta / 300:.1f} m/s")
cruzam = [t for t in porta["Ivo Haas"] if t[1] == "saída" and t[0].hour == 23
          and dentro("Nivaldo Brum", t[0])]
confere("o Ivo e o Nivaldo se cruzavam na troca de turno", len(cruzam) >= 5, len(cruzam))
confere("o Ivo não tem hora extra para compensar",
        all(t.hour < 23 or t.minute <= 35 for t, x in porta["Ivo Haas"] if x == "saída"))

# ----------------------------------------------------------------- textos ----
print("\n== Textos")


def texto(nome):
    return (AQUI / nome).read_text(encoding="utf-8")


def br(x, casas=0):
    return f"{x:,.{casas}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


gab, guia = texto("gabarito.md"), texto("README.md")
antes_ = [d for d in D if d[2] < VIRADA]
base = sum(d[7] for d in antes_) / sum(d[6] for d in antes_)     # uma referência para a frota
preco = dict(sql("SELECT descarga, preco_kg FROM pagamentos"))
perda = Counter()
for d in D:
    if d[2] >= VIRADA:
        perda[d[1]] += (d[7] - d[6] * base) * preco[d[0]]
ilegal = sum((d[7] - d[6] * base) * preco[d[0]] for d in pesada)
colonia = sum(perda.values()) - ilegal
em_03_10 = sql("SELECT sum(caixas) FROM estoque WHERE especie LIKE 'sardinha%' "
               "AND data <= '2025-10-03'")[0][0]
pago = sum(d[6] - d[7] for d in pesada)
nasce = 20 * (sum(tarde.values()) * 20 - pago) / sum(d[6] for d in pesada)
confere("o enigma da Marlene fecha: de 20 t nascem 3", 2.7 <= nasce <= 3.3, f"{nasce:.2f} t")
madrugada = [t for l in porta.values() for t, _ in l
             if dt("2025-11-11 23:30") <= t <= dt("2025-11-12 05:40")]
confere("a portaria só se mexe na ronda do vigia, da meia-noite à 0h40",
        len(madrugada) == 2 and dt("2025-11-12 00:00") <= min(madrugada)
        and max(madrugada) <= dt("2025-11-12 00:40"), len(madrugada))
vendeu_depois = -sql("SELECT sum(caixas) FROM estoque WHERE especie LIKE 'sardinha%' "
                     "AND caixas < 0 AND data > '2025-10-03'")[0][0]
dono = dict(sql("SELECT embarcacao, dono FROM embarcacoes"))
clique = {"zenaide": 0, "dorival": 0, "dorival tudo": 0}
por_dono, por_especie = Counter(), Counter()
for d in D:
    if d[2] < VIRADA:
        continue
    valor = (d[7] - d[6] * base) * preco[d[0]]
    por_dono[dono[d[1]]] += valor
    por_especie[d[5]] += valor
    clique["zenaide"] += valor * (d[1] == "Flor de Maio" and d[2].month == 10)
    clique["dorival"] += valor * (dono[d[1]] == "Dorival Küster" and d not in pesada)
    clique["dorival tudo"] += valor * (dono[d[1]] == "Dorival Küster")
confere("a prova do clique tem um dono e uma espécie na frente, com folga",
        por_dono.most_common()[0][1] > 1.2 * por_dono.most_common()[1][1]
        and por_especie.most_common()[0][1] > 1.02 * por_especie.most_common()[1][1],
        f"{por_dono.most_common(1)[0][0]}, {por_especie.most_common(1)[0][0]}")
simples = sum(d[7] / d[6] for d in antes_) / len(antes_)        # a média das porcentagens
comuns = [d for d in D if d[2] >= VIRADA and d not in pesada]
pela_media = sum((d[7] - d[6] * simples) * preco[d[0]] for d in comuns)
confere("a média simples das porcentagens muda a cobrança em menos de 1%",
        0 < pela_media / colonia - 1 < 0.01, f"{100 * (pela_media / colonia - 1):.2f}%")
leves = [d[6] for d in D if d[5] == "mistura" and d not in pesada]
confere("qualquer corte entre 5 e 16 toneladas separa as mesmas 15 cargas",
        max(leves) < 5000 and min(d[6] for d in pesada) > 16000,
        f"{max(leves)} e {min(d[6] for d in pesada)} kg")
numeros = {
    "cobrança pela média simples": br(pela_media, 2),
    "média simples": f"{br(100 * simples, 2)}%",
    **{f"clique: {n}": br(v, 2) for n, v in clique.items()},
    "clique: dono": br(por_dono.most_common(1)[0][1], 2),
    "clique: espécie": br(por_especie.most_common(1)[0][1], 2),
    "sardinha em 03/10": br(em_03_10),
    "sardinha vendida depois de 03/10": br(vendeu_depois),
    "total do gelo": br(sum(perda.values()), 2),
    "parte da colônia": br(colonia, 2),
    "gelo da carga de defeso": br(ilegal, 2),
    "caixas atrasadas": br(sum(tarde.values())),
    "toneladas escondidas": br(sum(tarde.values()) * 20 / 1000, 1),
    "mistura pesada (t)": br(sum(d[6] for d in pesada) / 1000, 1),
    "viagens do esquema": str(len(pesada)),
    "sardinha vendida no defeso": br(vendeu),
    "sardinha em 30/09": br(em_30_09),
    "sardinha no fim": br(no_fim),
    **{f"perda de {b}": br(v, 2) for b, v in perda.items()},
    **{f"caixas atrasadas em {l}": br(tarde[l]) for l in quatro},
}
frases = {
    "outras descargas de novembro": f"nas outras {len(novembro) - 1} descargas",
    "outras tiragens de novembro": f"nas outras {len(nov) - 2} tiragens",
    "outras tiragens": f"nas outras {len(E) - 2} |",
    "lotes": f"Em {len(criado)} lotes",
}
numeros.update(frases)
errados = [f"{n} = {v}" for n, v in numeros.items() if v not in gab]
confere("os números do gabarito são os do banco", not errados, "; ".join(errados))
lotes_citados = set(re.findall(r"\b(?:SV|MX|CV|PO|AN|CA)-\d{4}\b", gab))
confere("todo lote citado no gabarito existe", lotes_citados <= set(criado), sorted(lotes_citados - set(criado)))
descargas_citadas = set(re.findall(r"\bD\d{4}\b", gab))
confere("toda descarga citada no gabarito existe", descargas_citadas <= {d[0] for d in D})
for (tabela,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'"):
    n = sql(f"SELECT count(*) FROM {tabela}")[0][0]
    m = re.search(rf"^\| `{tabela}` \| ([\d.]+) linhas", guia, re.M)
    if not m or m.group(1) != br(n):
        confere(f"o guia conta as linhas de {tabela}", False, br(n))
segredos = r"4412|7781|7 de outubro|SV-\d|22h40|2\.400|23h36|23h58|0h06|0h14|0h31|\b420\b|troca de rastreador"
vazam = {f: re.findall(segredos, texto(f), re.I) for f in
         ["README.md", "aula.ipynb", "defeso-reserva.md"]
         + [f"entrevistas/{n}.md" for n in ("como-usar", "dorival", "ivo", "marlene", "silvia")]}
vazam = {f: v for f, v in vazam.items() if v}
confere("nenhum arquivo do aluno entrega um registro da solução", not vazam, vazam or "")

senhor = {n: texto(f"entrevistas/{n}.md").count("ao senhor") for n in
          ("dorival", "ivo", "marlene", "silvia")}
confere("nenhuma folha supõe o gênero do detetive", not any(senhor.values()), senhor)

print(f"\n{'TUDO CERTO' if not falhas else str(falhas) + ' FALHA(S)'}")
sys.exit(bool(falhas))
