"""Gera o banco do Caso 22. Conta o final: não abra antes de terminar.

Tudo aqui é ficção: pessoas, empresas, linhas de ônibus e mortes foram inventadas.
A cidade, as ruas, o calendário e o pôr do sol são de verdade. As ruas e trilhas vêm
do base_mapa.json, © OpenStreetMap contributors, licença ODbL 1.0.

Todos os registros nascem da mesma linha do tempo. A ordem é sempre esta:

    noite -> última viagem de cada linha -> quem embarcou -> quem ficou a pé
          -> saídas do caminhão -> hodômetro -> recibos

Assim um registro nunca desmente o outro por acidente: o que não bate é o que o
caso esconde. Só no fim, quando a história já está pronta, cada sistema estraga os
dados do seu jeito: um relógio que não voltou a hora, cartões trocados, linhas
repetidas, chegadas em branco, saídas que ninguém anotou, folhas sem assinatura,
números copiados errado. O hodômetro não esquece. E, no último passo, os nomes, as senhas
e os recibos dos vigias saem do banco e vão para o kessler.dat, trancados.
Depois de gerar, rode o verificar.py, que tenta derrubar o gabarito.
"""

import bisect
import csv
import io
import json
import math
import os
import random
import re
import sqlite3
from datetime import date, datetime, timedelta

import textos
import trancados

AQUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(AQUI, "caso22.db")
R = random.Random(22112025)      # noites, ônibus e cartões
S = random.Random(17112025)      # trilhas e desaparecidos
T = random.Random(27092025)      # veículos e recibos
C = random.Random(24102025)      # chamados
U = random.Random(25122025)      # o que cada sistema estragou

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
SEM_FALHA = {date(2025, 2, 9), date(2024, 11, 3), date(2025, 8, 20), date(2025, 9, 27), date(2025, 8, 5), date(2025, 8, 12)}
FERIAS = (date(2025, 7, 14), date(2025, 7, 27))
TROCAS = {date(2025, 8, 5), date(2025, 8, 12), date(2025, 8, 19)}
SUPER_BOWL = date(2025, 2, 9)      # a noite que um dos relatos cita, e em que nada aconteceu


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


# ------------------------------------------- o que cada sistema estragou -----
TROCA_DO_PETER = date(2025, 3, 12)              # o hotel deu outro cartão a ele
RELOGIO_6 = (datetime(2024, 11, 3, 2), datetime(2025, 3, 9, 2))      # as máquinas da linha 6 não voltaram a hora
DOIS_DIGITOS = datetime(2025, 7, 1)             # o sistema novo escreve "06" em vez de "6"


def noite_de(t):
    return (t - timedelta(hours=6)).date()


def baldeadores(valid):
    """Para cada noite, quem pegou o último 6 e quem também pegou o 9, entre os que têm esse costume."""
    seis, nove = {}, {}
    ordem = {CODIGO[p[0]]: i for i, p in enumerate(LINHAS["6"])}
    for c, t, linha, parada in valid:
        n = noite_de(t)
        if linha == "6" and t >= hora(n, 22, 35) + 2 * ordem[parada] * MIN:      # a última viagem, e não a de antes
            seis.setdefault(n, set()).add(c)
        if linha == "9" and parada == CODIGO[LINHAS["9"][0][0]]:
            nove.setdefault(n, set()).add(c)
    vezes = {}
    for n, quem in seis.items():
        for c in quem & nove.get(n, set()):
            vezes[c] = vezes.get(c, 0) + 1
    fixos = {c for c, k in vezes.items() if k >= 8}
    return {n: (seis.get(n, set()) & fixos, seis.get(n, set()) & nove.get(n, set()) & fixos) for n in NOITES}


def apaga_chegadas(ultimas, valid):
    """Noites em que ninguém anotou a chegada. Na linha 6, os cartões ainda contam o que houve."""
    quem = baldeadores(valid)
    perdidas = [n for n in sorted(FALHA) if n not in NOITE.values() and n not in RELATOS and n != CARONA_BOA
                and len(quem[n][0]) >= 3 and not quem[n][1]]
    normais = [n for n in NOITES if n not in FALHA and n not in SEM_FALHA and len(quem[n][1]) >= 2]
    branco = {("6", n) for n in [NOITE["V1"], U.choice(perdidas), *U.sample(normais, 10)]}
    for linha in ("2", "4", "9", "11"):
        branco |= {(linha, n) for n in U.sample([n for n in NOITES if n not in NOITE.values()], U.randint(5, 9))}
    return [(*u[:5], None if (u[1], date.fromisoformat(u[0])) in branco else u[5]) for u in ultimas]


