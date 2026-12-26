"""Gera o banco do Caso 22. Conta o final: não abra antes de terminar.

Tudo aqui é ficção: pessoas, empresas, linhas de ônibus e mortes foram inventadas.
A cidade, as ruas, o calendário e o pôr do sol são de verdade. As ruas e trilhas vêm
do base_mapa.json, © OpenStreetMap contributors, licença ODbL 1.0.

Todos os registros nascem da mesma linha do tempo. A ordem é sempre esta:

    noite -> última viagem de cada linha -> quem embarcou -> quem ficou a pé
          -> saídas do caminhão -> hodômetro -> recibos

Assim um registro nunca desmente o outro por acidente: o que não bate é o que o
caso esconde. Depois de gerar, rode o verificar.py, que tenta derrubar o gabarito.
"""

import bisect
import json
import math
import os
import random
import sqlite3
from datetime import date, datetime, timedelta

import textos

AQUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(AQUI, "caso22.db")
R = random.Random(22112025)      # noites, ônibus e cartões
S = random.Random(17112025)      # chamados, trilhas, desaparecidos
T = random.Random(27092025)      # veículos e recibos

INICIO, FIM = date(2024, 5, 1), date(2025, 10, 31)
NOITES = [INICIO + timedelta(days=n) for n in range((FIM - INICIO).days + 1)]
MIN = timedelta(minutes=1)
MILHA = 1.609344

with open(os.path.join(AQUI, "base_mapa.json"), encoding="utf-8") as arquivo:
    MAPA = json.load(arquivo)