def estraga_cartoes(cartoes, valid, donos):
    """Cartões trocados no meio do caminho, relógio adiantado, código novo de linha e linhas repetidas."""
    cartoes, valid = list(cartoes), list(valid)
    usados = {c[0] for c in cartoes}
    dados = {c[0]: c for c in cartoes}

    def troca(velho, ultimo, emitido):
        """O cartão velho para em `ultimo`; o novo, com a mesma rotina, começa em `emitido`."""
        novo = velho
        while novo in usados or novo[5:] in ("0619", "0707"):
            novo = f"{U.randint(1000, 9899)}-{U.randint(0, 9999):04d}"
        usados.add(novo)
        cartoes.append((novo, dados[velho][1], dados[velho][2], emitido.isoformat()))
        valid[:] = [(novo if c == velho and noite_de(t) >= emitido else c, t, linha, p) for c, t, linha, p in valid
                    if not (c == velho and ultimo < noite_de(t) < emitido)]
        return novo

    donos = dict(donos)
    donos["V5 antigo"] = donos["V5"]
    donos["V5"] = troca(donos["V5"], TROCA_DO_PETER - timedelta(days=1), TROCA_DO_PETER)

    # passageiros vivos que perderam o cartão logo depois de uma noite de falha
    quem, trocados = baldeadores(valid), []
    meio = [n for n in sorted(FALHA) if date(2024, 8, 1) < n < date(2025, 9, 1) and n not in NOITE.values()]
    U.shuffle(meio)
    for n in meio:
        livres = sorted(c for c in quem[n][0] if c not in donos.values() and c not in [t[0] for t in trocados]
                        and all(sum(1 for x, t, *_ in valid if x == c and (t < hora(n, 0)) == antes) >= 40
                                for antes in (True, False)))
        if livres and len(trocados) < 4:
            c = U.choice(livres)
            trocados.append((c, troca(c, n, n + timedelta(days=U.randint(2, 6))), n))
    # e outros, em noites quaisquer
    vezes = {}
    for c, *_ in valid:
        vezes[c] = vezes.get(c, 0) + 1
    outros = sorted(c for c, k in vezes.items() if k >= 90 and c not in donos.values()
                    and c not in {x for t in trocados for x in t[:2]} and dados.get(c, ("", "", ""))[2] == "máquina")
    for c in U.sample(outros, 7):
        n = U.choice([n for n in NOITES if date(2024, 9, 1) < n < date(2025, 8, 15) and n not in FALHA])
        troca(c, n, n + timedelta(days=U.randint(2, 9)))

    linhas = []
    for c, t, linha, p in valid:
        if linha == "6" and RELOGIO_6[0] <= t < RELOGIO_6[1]:
            t += 60 * MIN
        linhas.append((c, t, linha if t < DOIS_DIGITOS else linha.zfill(2), p))
        if U.random() < 0.015:
            linhas.append(linhas[-1])
    return sorted(cartoes), sorted(linhas, key=lambda x: (x[1], x[0])), donos, trocados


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
    return patio or km(p, PONTO) < 0.52


def sorteia_ponto(trechos, acum, desvio, sorte):
    while True:
        a, b = trechos[bisect.bisect(acum, sorte.random() * acum[-1])]
        f = sorte.random()
        lat, lon = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        p = (round(lat + sorte.gauss(0, desvio) / 110950, 5), round(lon + sorte.gauss(0, desvio) / 91150, 5))
        if 34.9860 < p[0] < 35.0790 and -85.3840 < p[1] < -85.2360:
            return p


TIPOS = {"barulho": 20, "acidente de trânsito": 14, "furto": 15, "pessoa suspeita": 12, "alarme disparado": 11,
         "briga": 7, "veículo abandonado": 6, "animal solto": 5, "queda de energia": 4, "vandalismo": 6}


def de_noite(t):
    """As horas em que só a segurança particular está no pátio."""
    return t.hour < 6 or (t.hour, t.minute) >= (21, 30)


MARCOS = [(la, lo) for *_, la, lo in textos.LUGARES] + [(p[1], p[2]) for lista in LINHAS.values() for p in lista]


def na_risca(p):
    """A 500 metros de um lugar, ninguém fica em cima da risca: a contagem não pode depender da fórmula."""
    return any(abs(km(p, m) - 0.5) < 0.004 for m in MARCOS)


def monta_chamados():
    """De dia se liga de todo canto. De noite, em volta do pátio, ninguém liga para a polícia."""
    trechos, acum = pedacos({"rua": 1.0, "rua larga": 1.6, "avenida": 2.3})
    linhas, evitados = [], 0
    while len(linhas) < 2400:
        p = sorteia_ponto(trechos, acum, 12, C)
        t = hora(C.choice(NOITES), C.choices(range(24), [5, 4, 3, 2, 1, 1, 2, 3, 4, 4, 4, 5, 5, 5, 5, 6, 7, 7, 7, 7, 8, 9, 9, 8])[0],
                 C.randrange(60))
        evitados += de_noite(t) and no_vazio(p)
        # à noite, em volta do pátio, os chamados rareiam aos poucos: ninguém patrulha com compasso
        while na_risca(p) or de_noite(t) and (no_vazio(p) or C.random() > (km(p, PONTO) - 0.52) / 0.38):
            p = sorteia_ponto(trechos, acum, 12, C)
        linhas.append((t, C.choices(list(TIPOS), list(TIPOS.values()))[0], *p))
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
        if any(x[2:4] == p for x in linhas):
            p = (round(p[0] + 0.00012, 5), p[1])
        linhas.append((t, S.choice(OBJETOS), *p, quem))
    linhas.sort()
    return [(f"A{i:03d}", txt(t), o, la, lo, q) for i, (t, o, la, lo, q) in enumerate(linhas, 1)]


NOMES = ["Alan", "Bonnie", "Carl", "Dora", "Eddie", "Faye", "Gus", "Hazel", "Ian", "Joyce", "Kurt", "Lila", "Miles",
         "Nina", "Oscar", "Pearl", "Quincy", "Rhonda", "Seth", "Trudy", "Vince", "Wanda", "Yusuf", "Zoe", "Amir",
         "Celia", "Dwight", "Elena", "Felix", "Greta"]