def km(a, b):
    """Distância aproximada em quilômetros entre dois pontos (latitude, longitude)."""
    dy = (b[0] - a[0]) * 110.95
    dx = (b[1] - a[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def hora(dia, h, m=0):
    """Hora de uma noite: 25h30 quer dizer 1h30 da manhã seguinte."""
    return datetime(dia.year, dia.month, dia.day) + timedelta(hours=h, minutes=m)


def txt(t):
    return t.strftime("%Y-%m-%d %H:%M")


# --------------------------------------------------------------- as linhas ---
# (nome da parada, latitude, longitude, km desde o começo da linha)
LINHAS = {
    "2": [("Hamilton Ave / Wert St", 35.07707, -85.30751, 0.0),
          ("Hamilton Ave / Dallas Rd", 35.07187, -85.30793, 0.6),
          ("N Market St / E Bell Ave", 35.06830, -85.30896, 1.0),
          ("Market St / Frazier Ave", 35.06266, -85.30853, 1.6),
          ("Market St / E 1st St", 35.05570, -85.30973, 2.5),
          ("Market St / E 5th St", 35.05094, -85.30957, 3.2),
          ("Market St / E Martin Luther King Blvd", 35.04576, -85.30941, 3.8),
          ("Market St / Cowart St", 35.04073, -85.30817, 4.4)],
    "4": [("E 4th St / Cherry St", 35.05242, -85.30860, 0.0),
          ("Market St / E 7th St", 35.04838, -85.30949, 0.6),
          ("Market St / E 11th St", 35.04395, -85.30935, 1.1),
          ("Market St / King St", 35.03954, -85.30754, 1.6),
          ("E Main St / Mitchell Ave", 35.03561, -85.30591, 2.2),
          ("E Main St / Adams St", 35.03377, -85.30110, 2.7),
          ("E Main St / Fagan St", 35.03143, -85.29494, 3.3),
          ("E Main St / S Holtzclaw Ave", 35.02897, -85.28816, 4.0),
          ("E Main St / S Hickory St", 35.02706, -85.28284, 4.6),
          ("S Kelley St / E 17th St", 35.02284, -85.27706, 5.4),
          ("4th Ave / S Kelley St", 35.01793, -85.27969, 6.0),
          ("4th Ave / E 26th St", 35.01363, -85.28200, 6.6),
          ("Dodds Ave / E 29th St", 35.00797, -85.27776, 7.6),
          ("Dodds Ave / E 33rd St", 35.00344, -85.28023, 8.2),
          ("Dodds Ave / E 38th St", 34.99819, -85.28278, 8.8),
          ("Dodds Ave / E 42nd St", 34.99413, -85.28498, 9.3),
          ("E 45th St / 12th Ave", 34.99024, -85.28576, 9.8)],
    "6": [("Daisy St / Curtis St", 35.06681, -85.25480, 0.0),
          ("Dodson Ave / Cheek St", 35.06325, -85.25504, 0.51),
          ("Dodson Ave / Sherman St", 35.05848, -85.25763, 1.09),
          ("Ocoee St / Bradt St", 35.05626, -85.26128, 1.65),
          ("Roanoke Ave / Wilson St", 35.05213, -85.26479, 2.30),
          ("N Orchard Knob Ave / Milne St", 35.04842, -85.26800, 2.83),
          ("N Hawthorne St / Citico Ave", 35.04638, -85.27074, 3.27),
          ("N Orchard Knob Ave / Blackford St", 35.04255, -85.27116, 3.81),
          ("E 3rd St / N Holly St", 35.04259, -85.27658, 4.47),
          ("E 3rd St / N Holtzclaw Ave", 35.04381, -85.27991, 4.80),
          ("E 3rd St / Oneal St", 35.04640, -85.28687, 5.50),
          ("E 3rd St / Hampton St", 35.04829, -85.29189, 6.00),
          ("E 3rd St / Siskin Dr", 35.05023, -85.29613, 6.45),
          ("E 4th St / Lindsay St", 35.05192, -85.30311, 7.19),
          ("E 4th St / Cherry St", 35.05242, -85.30860, 7.70),
          ("Market St / E 6th St", 35.04968, -85.30956, 8.31),
          ("Market St / E 10th St", 35.04485, -85.30939, 8.85),
          ("Broad St / W 12th St", 35.04180, -85.30974, 9.27),
          ("Broad St / W Main St", 35.03760, -85.31124, 9.98),
          ("Broad St / W 20th St", 35.03342, -85.31354, 10.49),
          ("Broad St / W 25th St", 35.02850, -85.31625, 11.08),
          ("Broad St / W 27th St", 35.02578, -85.31776, 11.42)],
    "9": [("Broad St / W 27th St", 35.02578, -85.31776, 0.0),
          ("Broad St / W 31st St", 35.02095, -85.32043, 0.59),
          ("Broad St / Glenview Ave", 35.01699, -85.32259, 1.07),
          ("Tennessee Ave / W 37th St", 35.01280, -85.32597, 1.65),
          ("Tennessee Ave / St Elmo Ave", 35.00968, -85.32798, 2.22),
          ("St Elmo Ave / W 42nd St", 35.00478, -85.32885, 2.83),
          ("St Elmo Ave / W 45th St", 35.00031, -85.32931, 3.33),
          ("Old Wauhatchie Pike / Acheson St", 35.01585, -85.33378, 6.26),
          ("Cummings Hwy / S Scenic Hwy", 35.02074, -85.33873, 7.10),
          ("Cummings Hwy / Ani Ln", 35.02342, -85.34547, 7.90),
          ("Cummings Hwy / Old Wauhatchie Pike", 35.02083, -85.35331, 8.80),
          ("Cummings Hwy / Drew St", 35.02067, -85.36373, 9.80),
          ("Cummings Hwy / Moss Ave", 35.01966, -85.36975, 10.35)],
    "11": [("E 4th St / Cherry St", 35.05242, -85.30860, 0.0),
           ("E 4th St / Lindsay St", 35.05192, -85.30311, 0.5),
           ("E 4th St / E 3rd St", 35.05069, -85.29753, 1.0),
           ("E 4th St / Palmetto St", 35.04782, -85.29362, 1.6),
           ("McCallie Ave / Magnolia St", 35.04348, -85.29504, 2.2),
           ("McCallie Ave / Oneal St", 35.04143, -85.28962, 2.7),
           ("McCallie Ave / Spruce St", 35.03943, -85.28419, 3.2),
           ("McCallie Ave / N Holly St", 35.03744, -85.27885, 3.8),
           ("McCallie Ave / N Beech St", 35.03537, -85.27322, 4.4),
           ("McCallie Ave / S Lyerly St", 35.03374, -85.26884, 4.8),
           ("Brainerd Rd / N Seminole Dr", 35.02766, -85.25488, 6.4),
           ("Brainerd Rd / Tunnel Blvd", 35.02572, -85.24881, 7.0),
           ("Brainerd Rd / N Germantown Rd", 35.02416, -85.24647, 7.3),
           ("Brainerd Rd / Talley Rd", 35.02184, -85.24155, 7.8)],
}
# linha -> minutos depois das 22h em que saem as três últimas viagens, e duração em minutos
GRADE = {"2": ((10, 40, 70), 18), "4": ((15, 45, 75), 36), "6": ((-10, 20, 50), 41),
         "9": ((36, 66, 96), 34), "11": ((5, 35, 65), 30)}

PONTO = (35.02578, -85.31776)      # onde a linha 6 acaba e a 9 começa

CODIGO = {}                        # nome da parada -> código, igual para todas as linhas
for lista in LINHAS.values():
    for nome, *_ in lista:
        CODIGO.setdefault(nome, f"P{len(CODIGO) + 1:02d}")

# ------------------------------------------------------ as noites do caso ---
NOITE = {"V1": date(2024, 8, 14), "V3": date(2025, 2, 21), "V4": date(2025, 5, 15), "V5": date(2025, 8, 19)}
ATRASO = {NOITE["V1"]: 9, NOITE["V3"]: 8, NOITE["V4"]: 11, NOITE["V5"]: 7}

# (caso, nome, idade, ocupação, data oficial do sumiço, achado em, latitude, longitude, causa)
VITIMAS = [
    ("V1", "Marcus Tillery", 34, "lavanderia de hospital", "2024-08-14", "2024-08-23", 35.00493, -85.33910, "indeterminada"),
    ("V2", "Carol Ann Whitfield", 58, "professora aposentada", "2024-11-03", "2024-11-05", 35.00610, -85.34900, "traumatismo"),
    ("V3", "Hannah Boyd", 27, "garçonete", "2025-02-21", "2025-03-09", 35.01972, -85.33735, "asfixia"),
    ("V4", "Denise Okafor", 41, "atendente de telefone", "2025-05-15", "2025-05-24", 35.01587, -85.34449, "indeterminada"),
    ("V5", "Peter Lindqvist", 52, "recepcionista de hotel", "2025-08-20", "2025-08-30", 34.99530, -85.33713, "traumatismo"),
    ("V6", "Dennis Rourke", 47, "dono de loja de ferramentas", "2025-09-27", "2025-10-02", 35.00633, -85.33207, "asfixia"),
]
ENDERECO = {"V1": (35.00052, -85.32862), "V2": (35.00735, -85.32655), "V3": (35.00503, -85.32765),
            "V4": (35.02012, -85.36925), "V5": (35.02395, -85.34660), "V6": (35.01910, -85.25610)}

RELATOS = [date(2024, 10, 31), date(2024, 11, 27), date(2025, 3, 9), date(2025, 4, 20), date(2025, 7, 3)]
CARONA_BOA = date(2025, 6, 12)
SEM_FALHA = {date(2024, 11, 3), date(2025, 8, 20), date(2025, 9, 27), date(2025, 8, 5), date(2025, 8, 12)}
FERIAS = (date(2025, 7, 14), date(2025, 7, 27))
TROCAS = {date(2025, 8, 5), date(2025, 8, 12), date(2025, 8, 19)}


def noites_de_falha():
    """43 noites em que o último 6 chega depois que o último 9 já saiu."""
    fixas = set(NOITE.values()) | set(RELATOS) | {CARONA_BOA}
    livres = [n for n in NOITES if n not in fixas and n not in SEM_FALHA]
    while True:
        falhas = fixas | set(R.sample(livres, 43 - len(fixas)))
        por_mes = {}
        for n in falhas:
            por_mes[n.year, n.month] = por_mes.get((n.year, n.month), 0) + 1
        if len(por_mes) == 18 and max(por_mes.values()) <= 4:
            return falhas


FALHA = noites_de_falha()


def monta_viagens():
    """Atraso de cada viagem (linha, noite, número da viagem) e a tabela das últimas."""
    atraso, ultimas = {}, []
    for n in NOITES:
        for linha, (saidas, dura) in GRADE.items():
            for v, s in enumerate(saidas):
                sai = 0 if R.random() < 0.7 else 1
                chega = min(4, max(-1, round(R.gauss(1.2, 1.3))))
                if v == 2 and linha == "6" and n in FALHA:
                    chega = ATRASO.get(n) or R.choice([7, 7, 8, 8, 9, 9, 10, 11, 12, 13, 15, 18])
                elif v == 2 and linha != "6" and R.random() < 0.06:
                    chega = R.randint(5, 14)
                atraso[linha, n, v] = (sai, max(chega, sai - 1))
            sai, chega = atraso[linha, n, 2]
            previsto = hora(n, 22, saidas[2])
            ultimas.append((n.isoformat(), linha,
                            previsto.strftime("%H:%M"), (previsto + sai * MIN).strftime("%H:%M"),
                            (previsto + dura * MIN).strftime("%H:%M"),
                            (previsto + (dura + chega) * MIN).strftime("%H:%M")))
    return atraso, ultimas


def passa(atraso, linha, n, v, parada):
    """Hora em que a viagem v da linha passa por uma parada."""
    saidas, dura = GRADE[linha]
    sai, chega = atraso[linha, n, v]
    fracao = LINHAS[linha][parada][3] / LINHAS[linha][-1][3]
    return hora(n, 22, saidas[v]) + round(sai * (1 - fracao) + (dura + chega) * fracao) * MIN


# ----------------------------------------------------------------- cartões ---
def monta_cartoes(atraso):
    usados, cartoes, valid = set(), [], []

    def numero(final=None):
        while True:
            c = f"{R.randint(1000, 9899)}-{final or f'{R.randint(0, 9999):04d}'}"
            if c not in usados and (final or c[5:] not in ("0619", "0707")):
                usados.add(c)
                return c

    def cria(tipo="comum", emissor="máquina", dia=None, final=None):
        c = numero(final)
        while dia is None or (dia == date(2024, 10, 1) and final is None and tipo == "comum" and c not in tres):
            dia = date(2022, 1, 1) + timedelta(days=R.randint(0, 1250))
        cartoes.append((c, tipo, emissor, dia.isoformat()))
        return c

    tres = set()

    def valida(c, linha, n, v, parada):
        t = passa(atraso, linha, n, v, parada)
        if parada == 0:
            t -= R.choice([0, 0, 1, 1, 2, 3]) * MIN
        valid.append((c, t, linha, CODIGO[LINHAS[linha][parada][0]]))

    def transfere(c, parada, dias, chance, inicio=INICIO, fim=FIM, v=2, fura=0.03):
        """Pega o 6, e no fim da linha pega o 9, se ele ainda estiver lá."""
        for n in NOITES:
            if not inicio <= n <= fim or n.weekday() not in dias or R.random() > chance:
                if n not in (NOITE.get(dono.get(c)), extra.get(c)):
                    continue
            if v == 2 and n in NOITE.values() and n != NOITE.get(dono.get(c)):
                if c in dono or companhia.get(n, 0) == 2:     # nessas noites, pouca gente ficou a pé
                    continue
                companhia[n] = companhia.get(n, 0) + 1
            valida(c, "6", n, v, parada)
            if v == 2 and n in FALHA:
                continue
            if n in (NOITE.get(dono.get(c)), extra.get(c)) or R.random() > fura:
                valida(c, "9", n, v, 0)

    dono, extra, companhia = {}, {}, {}
    uteis, todos = {0, 1, 2, 3, 4}, set(range(7))

    # as quatro pessoas, com a rotina de cada uma
    marcus = cria(final="0619", dia=date(2023, 6, 27))
    dono[marcus] = "V1"
    transfere(marcus, 11, {6, 0, 1, 2, 3}, 0.93, fim=NOITE["V1"], fura=0.0)
    hannah = numero()
    cartoes.append((hannah, "comum", "máquina", "2024-10-01"))
    dono[hannah] = "V3"
    transfere(hannah, 8, {2, 3, 4, 5, 6}, 0.93, inicio=date(2024, 10, 2), fim=NOITE["V3"], fura=0.0)
    denise = cria(final="0707", dia=date(2022, 7, 7))
    dono[denise] = "V4"
    transfere(denise, 2, uteis, 0.93, fim=NOITE["V4"], fura=0.0)
    peter = cria(tipo="empresa", emissor="Hotel Marlow", dia=date(2024, 1, 8))
    dono[peter] = "V5"
    transfere(peter, 14, uteis, 0.93, fim=NOITE["V5"], fura=0.0)

    # quem não tem nada com isso: mesmos finais, mesmo dia de compra, mesmo hotel
    fora = []
    fora.append((cria(final="0619", dia=date(2024, 2, 3)), "4", 7, 1, {1, 3, 5}, 0.6))
    fora.append((cria(final="0707", dia=date(2023, 11, 20)), "11", 4, 0, uteis, 0.5))
    for linha, parada in (("11", 0), ("2", 3)):
        c = numero()
        cartoes.append((c, "comum", "máquina", "2024-10-01"))
        fora.append((c, linha, parada, 1, uteis, 0.45))
    for linha, parada, v in (("4", 0, 2), ("4", 0, 1), ("11", 0, 2), ("2", 5, 2), ("6", 14, 1)):
        fora.append((cria(tipo="empresa", emissor="Hotel Marlow", dia=date(2024, 1, 8)), linha, parada, v, uteis, 0.55))
    for c, linha, parada, v, dias, chance in fora:
        for n in NOITES:
            emitido = next(x[3] for x in cartoes if x[0] == c)
            if n.isoformat() >= emitido and n.weekday() in dias and R.random() < chance:
                valida(c, linha, n, v, parada)

    # passageiros que também trocam do 6 para o 9
    jerome = cria()
    extra[jerome] = date(2025, 4, 20)
    transfere(jerome, 6, {5, 6}, 0.5, fim=date(2025, 4, 26))
    for parada, dias, chance in ((3, uteis, 0.4), (9, todos, 0.35), (11, uteis, 0.45), (15, {3, 4, 5, 6}, 0.5),
                                 (16, uteis, 0.4), (18, todos, 0.3), (5, uteis, 0.3)):
        transfere(cria(), parada, dias, chance)
    for parada, v in ((1, 1), (4, 1), (7, 0), (10, 1), (12, 0), (14, 1), (16, 0), (17, 1), (13, 1)):
        transfere(cria(), parada, uteis, 0.35, v=v)
    for dia, parada in ((date(2024, 10, 31), 13), (date(2024, 11, 27), 9), (date(2025, 3, 9), 6),
                        (date(2025, 6, 12), 16), (date(2025, 7, 3), 10), (date(2025, 5, 15), 7)):       # os relatos
        c = cria()
        extra[c] = dia
        transfere(c, parada, todos, 0.07)

    # quem começa a viagem no ponto da Broad com a 27th
    june = cria(tipo="sênior", dia=date(2022, 3, 14))
    for n in NOITES:
        if n.weekday() == 6 or R.random() > 0.88:
            continue
        emprestado = date(2025, 3, 1) <= n <= date(2025, 3, 28)
        valida(hannah if emprestado else june, "9", n, 2, 0)
    for v, chance in ((0, 0.45), (0, 0.4), (1, 0.45), (1, 0.4), (1, 0.35), (2, 0.35), (2, 0.3)):
        c = cria()
        for n in NOITES:
            if n.weekday() < 5 and R.random() < chance:
                valida(c, "9", n, v, 0)

    # quem sai tarde do centro
    for linha, v, chance in (("4", 0, 0.5), ("4", 1, 0.55), ("4", 2, 0.45), ("11", 0, 0.5), ("11", 1, 0.55),
                             ("11", 2, 0.5), ("4", 2, 0.35), ("11", 2, 0.35)):
        c = cria()
        for n in NOITES:
            if n.weekday() < 6 and R.random() < chance:
                valida(c, linha, n, v, 0)

    # o resto da cidade
    pesos = {"2": 5, "4": 7, "6": 6, "9": 2, "11": 7}
    for _ in range(46):
        linha = R.choices(list(pesos), list(pesos.values()))[0]
        parada = 0 if R.random() < 0.35 else R.randrange(0, len(LINHAS[linha]) - 2)
        if linha in ("6", "9"):
            parada = R.randrange(1, len(LINHAS[linha]) - 3)
        dias = R.choice([uteis, uteis, {3, 4, 5, 6}, todos])
        c, v, chance = cria(R.choice(["comum"] * 6 + ["estudante", "sênior"])), R.randrange(3), R.uniform(0.25, 0.6)
        de = INICIO if R.random() < 0.7 else INICIO + timedelta(days=R.randint(30, 400))
        ate = FIM if R.random() < 0.7 else de + timedelta(days=R.randint(60, 400))
        for n in NOITES:
            if de <= n <= ate and n.weekday() in dias and R.random() < chance:
                valida(c, linha, n, v, parada)
    for _ in range(620):
        c = cria(R.choice(["comum"] * 5 + ["estudante"]))
        for n in R.sample(NOITES, R.choice([1, 1, 2, 2, 3, 4, 6])):
            linha = R.choices(list(pesos), list(pesos.values()))[0]
            valida(c, linha, n, R.randrange(3), R.randrange(0, len(LINHAS[linha]) - 2))

    # ninguém valida um cartão antes de ele existir
    primeiro = {}
    for c, t, *_ in valid:
        primeiro[c] = min(primeiro.get(c, t), t)
    for i, (c, tipo, emissor, dia) in enumerate(cartoes):
        if c in primeiro and dia > primeiro[c].date().isoformat():
            antes = primeiro[c].date() - timedelta(days=R.randint(5, 700))
            if antes == date(2024, 10, 1):
                antes -= timedelta(days=1)
            cartoes[i] = (c, tipo, emissor, antes.isoformat())
    donos = {"V1": marcus, "V3": hannah, "V4": denise, "V5": peter, "june": june, "jerome": jerome}
    return sorted(cartoes), sorted(valid, key=lambda x: (x[1], x[0])), donos


# ------------------------------------------------------------- no mapa -------
def pedacos(classes):
    """Trechos de rua com o comprimento acumulado, para sortear pontos neles."""
    trechos, soma, acum = [], 0.0, []
    for classe, linha in MAPA["vias"]:
        peso = classes.get(classe, 0)
        for a, b in zip(linha, linha[1:]):
            meio = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            p = peso * km(a, b) * movimento(meio)
            if p > 0:
                soma += p
                trechos.append((a, b))
                acum.append(soma)
    return trechos, acum


BAIRROS = [(35.0480, -85.3085, 1.0, 5.0), (35.0360, -85.3060, 0.9, 3.0), (35.0650, -85.3060, 1.1, 1.6),
           (35.0360, -85.2800, 1.5, 2.2), (35.0050, -85.3270, 1.0, 2.4), (35.0060, -85.3110, 1.0, 2.6),
           (35.0260, -85.3160, 0.6, 3.0), (35.0100, -85.2800, 1.6, 1.8), (35.0240, -85.2480, 1.2, 1.7),
           (35.0600, -85.2580, 1.4, 1.8), (35.0190, -85.3660, 1.1, 2.0), (35.0230, -85.3450, 0.7, 1.6)]


def movimento(p):
    """Quanto se liga para a polícia em cada canto. Na serra e fora da cidade, quase nada."""
    if not (34.9860 < p[0] < 35.0790 and -85.3840 < p[1] < -85.2360):
        return 0.0
    serra = p[1] < -85.3325 and p[0] < 35.0185
    total = 0.25 + sum(f * math.exp(-(km(p, (la, lo)) / raio) ** 2) for la, lo, raio, f in BAIRROS)
    return total * (0.08 if serra else 1.0)


def no_vazio(p):
    """A área da segurança particular: o pátio e os dois lados da Broad."""
    patio = 35.0222 <= p[0] <= 35.0291 and -85.3200 <= p[1] <= -85.3112
    return patio or km(p, PONTO) < 0.42


def sorteia_ponto(trechos, acum, desvio):
    while True:
        a, b = trechos[bisect.bisect(acum, S.random() * acum[-1])]
        f = S.random()
        lat, lon = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        p = (round(lat + S.gauss(0, desvio) / 110950, 5), round(lon + S.gauss(0, desvio) / 91150, 5))
        if 34.9860 < p[0] < 35.0790 and -85.3840 < p[1] < -85.2360:
            return p


TIPOS = {"barulho": 20, "acidente de trânsito": 14, "furto": 15, "pessoa suspeita": 12, "alarme disparado": 11,
         "briga": 7, "veículo abandonado": 6, "animal solto": 5, "queda de energia": 4, "vandalismo": 6}


def monta_chamados():
    trechos, acum = pedacos({"rua": 1.0, "rua larga": 1.6, "avenida": 2.3})
    linhas, evitados = [], 0
    while len(linhas) < 1400:
        p = sorteia_ponto(trechos, acum, 12)
        if no_vazio(p):
            evitados += 1
            continue
        t = hora(S.choice(NOITES), S.choices(range(24), [5, 4, 3, 2, 1, 1, 2, 3, 4, 4, 4, 5, 5, 5, 5, 6, 7, 7, 7, 7, 8, 9, 9, 8])[0],
                 S.randrange(60))
        linhas.append((t, S.choices(list(TIPOS), list(TIPOS.values()))[0], *p))
    # em volta da área, os chamados rareiam aos poucos: ninguém patrulha com compasso
    estado = S.getstate()
    for i, (t, tipo, *p) in enumerate(linhas):
        while no_vazio(p) or S.random() > (km(p, PONTO) - 0.42) / 0.38:
            p = sorteia_ponto(trechos, acum, 12)
        linhas[i] = (t, tipo, *p)
    S.setstate(estado)
    linhas.sort()
    return [(f"C{i:04d}", txt(t), tipo, la, lo) for i, (t, tipo, la, lo) in enumerate(linhas, 1)], evitados


OBJETOS = ["boné", "garrafa de água", "luva", "óculos escuros", "chave", "bastão de caminhada", "celular",
           "coleira de cachorro", "brinquedo", "lenço", "carteira", "mochila", "fone de ouvido", "boné infantil",
           "guarda-chuva", "protetor solar", "casaco", "lanterna", "relógio esportivo", "marmita"]


def monta_achados(casa):
    """Objetos perdidos nas trilhas. Quem anda mais acha mais, e quem anda todo dia acha muito."""
    pontos = []
    for _, linha in MAPA["trilhas"]:
        for a, b in zip(linha, linha[1:]):
            meio = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if -85.360 < meio[1] < -85.3265 and 34.9905 < meio[0] < 35.0225:
                peso = 1.0 if km(meio, casa) < 1.7 else 0.45
            elif 35.064 < meio[0] < 35.079 and -85.316 < meio[1] < -85.305:
                peso = 0.55
            else:
                continue
            pontos.append((a, b, peso * km(a, b)))
    acum, soma = [], 0.0
    for *_, p in pontos:
        soma += p
        acum.append(soma)
    linhas = []
    while len(linhas) < 240:
        a, b, _ = pontos[bisect.bisect(acum, S.random() * soma)]
        f = S.random()
        p = (round(a[0] + (b[0] - a[0]) * f, 5), round(a[1] + (b[1] - a[1]) * f, 5))
        n = S.choice(NOITES)
        perto = km(p, casa) < 1.7
        do_walter = perto and sum(x[4] == "Walter Boone" for x in linhas) < 36 and S.random() < 0.24
        if do_walter:
            t, quem = hora(n, 6, S.randint(5, 85)), "Walter Boone"
        else:
            t = hora(n, S.randint(8, 18), S.randrange(60))
            quem = S.choices(["equipe do parque", "visitante"], [3, 2])[0]
        linhas.append((t, S.choice(OBJETOS), *p, quem))
    linhas.sort()
    return [(f"A{i:03d}", txt(t), o, la, lo, q) for i, (t, o, la, lo, q) in enumerate(linhas, 1)]


NOMES = ["Alan", "Bonnie", "Carl", "Dora", "Eddie", "Faye", "Gus", "Hazel", "Ian", "Joyce", "Kurt", "Lila", "Miles",
         "Nina", "Oscar", "Pearl", "Quincy", "Rhonda", "Seth", "Trudy", "Vince", "Wanda", "Yusuf", "Zoe", "Amir",
         "Celia", "Dwight", "Elena", "Felix", "Greta"]
SOBRENOMES = ["Abbott", "Barlow", "Conner", "Dalton", "Easley", "Farrow", "Gibbs", "Hollis", "Ivey", "Jarvis",
              "Keller", "Lowry", "Mercer", "Nolan", "Osborne", "Pickett", "Quill", "Ramos", "Sutter", "Thorne",
              "Upton", "Vaughn", "Weller", "Yates", "Zimmer", "Ashby", "Bristow", "Cortez", "Draper", "Ellison"]
DESFECHOS = [("voltou por conta própria", 27), ("estava com parentes", 15), ("estava em um hospital", 9),
             ("localizado em outro bairro", 9)]


def monta_desaparecidos():
    trechos, acum = pedacos({"rua": 1.0, "rua larga": 0.6})
    linhas, desfechos = [], [d for d, n in DESFECHOS for _ in range(n)]
    S.shuffle(desfechos)
    sobrenomes, primeiros = SOBRENOMES * 2, NOMES * 2
    S.shuffle(sobrenomes)
    S.shuffle(primeiros)
    for i in range(1, len(desfechos)):          # duas pessoas não podem ter o mesmo nome e sobrenome
        if (primeiros[i], sobrenomes[i]) in zip(primeiros[:i], sobrenomes[:i]):
            sobrenomes[i], sobrenomes[i - 1] = sobrenomes[i - 1], sobrenomes[i]
    for i, fim in enumerate(desfechos):
        mora, achado = (sorteia_ponto(trechos, acum, 15) for _ in range(2))
        n = S.choice(NOITES[:-20])
        if fim == "estava em um hospital":
            achado = (35.04865, -85.29165)
        linhas.append((n, f"{primeiros[i]} {sobrenomes[i]}", S.randint(16, 81), *mora, fim,
                       (n + timedelta(days=S.choice([1, 1, 2, 2, 3, 4, 6, 9]))).isoformat(),
                       *(mora if fim == "voltou por conta própria" else achado)))
    registro = {"V1": date(2024, 8, 15), "V2": date(2024, 11, 3), "V3": date(2025, 2, 22),
                "V4": date(2025, 5, 16), "V5": date(2025, 8, 20), "V6": date(2025, 9, 28)}
    for caso, nome, idade, _, _, achado, la, lo, _ in VITIMAS:
        linhas.append((registro[caso], nome, idade, *ENDERECO[caso], "encontrado morto", achado, la, lo))
    linhas.sort(key=lambda x: (x[0], x[1]))
    return [(f"M{i:02d}", l[0].isoformat(), *l[1:]) for i, l in enumerate(linhas, 1)]


# ---------------------------------------------------------- pôr do sol -------
def por_do_sol(dia):
    """Hora do pôr do sol em Chattanooga, no relógio local, com erro de poucos minutos."""
    n = dia.timetuple().tm_yday
    decl = math.radians(-23.44) * math.cos(2 * math.pi * (n + 10) / 365.24)
    b = 2 * math.pi * (n - 81) / 364
    equacao = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    lat = math.radians(35.03)
    ang = math.degrees(math.acos((math.sin(math.radians(-0.833)) - math.sin(lat) * math.sin(decl))
                                 / (math.cos(lat) * math.cos(decl))))
    utc = 12 + ang / 15 + 85.31 / 15 - equacao / 60
    verao = (date(2024, 3, 10) <= dia < date(2024, 11, 3)) or (date(2025, 3, 9) <= dia < date(2025, 11, 2))
    return hora(dia, 0) + timedelta(minutes=round((utc - (4 if verao else 5)) * 60))


# ------------------------------------------------------------ veículos -------
# quilômetros por rua, só de ida, medidos na malha do OpenStreetMap a partir da Broad com a 27th
RUA_KM = {"V1": 5.68, "V3": 2.81, "V4": 5.32, "V5": 4.05}
KIMBALL_IDA, KIMBALL_VOLTA = 25.5, 27.3        # milhas: da encosta até Kimball, e de Kimball ao pátio
CASAS_KM = [2.6, 3.3, 3.6, 4.4, 5.2, 6.1]      # caronas que terminaram bem
# as noites de quem ligou para a linha de denúncias: ele saiu, ofereceu carona e voltou para o pátio
ABORDAGENS = {date(2024, 10, 31): (51, 8, 0.4), date(2024, 11, 27): (47, 7, 0.5), date(2025, 3, 9): (48, 6, 0.4),
              date(2025, 4, 20): (47, 12, 0.9), date(2025, 7, 3): (46, 19, 0.3)}      # minuto da saída, duração, milhas
# o guincho nas quatro noites: a hora das outras três saídas
GUINCHO = {"V1": ((18, 25), (20, 40), (26, 10)), "V3": ((18, 7), (20, 52), (24, 50)),
           "V4": ((17, 58), (20, 31), (25, 48)), "V5": ((18, 41), (21, 3), (26, 27))}


def escala(n):
    if n.weekday() < 2:
        return "O. Grady"
    if FERIAS[0] <= n <= FERIAS[1]:
        return "B. Kemp"
    return "N. Hargrove"


def monta_veiculos():
    """Uma linha por saída, com hodômetro contínuo em cada veículo."""
    saidas, notas = {e[3]: [] for e in textos.EMPRESAS}, []

    do_neal = sorted(n for n in FALHA if escala(n) == "N. Hargrove" and n < date(2025, 9, 1)
                     and n not in NOITE.values() and n not in RELATOS and n != CARONA_BOA)
    caronas = dict(zip(sorted(T.sample(do_neal, 6)), T.sample(CASAS_KM, 6)))
    caronas[CARONA_BOA] = 6.3
    combustivel = {n for i, n in enumerate(NOITES) if i % 9 == 4}
    combustivel = {n for n in combustivel if n not in TROCAS and n not in FALHA} | {NOITE["V5"]}
    avulsas = T.sample([n for n in NOITES if n not in FALHA and n not in combustivel and n not in TROCAS], 14)

    for n in NOITES:
        quem, noite = escala(n), []
        if n in combustivel:
            ini = hora(n, 22, T.randint(4, 12))
            noite.append((ini, ini + T.randint(12, 17) * MIN, round(T.uniform(0.7, 0.9), 1), "combustível"))
            notas.append((n, ini + T.randint(5, 9) * MIN, quem if n not in TROCAS else "N. Hargrove"))
        ini = hora(n, 22, T.randint(30, 38) if n in combustivel else T.randint(0, 14))
        noite.append((ini, ini + T.randint(17, 26) * MIN, round(T.uniform(1.2, 1.8), 1), "ronda"))
        caso = next((v for v, d in NOITE.items() if d == n), None)
        meia = hora(n, 24, T.randint(26, 41))
        if caso == "V4":
            ini, fim = hora(n, 23, 50), hora(n, 25, 34)
            noite.append((ini, fim, round(RUA_KM[caso] / MILHA + KIMBALL_IDA + KIMBALL_VOLTA + 0.2, 1), "jantar"))
            meia = hora(n, 25, 49)
        elif caso:
            ini = hora(n, 23, {"V1": 49, "V3": 52, "V5": 47}[caso])
            dura = {"V1": 47, "V3": 36, "V5": 41}[caso]
            noite.append((ini, ini + dura * MIN, round(2 * RUA_KM[caso] / MILHA + 0.1, 1), "ronda"))
            meia = ini + (dura + 14) * MIN
        elif n in caronas:
            ini = hora(n, 23, T.randint(45, 54))
            dura = round(2 * caronas[n] / 38 * 60) + T.randint(4, 7)
            noite.append((ini, ini + dura * MIN, round(2 * caronas[n] / MILHA + T.uniform(0.0, 0.3), 1), "ronda"))
            meia = max(meia, ini + (dura + 12) * MIN)
        elif n in ABORDAGENS:
            minuto, dura, milhas = ABORDAGENS[n]
            noite.append((hora(n, 23, minuto), hora(n, 23, minuto + dura), milhas, "ronda"))
        elif n in avulsas:
            ini = hora(n, 23, T.randint(32, 58)) if avulsas.index(n) < 4 else hora(n, 25, T.randint(20, 55))
            milhas = round(T.uniform(1.8, 6.5), 1)
            fim = ini + round(milhas * MILHA / 34 * 60 + T.randint(6, 14)) * MIN
            motivo = T.choice(["lanche", "peça", "banco"]) if T.random() < 0.6 else "ronda"
            noite.append((ini, fim, milhas, "peça" if quem == "O. Grady" else motivo))
            if ini.hour == 23:
                meia = max(meia, fim + 9 * MIN)
        noite.append((meia, meia + T.randint(17, 26) * MIN, round(T.uniform(1.2, 1.8), 1), "ronda"))
        for h in (27, 29):
            ini = hora(n, h, T.randint(0, 16))
            noite.append((ini, ini + T.randint(17, 26) * MIN, round(T.uniform(1.2, 1.8), 1), "ronda"))
        saidas["HY-2"] += [(quem, *s) for s in sorted(noite)]

        # os outros veículos seguem a vida deles
        t = hora(n, 18, T.randint(0, 70))
        if n in NOITE.values():                      # quatro noites de trabalho comum para o guincho
            cedo, noitinha, tarde = GUINCHO[caso]
            for a, b in (cedo, noitinha, (23, T.randint(8, 22)), tarde):
                ini = hora(n, a, b)
                milhas = round(T.uniform(17, 26), 1)
                fim = ini + round(milhas * MILHA / 42 * 60 + T.randint(30, 40)) * MIN
                saidas["DT-1"].append(("C. Dugan", ini, fim, milhas, T.choice(["reboque", "pane", "acidente"])))
            t = hora(n, 29)
        while t < hora(n, 29):
            milhas = round(T.uniform(4, 26), 1)
            fim = t + round(milhas * MILHA / 42 * 60 + T.randint(18, 40)) * MIN
            saidas["DT-1"].append(("C. Dugan", t, fim, milhas, T.choice(["reboque", "pane", "chave trancada", "acidente"])))
            t = fim + T.randint(25, 200) * MIN
        por = por_do_sol(n)
        ini = por + T.randint(4, 14) * MIN
        if n == date(2024, 11, 3):
            ini = hora(n, 17, 52)
        quem = "L. Tate" if n.weekday() not in (1, 2) else "M. Osei"
        saidas["SP-4"].append((quem, ini, ini + T.randint(48, 66) * MIN, round(T.uniform(14.2, 17.8), 1), "fechamento"))
        for h, quem in ((19, "D. Ruiz"), (23, "D. Ruiz"), (31, "P. Lyle")):
            ini = hora(n, h, T.randint(0, 9))
            saidas["SB-1"].append((quem, ini, ini + T.randint(24, 33) * MIN, round(T.uniform(5.8, 6.6), 1), "funcionários"))
        ini = hora(n, 28, T.randint(20, 40))
        saidas["RL-3"].append(("H. Moss", ini, ini + T.randint(70, 95) * MIN, round(T.uniform(10.5, 13.0), 1), "entrega"))

    linhas = []
    odometro = {"HY-2": 41207.4, "DT-1": 118930.2, "SP-4": 60114.8, "SB-1": 87450.0, "RL-3": 73012.6}
    empresa = {e[3]: e[0] for e in textos.EMPRESAS}
    for veiculo, lista in saidas.items():
        o = odometro[veiculo]
        for quem, ini, fim, milhas, motivo in sorted(lista, key=lambda s: s[1]):
            linhas.append((empresa[veiculo], veiculo, quem, txt(ini), txt(fim), round(o, 1), round(o + milhas, 1), motivo))
            o = round(o + milhas, 1)
    linhas.sort(key=lambda l: (l[3], l[1]))
    return linhas, notas, caronas


def monta_recibos(notas):
    """A hora é a que a máquina de cada loja imprime no papel."""
    def papel(ano, mes, dia, h, m):
        return datetime(ano, mes, dia, h, m)

    kimball, cidade = "Kimball, TN", "Chattanooga, TN"
    r = [("Walter Boone", "Nickajack Diner", kimball, papel(*d), v, "sopa, torta de noz-pecã, café", "cartão de débito")
         for d, v in (((2025, 1, 31, 22, 54), 17.20), ((2025, 2, 7, 22, 51), 17.20), ((2025, 2, 21, 22, 58), 18.45),
                      ((2025, 3, 7, 22, 49), 17.20), ((2025, 5, 16, 22, 55), 17.90), ((2025, 8, 15, 22, 52), 17.90))]
    r += [
        ("Neal Hargrove", "Interstate Travel Stop", kimball, papel(2025, 5, 15, 23, 58), 11.35, "sanduíche, café grande", "cartão de crédito"),
        ("Neal Hargrove", "Jasper Hardware", "Jasper, TN", papel(2025, 9, 8, 15, 12), 42.80, "filtro, óleo", "cartão de crédito"),
        ("Neal Hargrove", "Interstate Travel Stop", kimball, papel(2025, 9, 29, 13, 5), 9.80, "café, revista", "dinheiro"),
        ("Otis Grady", "Cafeteria do Hospital St. Brendan", cidade, papel(2025, 8, 19, 23, 51), 6.75, "café, bolinho", "cartão de débito"),
        ("Otis Grady", "Estacionamento do Hospital St. Brendan", cidade, papel(2025, 8, 20, 2, 14), 12.00, "entrada 7:36 PM, saída 2:14 AM", "cartão de débito"),
        ("Otis Grady", "Mercado da Main", cidade, papel(2025, 8, 21, 10, 40), 23.10, "fraldas, flores", "cartão de débito"),
        ("Grant Sewell", "Mercado da Main", cidade, papel(2025, 9, 26, 18, 22), 31.05, "compras", "cartão de crédito"),
        ("Grant Sewell", "Posto Scenic", cidade, papel(2025, 9, 27, 21, 52), 38.60, "gasolina, café", "cartão de crédito"),
        ("Grant Sewell", "Biblioteca do Centro", cidade, papel(2025, 9, 29, 12, 10), 1.50, "cópias, 6 páginas", "dinheiro"),
        ("Carol Ann Whitfield", "Estacionamento de Cravens", cidade, papel(2024, 11, 3, 16, 41), 3.00, "tíquete do dia", "cartão de crédito"),
        ("Dennis Rourke", "Mercado da Main", cidade, papel(2025, 9, 27, 12, 48), 9.40, "almoço", "cartão de débito"),
        ("Cal Dugan", "Posto Broad 23", cidade, papel(2025, 2, 22, 1, 12), 61.00, "diesel", "cartão de crédito"),
        ("Cal Dugan", "Posto Broad 23", cidade, papel(2025, 5, 15, 21, 17), 58.20, "diesel", "cartão de crédito"),
        ("Leon Tate", "The Lamplighter", cidade, papel(2025, 8, 19, 22, 40), 14.00, "jantar", "cartão de débito"),
        ("June Albright", "Mercearia Tiftonia", cidade, papel(2025, 3, 1, 10, 25), 22.15, "compras", "vale"),
        ("Ray Colley", "Hospital de Knoxville", "Knoxville, TN", papel(2025, 2, 24, 11, 0), 0.00, "alta; internado desde 2/12/2025", "convênio"),
        ("Gladys Moreau", "Mercado da Main", cidade, papel(2025, 5, 15, 17, 30), 44.90, "compras", "cartão de débito"),
        ("Samuel Price", "Mercado da Main", cidade, papel(2025, 8, 20, 9, 12), 16.30, "compras", "cartão de débito"),
    ]
    for n, t, quem in notas:
        if n >= date(2025, 8, 1):
            r.append(("Halloran Yards", "Posto Broad 23", cidade, t, round(T.uniform(34, 57), 2), "gasolina, HY-2",
                      f"cartão da empresa, senha de {quem}"))
    r.sort(key=lambda x: (x[3], x[0]))
    return [(f"R{i:02d}", pessoa, loja, onde, t.strftime("%m/%d/%Y %I:%M %p"), valor, itens, como)
            for i, (pessoa, loja, onde, t, valor, itens, como) in enumerate(r, 1)]


# ---------------------------------------------------------------- banco -----
def main():
    atraso, ultimas = monta_viagens()
    cartoes, valid, _ = monta_cartoes(atraso)
    casa = next((la, lo) for nome, _, _, la, lo in textos.LUGARES if nome == "Casa de Walter Boone")
    chamados, evitados = monta_chamados()
    veiculos, notas, _ = monta_veiculos()

    tabelas = {
        "vitimas": ("caso TEXT, nome TEXT, idade INTEGER, ocupacao TEXT, sumiu_em TEXT, achado_em TEXT, "
                    "latitude REAL, longitude REAL, causa TEXT", VITIMAS),
        "pertences": ("caso TEXT, item TEXT, observacao TEXT", textos.PERTENCES),
        "depoimentos": ("depoimento TEXT, colhido_em TEXT, pessoa TEXT, papel TEXT, texto TEXT",
                        [(f"D{i:02d}", *d) for i, d in enumerate(sorted(textos.DEPOIMENTOS, key=lambda d: d[0]), 1)]),
        "noticias": ("data TEXT, titulo TEXT, texto TEXT", textos.NOTICIAS),
        "lugares": ("lugar TEXT, tipo TEXT, descricao TEXT, latitude REAL, longitude REAL", textos.LUGARES),
        "desaparecidos": ("registro TEXT, registrado_em TEXT, nome TEXT, idade INTEGER, latitude_endereco REAL, "
                          "longitude_endereco REAL, desfecho TEXT, encontrado_em TEXT, latitude_encontro REAL, "
                          "longitude_encontro REAL", monta_desaparecidos()),
        "chamados": ("chamado TEXT, data_hora TEXT, tipo TEXT, latitude REAL, longitude REAL", chamados),
        "achados_trilha": ("achado TEXT, data_hora TEXT, objeto TEXT, latitude REAL, longitude REAL, "
                           "entregue_por TEXT", monta_achados(casa)),
        "paradas": ("parada TEXT, linha TEXT, ordem INTEGER, nome TEXT, latitude REAL, longitude REAL",
                    [(CODIGO[nome], linha, i, nome, la, lo) for linha, lista in LINHAS.items()
                     for i, (nome, la, lo, _) in enumerate(lista, 1)]),
        "cartoes": ("cartao TEXT, tipo TEXT, emissor TEXT, emitido_em TEXT", cartoes),
        "validacoes": ("cartao TEXT, data_hora TEXT, linha TEXT, parada TEXT",
                       [(c, txt(t), linha, p) for c, t, linha, p in valid]),
        "ultimas_viagens": ("noite TEXT, linha TEXT, saida_prevista TEXT, saida_real TEXT, chegada_prevista TEXT, "
                            "chegada_real TEXT", ultimas),
        "empresas": ("empresa TEXT, ramo TEXT, lugar TEXT, veiculo TEXT, descricao TEXT, como_registra TEXT",
                     textos.EMPRESAS),
        "saidas_veiculos": ("empresa TEXT, veiculo TEXT, motorista TEXT, saida TEXT, volta TEXT, "
                            "hodometro_saida REAL, hodometro_volta REAL, motivo TEXT", veiculos),
        "recibos": ("recibo TEXT, pessoa TEXT, estabelecimento TEXT, cidade TEXT, impresso TEXT, valor_usd REAL, "
                    "itens TEXT, pagamento TEXT", monta_recibos(notas)),
    }
    if os.path.exists(BANCO):
        os.remove(BANCO)
    con = sqlite3.connect(BANCO)
    for nome, (colunas, linhas) in tabelas.items():
        con.execute(f"CREATE TABLE {nome} ({colunas})")
        con.executemany(f"INSERT INTO {nome} VALUES ({','.join('?' * len(linhas[0]))})", linhas)
        print(f"{nome:18s} {len(linhas):7d}")
    con.commit()
    con.execute("VACUUM")
    con.close()
    print("Chamados que cairiam na área da segurança particular:", evitados)
    print("Banco pronto:", BANCO)


if __name__ == "__main__":
    main()