SOBRENOMES = ["Abbott", "Barlow", "Conner", "Dalton", "Easley", "Farrow", "Gibbs", "Lassiter", "Ivey", "Jarvis",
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
        mora, achado = (sorteia_ponto(trechos, acum, 15, S) for _ in range(2))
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
DESVIO = {"V1": 1.0, "V3": 0.7, "V4": 1.3, "V5": 0.8}      # ninguém faz o caminho mais curto do mapa
CASAS_KM = [2.6, 3.3, 3.6, 4.4, 5.2, 6.1]      # caronas que terminaram bem
# as noites de quem ligou para a linha de denúncias: ele saiu, ofereceu carona e voltou para o pátio
ABORDAGENS = {date(2024, 10, 31): (51, 8, 0.4), date(2024, 11, 27): (47, 7, 0.7), date(2025, 3, 9): (48, 6, 0.4),
              date(2025, 4, 20): (47, 12, 0.9)}      # minuto da saída, duração, milhas
KAYLA = date(2025, 7, 3)                       # quem parou para ela foi o guincho
# o guincho nas noites que importam: a hora das outras saídas, e a saída perto da meia-noite (minuto, duração, milhas)
GUINCHO = {NOITE["V1"]: ((18, 25), (20, 40), (26, 10)), NOITE["V3"]: ((18, 7), (20, 52), (24, 50)),
           NOITE["V4"]: ((17, 58), (20, 31), (25, 48)), NOITE["V5"]: ((18, 41), (21, 3), (26, 27)),
           KAYLA: ((18, 12), (20, 25), (25, 20)), SUPER_BOWL: ((19, 2), (25, 35))}
MEIA_NOITE = {NOITE["V1"]: (46, 55, 11.8), NOITE["V3"]: (51, 38, 9.4), NOITE["V4"]: (48, 64, 14.6),
              NOITE["V5"]: (44, 32, 5.0), KAYLA: (37, 49, 8.7), SUPER_BOWL: (45, 41, 9.9)}
NA_GARAGEM = {date(2024, 11, 27), date(2025, 4, 20), CARONA_BOA}      # nestas o guincho não podia ser
SENHA = {"N. Hargrove": "4471", "O. Grady": "2068", "B. Kemp": "3950"}
# no alto da folha vai o número do crachá, e cada um escreve de um jeito
ASSINA = {"N. Hargrove": ["117", "0117", "HY-117"], "O. Grady": ["204", "0204", "HY-204"], "B. Kemp": ["231", "0231", "HY-231"]}
COBERTOS = {"HY-2", "SB-1", "RL-3"}            # três empresas cobriram o nome de quem dirigiu
# (milhas, minutos) de uma ronda comum: cada vigia tem o seu jeito de dar a volta no pátio
RONDA = {"O. Grady": ((1.2, 1.5), (17, 21)), "N. Hargrove": ((1.4, 1.8), (20, 26)), "B. Kemp": ((1.3, 1.6), (18, 24))}


def escala(n):
    if n.weekday() < 2:
        return "O. Grady"
    if FERIAS[0] <= n <= FERIAS[1]:
        return "B. Kemp"
    return "N. Hargrove"


def troca_vizinhos(valor):
    """Quem copia o número do painel às vezes troca dois algarismos de lugar. Só vale se o número crescer."""
    d = list(f"{valor:.1f}")
    pares = [i for i in range(len(d) - 5, len(d) - 3) if d[i] < d[i + 1]]
    if not pares:
        return None
    i = T.choice(pares)
    d[i], d[i + 1] = d[i + 1], d[i]
    return float("".join(d))


def monta_veiculos():
    """Uma linha por saída anotada. As outras não viram linha, mas o hodômetro anda do mesmo jeito."""
    saidas, notas = {e[3]: [] for e in textos.EMPRESAS}, []

    do_neal = sorted(n for n in FALHA if escala(n) == "N. Hargrove" and n < date(2025, 9, 1)
                     and n not in NOITE.values() and n not in RELATOS and n != CARONA_BOA)
    do_otis = sorted(n for n in FALHA if escala(n) == "O. Grady" and n not in NOITE.values())
    caronas = dict(zip(sorted(T.sample(do_neal, 6)), T.sample(CASAS_KM, 6)))
    sem_nota = set(T.sample(sorted(caronas), 3)) | {CARONA_BOA} | {date(2024, 11, 27), date(2025, 3, 9)}
    caronas[CARONA_BOA] = 6.3
    contadas = set(NOITE.values()) | set(caronas) | set(RELATOS) | TROCAS | {SUPER_BOWL}
    combustivel = {n for i, n in enumerate(NOITES) if i % 9 == 4}
    combustivel = {n for n in combustivel if n not in TROCAS and n not in FALHA} | {NOITE["V5"]}
    livres = [n for n in NOITES if n not in FALHA and n not in combustivel and n not in contadas]
    T.shuffle(livres)
    avulsas = [T.choice(do_otis)] + livres[:27]          # as 16 primeiras, perto da meia-noite
    esquecidas = set(avulsas[2:8] + avulsas[17:21])
    curtas = set(livres[27:42]) | set(T.sample([n for n in do_neal if n not in caronas], 3))
    sem_nome = set(livres[42:67]) | {NOITE["V1"]}        # folhas que ninguém assinou
    comuns = [n for n in NOITES if n not in GUINCHO and n not in NA_GARAGEM]      # o guincho não sabe de falha de ônibus
    guincho_tarde = {n for grupo in ([n for n in comuns if n in FALHA], [n for n in comuns if n not in FALHA])
                     for n in T.sample(grupo, round(0.20 * len(grupo)))}

    for n in NOITES:
        quem, noite = escala(n), []                  # (saída, volta, milhas, motivo); motivo None: ninguém anotou
        assina = "" if n in sem_nome else ASSINA[quem][0] if n in contadas else T.choices(ASSINA[quem], [8, 2, 1])[0]
        milha, minuto_ = RONDA["N. Hargrove" if n in TROCAS else quem]

        def ronda(ini):
            esqueceu = n not in contadas and T.random() < 0.03
            noite.append((ini, ini + T.randint(*minuto_) * MIN, round(T.uniform(*milha), 1), None if esqueceu else "ronda"))

        if n in combustivel:
            ini = hora(n, 22, T.randint(4, 12))
            noite.append((ini, ini + T.randint(12, 17) * MIN, round(T.uniform(0.7, 0.9), 1), "combustível"))
            notas.append((n, ini + T.randint(5, 9) * MIN, quem if n not in TROCAS else "N. Hargrove"))
        ronda(hora(n, 22, T.randint(30, 38) if n in combustivel else T.randint(0, 14)))
        caso = next((v for v, d in NOITE.items() if d == n), None)
        meia = hora(n, 24, T.randint(26, 41))
        if caso == "V1":                             # não anotou a saída
            noite.append((hora(n, 23, 49), hora(n, 24, 36), round(2 * RUA_KM[caso] / MILHA + DESVIO[caso], 1), None))
            meia = hora(n, 24, 52)
        elif caso == "V3":                           # anotou uma ronda, e calou o que veio depois
            noite.append((hora(n, 23, 41), hora(n, 24, 6), 1.5, "ronda"))
            noite.append((hora(n, 24, 10), hora(n, 24, 44), round(2 * RUA_KM[caso] / MILHA + DESVIO[caso], 1), None))
            meia = hora(n, 24, 58)
        elif caso == "V4":                           # anotou tudo, com um recibo na mão
            noite.append((hora(n, 23, 50), hora(n, 25, 34),
                          round(RUA_KM[caso] / MILHA + KIMBALL_IDA + KIMBALL_VOLTA + DESVIO[caso], 1), "jantar"))
            meia = hora(n, 25, 49)
        elif caso == "V5":                           # anotou, na folha com o nome de outro
            noite.append((hora(n, 23, 47), hora(n, 24, 28), round(2 * RUA_KM[caso] / MILHA + DESVIO[caso], 1), "ronda"))
            meia = hora(n, 24, 42)
        elif n in caronas:
            ini = hora(n, 23, T.randint(45, 54))
            dura = round(2 * caronas[n] / 38 * 60) + T.randint(4, 7)
            noite.append((ini, ini + dura * MIN, round(2 * caronas[n] / MILHA * T.uniform(1.0, 1.25), 1),
                          None if n in sem_nota else "ronda"))
            meia = max(meia, ini + (dura + 12) * MIN)
        elif n in ABORDAGENS:
            minuto, dura, milhas = ABORDAGENS[n]
            noite.append((hora(n, 23, minuto), hora(n, 23, minuto + dura), milhas, None if n in sem_nota else "ronda"))
        elif n in curtas:                            # um portão, uma tampa, um contêiner: volta logo
            ini = hora(n, 23, T.randint(20, 55))
            noite.append((ini, ini + T.randint(5, 14) * MIN, round(T.uniform(0.3, 0.9), 1), T.choice([None, None, "portão dos fundos"])))
        elif n in avulsas:
            ini = hora(n, 23, T.randint(32, 58)) if avulsas.index(n) < 16 else hora(n, 25, T.randint(20, 55))
            milhas = round(T.uniform(2.3, 7.8), 1)
            fim = ini + round(milhas * MILHA / 34 * 60 + T.randint(6, 14)) * MIN
            motivo = T.choice(["lanche", "peça", "banco"]) if T.random() < 0.6 else "ronda"
            noite.append((ini, fim, milhas, None if n in esquecidas else "peça" if quem == "O. Grady" else motivo))
            if ini.hour == 23:
                meia = max(meia, fim + 9 * MIN)
        elif n not in contadas and T.random() < 0.09:      # uma ronda a mais, sem hora certa
            ronda(hora(n, 23, T.randint(12, 48)))
            meia = max(meia, noite[-1][1] + 9 * MIN)
        ronda(meia)
        for h in (27, 29):
            ronda(hora(n, h, T.randint(0, 16)))
        noite.sort(key=lambda s: s[0])
        if n not in contadas:                        # manobras dentro do pátio
            for _, fim, *_ in noite[:-1]:
                if T.random() < 0.18:
                    saidas["HY-2"].append((assina, fim + 2 * MIN, fim + 4 * MIN, T.choice([0.1, 0.1, 0.2]), None))
        saidas["HY-2"] += [(assina, a, b, m, motivo if motivo != "ronda" else T.choices(["ronda", "Ronda", "ronda "], [8, 2, 1])[0])
                           for a, b, m, motivo in noite]
        if T.random() < (0.7 if (n + timedelta(days=1)).weekday() < 5 else 0.15):       # a folha só cobre a noite
            saidas["HY-2"].append((assina, hora(n, 34), hora(n, 41), round(T.uniform(0.8, 14.0), 1), None))

        # o guincho: sai perto da meia-noite em quase um terço das noites, com ou sem falha de ônibus
        def reboca(ini, milhas, dura, anotada=True):
            servico = T.choice(["reboque", "pane", "chave trancada", "acidente"])
            nome = T.choices(["C. Dugan", "Dugan", "Cal D."], [12, 3, 1])[0]
            saidas["DT-1"].append((nome, ini, ini + dura * MIN, milhas, servico if anotada else None))
            return ini + dura * MIN

        if n in GUINCHO:                             # noites de trabalho comum
            minuto, dura, milhas = MEIA_NOITE[n]
            reboca(hora(n, 23, minuto), milhas, dura)
            for a, b in GUINCHO[n]:
                milhas = round(T.uniform(17, 26), 1)
                reboca(hora(n, a, b), milhas, round(milhas * MILHA / 42 * 60 + T.randint(30, 40)))
        else:
            t = hora(n, 18, T.randint(0, 70))
            alvo = hora(n, 23, T.randint(40, 59)) if n in guincho_tarde else None
            while t < hora(n, 29):
                if alvo and t + 102 * MIN > alvo:
                    t, alvo = alvo, None
                if n in NA_GARAGEM and hora(n, 21, 45) < t < hora(n, 24, 20):
                    t = hora(n, 24, T.randint(20, 60))
                milhas = round(T.uniform(4, 26), 1)
                t = reboca(t, milhas, round(milhas * MILHA / 42 * 60 + T.randint(18, 40)), n in NA_GARAGEM or T.random() > 0.05)
                t += T.randint(25, 200) * MIN
                if alvo:
                    t = min(t, alvo)
        if T.random() < 0.5:
            saidas["DT-1"].append(("", hora(n, 34), hora(n, 40), round(T.uniform(3, 40), 1), None))

        ini = por_do_sol(n) + T.randint(4, 14) * MIN
        if n == date(2024, 11, 3):
            ini = hora(n, 17, 52)
        nome = T.choices(["L. Tate", "Tate"], [5, 1])[0] if n.weekday() not in (1, 2) else T.choices(["M. Osei", "Osei"], [5, 1])[0]
        saidas["SP-4"].append((nome, ini, ini + T.randint(48, 66) * MIN, round(T.uniform(14.2, 17.8), 1), "fechamento"))
        if caso is None and T.random() < 0.45:
            saidas["SP-4"].append(("", hora(n, 32), hora(n, 38), round(T.uniform(1.5, 18.0), 1), None))
        for h, quem in ((19, "D. Ruiz"), (23, "D. Ruiz"), (31, "P. Lyle")):
            ini = hora(n, h, T.randint(0, 9))
            saidas["SB-1"].append((quem, ini, ini + T.randint(24, 33) * MIN, round(T.uniform(5.8, 6.6), 1), "funcionários"))
        ini = hora(n, 28, T.randint(20, 40))
        saidas["RL-3"].append(("H. Moss", ini, ini + T.randint(70, 95) * MIN, round(T.uniform(10.5, 13.0), 1), "entrega"))
        if T.random() < 0.6:
            saidas["RL-3"].append(("", hora(n, 33), hora(n, 39), round(T.uniform(4, 30), 1), None))

    # de vez em quando o carro parou longe, na estrada: quem ordena as saídas por milhas vê o guincho primeiro
    E, do_guincho, cabem = random.Random(57), sorted(saidas["DT-1"], key=lambda s: s[1]), []
    for a, b in zip(do_guincho, do_guincho[1:]):
        milhas = round(E.uniform(44, 71), 1)
        fim = a[1] + round(milhas * MILHA / 75 * 60 + E.randint(30, 50)) * MIN
        n = (a[1] - timedelta(hours=12)).date()
        if a[4] and fim + 20 * MIN < b[1] and not (n in contadas or n in GUINCHO or n in NA_GARAGEM):
            cabem.append((a, (a[0], a[1], fim, milhas, "reboque")))
    longos = dict(E.sample(cabem, 14))
    saidas["DT-1"] = [longos.get(s, s) for s in do_guincho]

    linhas = []
    odometro = {"HY-2": 41207.4, "DT-1": 118930.2, "SP-4": 60114.8, "SB-1": 87450.0, "RL-3": 73012.6}
    empresa = {e[3]: e[0] for e in textos.EMPRESAS}
    for veiculo, lista in saidas.items():
        o = odometro[veiculo]
        for quem, ini, fim, milhas, motivo in sorted(lista, key=lambda s: s[1]):
            if motivo:
                linhas.append((empresa[veiculo], veiculo, quem, txt(ini), txt(fim), round(o, 1), round(o + milhas, 1), motivo))
            o = round(o + milhas, 1)
    linhas.sort(key=lambda l: (l[3], l[1]))

    # onze números copiados errado, longe das noites que importam
    def pode(l):
        n = (datetime.strptime(l[3], "%Y-%m-%d %H:%M") - timedelta(hours=12)).date()
        if n in contadas or n in GUINCHO or n in NA_GARAGEM:
            return False
        return l[1] == "DT-1" or l[1] == "HY-2" and l[3][11:13] in ("03", "05")

    for veiculo, quantos in (("HY-2", 6), ("DT-1", 5)):
        while quantos:
            i = T.choice([i for i, l in enumerate(linhas) if l[1] == veiculo and pode(l)])
            errado = troca_vizinhos(linhas[i][6])
            if errado and errado - linhas[i][6] > 8:
                linhas[i] = (*linhas[i][:6], errado, linhas[i][7])
                quantos -= 1
    return linhas, notas, caronas, sem_nota


def monta_recibos(notas):
    """A hora é a que a máquina de cada loja imprime no papel."""
    def papel(ano, mes, dia, h, m):
        return datetime(ano, mes, dia, h, m)

    kimball, cidade = "Kimball, TN", "Chattanooga, TN"
    r = [("Walter Boone", "Nickajack Diner", kimball, papel(*d), v, "sopa, torta de noz-pecã, café", "cartão de débito")
         for d, v in (((2025, 1, 31, 22, 54), 17.20), ((2025, 2, 7, 22, 51), 17.20), ((2025, 2, 21, 22, 58), 18.45),
                      ((2025, 3, 7, 22, 49), 17.20), ((2025, 5, 16, 22, 55), 17.90), ((2025, 8, 15, 22, 52), 17.90))]
    r += [
        ("Neal Hargrove", "Interstate Travel Stop", kimball, papel(2025, 5, 15, 23, 58), 11.35, "sanduíche, café grande, para viagem", "cartão de crédito"),
        ("Neal Hargrove", "Jasper Hardware", "Jasper, TN", papel(2025, 9, 8, 15, 12), 42.80, "filtro, óleo", "cartão de crédito"),
        ("Neal Hargrove", "Interstate Travel Stop", kimball, papel(2025, 9, 29, 13, 5), 9.80, "café, revista", "dinheiro"),
        ("Otis Grady", "Cafeteria do Hospital St. Brendan", cidade, papel(2025, 8, 19, 23, 51), 6.75, "café, bolinho", "cartão de débito"),
        ("Otis Grady", "Estacionamento do Hospital St. Brendan", cidade, papel(2025, 8, 20, 2, 14), 12.00, "entrada 7:36 PM, saída 2:14 AM", "cartão de débito"),
        ("Otis Grady", "Mercado da Main", cidade, papel(2025, 8, 21, 10, 40), 23.10, "fraldas, flores", "cartão de débito"),
        ("Grant Sewell", "Mercado da Main", cidade, papel(2025, 9, 26, 18, 22), 31.05, "compras", "cartão de crédito"),
        ("Grant Sewell", "Posto Scenic", cidade, papel(2025, 9, 27, 21, 52), 38.60, "gasolina, café", "cartão de crédito"),
        ("Grant Sewell", "Cartório do condado", cidade, papel(2025, 9, 29, 9, 6), 9.00, "cópia de contrato social, 6 páginas", "dinheiro"),
        ("Trent Voss", "The Lamplighter", cidade, papel(2025, 9, 28, 2, 20), 96.00, "diária de porteiro, 6:00 PM às 2:00 AM", "recibo assinado"),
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
                      f"cartão da empresa, senha {SENHA[quem]}"))
    r.sort(key=lambda x: (x[3], x[0]))
    return [(f"R{i:02d}", pessoa, loja, onde, t.strftime("%m/%d/%Y %I:%M %p"), valor, itens, como)
            for i, (pessoa, loja, onde, t, valor, itens, como) in enumerate(r, 1)]


# ------------------------------------------------- o que Kessler guarda -----
DE_QUEM = {"Neal Hargrove": "117", "Otis Grady": "204"}


def csv_de(colunas, linhas):
    saida = io.StringIO()
    csv.writer(saida, lineterminator="\n").writerows([colunas, *linhas])
    return saida.getvalue()


def separa(veiculos, recibos):
    """O banco sai com os nomes e as senhas cobertos. O resto vai para a gaveta da sargento."""
    folhas = {}
    for l in veiculos:
        if l[1] == "HY-2":
            n = (datetime.strptime(l[3], "%Y-%m-%d %H:%M") - timedelta(hours=12)).date()
            folhas.setdefault(n, l[2])
    abertos = [(*l[:2], "[coberto]", *l[3:]) if l[1] in COBERTOS else l for l in veiculos]
    extrato = [(r[0], r[4], r[7].split("senha ")[1]) for r in recibos if "senha " in r[7]]
    guardados = {c: [] for c in DE_QUEM.values()}
    for r in recibos:                          # o advogado cobriu tudo, menos as iniciais de quem pagou com cartão
        if r[1] in DE_QUEM:
            iniciais = ", titular " + " ".join(p[0] + "." for p in r[1].split()) if "cartão" in r[7] else ""
            guardados[DE_QUEM[r[1]]].append((r[0], f"vigia, crachá {DE_QUEM[r[1]]}", *r[2:7], r[7] + iniciais))
    a_vista = [(*r[:7], re.sub(r"senha \d+", "senha [coberta]", r[7])) for r in recibos if r[1] not in DE_QUEM]
    colunas = ["recibo", "pessoa", "estabelecimento", "cidade", "impresso", "valor_usd", "itens", "pagamento"]
    gaveta = trancados.tranca_tudo(
        csv_de(["folha", "noite", "cracha"], [(f"H{i:03d}", n.strftime("%m/%d/%Y"), c) for i, (n, c) in enumerate(sorted(folhas.items()), 1)]),
        csv_de(["recibo", "impresso", "senha"], extrato),
        {c: csv_de(colunas, l) for c, l in guardados.items()})
    return abertos, a_vista, gaveta


# ---------------------------------------------------------------- banco -----
def main():
    atraso, ultimas = monta_viagens()
    cartoes, valid, donos = monta_cartoes(atraso)
    ultimas = apaga_chegadas(ultimas, valid)
    cartoes, valid, *_ = estraga_cartoes(cartoes, valid, donos)
    casa = next((la, lo) for nome, _, _, la, lo in textos.LUGARES if nome == "Casa de Walter Boone")
    chamados, evitados = monta_chamados()
    veiculos, notas, *_ = monta_veiculos()
    veiculos, recibos, gaveta = separa(veiculos, monta_recibos(notas))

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
                    "itens TEXT, pagamento TEXT", recibos),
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
    with open(os.path.join(AQUI, "kessler.dat"), "w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(gaveta)
    print("Chamados noturnos que cairiam na área da segurança particular:", evitados)
    print("Banco pronto:", BANCO)


if __name__ == "__main__":
    main()
