"""Gera o banco de dados do Caso 16.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import math
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BANCO = Path(__file__).parent / "caso16.db"
DIAS = ["2024-04-05", "2024-04-06", "2024-04-07", "2024-04-08"]
LATITUDE, LONGITUDE, FUSO = 39.1653, -86.5264, -4  # Bloomington, Indiana, no horário de verão
LIMITE = 50  # lux: abaixo disso em duas leituras seguidas, a porta fecha
SEMENTE = 1  # uma sorte em que as pistas ficam claras

# Horários reais do eclipse em Bloomington, segundo o Observatório Naval dos Estados Unidos.
COMECO, ESCURO, MEIO, CLARO, FIM = (datetime(2024, 4, 8, *h) for h in
                                   ((13, 49, 7), (15, 4, 46), (15, 6, 48), (15, 8, 51), (16, 22, 24)))
LUA = 1.0546  # tamanho da Lua no céu, em relação ao do Sol, que resulta nesses horários

# sensor, lugar, para que serve, quanto da luz do céu chega até ele
SENSORES = [("S1", "galinheiro", "abre e fecha a porta das galinhas", 0.35), ("S2", "portão", "acende a placa da barraca", 0.9),
            ("S3", "estufa", "liga as lâmpadas das mudas", 0.6), ("S4", "varanda", "acende a luz da casa", 0.2)]
LIMPEZA = (datetime(2024, 4, 6, 10, 10), datetime(2024, 4, 6, 10, 14))  # Ellen cobre o sensor S1 com um pano


def altura_do_sol(quando):
    """A altura do Sol no céu, em graus, por uma fórmula aproximada."""
    dia = quando.timetuple().tm_yday
    g = 2 * math.pi / 365 * (dia - 1 + (quando.hour - 12) / 24)
    equacao = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                        - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    declinacao = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
                  + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    minutos = quando.hour * 60 + quando.minute + equacao + 4 * LONGITUDE - 60 * FUSO
    angulo = math.radians(minutos / 4 - 180)
    lat = math.radians(LATITUDE)
    return math.degrees(math.asin(math.sin(lat) * math.sin(declinacao) + math.cos(lat) * math.cos(declinacao) * math.cos(angulo)))


def sol_descoberto(quando):
    """Que parte do Sol a Lua deixa ver, de 0 a 1."""
    if not COMECO < quando < FIM:
        return 1
    if ESCURO <= quando <= CLARO:
        return 0
    if quando < ESCURO:
        passo = (ESCURO - quando) / (ESCURO - COMECO)
    else:
        passo = (quando - CLARO) / (FIM - CLARO)
    d = (LUA - 1) + 2 * passo  # distância entre os centros, com o raio do Sol igual a 1
    a = math.acos((d * d + 1 - LUA * LUA) / (2 * d))
    b = math.acos((d * d + LUA * LUA - 1) / (2 * d * LUA))
    coberto = a - math.sin(2 * a) / 2 + LUA * LUA * (b - math.sin(2 * b) / 2)
    return max(0, 1 - coberto / math.pi)


def nuvens(rng, dia):
    """Quanto da luz passa pelas nuvens, minuto a minuto. O tempo de cada dia segue o registro real da cidade."""
    alvo = {"2024-04-05": lambda h: 0.28 if h < 11.5 else 0.45, "2024-04-06": lambda h: 1,
            "2024-04-07": lambda h: 1 if h < 11 else 0.55 if h < 17 else 0.8, "2024-04-08": lambda h: 0.5 if h < 10.5 else 1}[dia]
    valor, saida = alvo(6), []
    for n in range(901):
        centro = alvo(6 + n / 60)
        solto = 0.03 if centro < 1 else 0.004
        valor = min(1, max(0.15, valor + (centro - valor) * 0.08 + rng.gauss(0, solto)))
        saida.append(valor)
    return saida


def medir(rng):
    """As leituras de luz, uma por minuto, das 6h às 21h: (dia, hora, sensor, lux)."""
    luz = []
    for dia in DIAS:
        passa = nuvens(rng, dia)
        for n in range(901):
            quando = datetime.fromisoformat(dia) + timedelta(hours=6, minutes=n)
            sol = altura_do_sol(quando)
            ceu = 400 + 105000 * math.sin(math.radians(sol)) ** 1.15 * passa[n] if sol > 0 else 400 * 10 ** (sol * 0.345)
            ceu *= max(sol_descoberto(quando), 0.00012)
            for sensor, _, _, parte in SENSORES:
                lux = ceu * parte * rng.uniform(0.97, 1.03)
                if sensor == "S1" and LIMPEZA[0] <= quando <= LIMPEZA[1]:
                    lux = rng.uniform(1, 6)
                luz.append((dia, f"{quando:%H:%M}", sensor, round(lux)))
    return luz


def acontecer(rng, luz):
    """O que os aparelhos registraram: a porta obedece ao sensor S1, e o galo, à luz."""
    eventos, aberta = [], False
    leituras = [(dia, hora, lux) for dia, hora, sensor, lux in luz if sensor == "S1"]
    for antes, agora in zip(leituras, leituras[1:]):
        dia, hora = agora[:2]
        if dia != antes[0]:
            continue
        de_dia = "09:00" < hora < "18:00"
        if aberta and max(antes[2], agora[2]) < LIMITE:
            aberta = False
            fora = 9 if dia == DIAS[3] and de_dia else 2 if de_dia else 0
            eventos.append((dia, hora, "porta", "fechou", f"galinhas do lado de fora: {fora}"))
            if de_dia:
                eventos.append((dia, hora, "aplicativo", "alerta", "luz baixa durante o dia; causa provável: alguém cobriu o sensor"))
        elif not aberta and min(antes[2], agora[2]) >= LIMITE:
            aberta = True
            eventos.append((dia, hora, "porta", "abriu", ""))
            canto = datetime.fromisoformat(f"{dia} {hora}") + timedelta(minutes=rng.randint(1, 3))
            if not (dia == DIAS[1] and de_dia):
                eventos.append((dia, f"{canto:%H:%M}", "microfone", "galo cantou", ""))
    eventos.append((DIAS[1], "10:09", "aplicativo", "limpeza do sensor S1", "registrada por Ellen"))
    return sorted(eventos)


def vender(rng):
    """As vendas da barraca do portão, das 10h às 18h."""
    vendas = []
    for dia, quantas in zip(DIAS, (7, 19, 16, 74)):
        minutos = set()
        while len(minutos) < quantas:
            n = rng.randint(0, 479) if dia != DIAS[3] else round(rng.triangular(0, 479, 225))
            if dia != DIAS[3] or not 297 < n < 317:  # das 14h58 às 15h16, ninguém comprou nada
                minutos.add(n)
        for n in sorted(minutos):
            produto, preco = rng.choices([("limonada", 3), ("biscoito", 2), ("ovos (dúzia)", 5)], [6, 3, 2])[0]
            quantidade = rng.choice([1, 1, 2, 2, 3] if dia == DIAS[3] else [1, 1, 1, 2])
            vendas.append((dia, f"{10 + n // 60:02d}:{n % 60:02d}", produto, quantidade, quantidade * preco))
    return vendas


DEPOIMENTOS = [
    ("Ellen Carver", "dona da granja", "Eu estava em um avião, voltando de Lisboa. Pousei à noite e a primeira coisa que li foi o alerta. Só havia uma pessoa na granja."),
    ("Wes Tanner", "ajudante, 16 anos", "Não encostei no sensor. Fiquei no portão a tarde toda. Naquela hora, ninguém estava olhando para o galinheiro, nem eu."),
    ("Doris Hale", "vizinha", "O movimento na estrada estava uma loucura desde cedo. Lá pelas três, ouvi o galo cantar e ri sozinha."),
]


def conferir(luz, eventos, vendas):
    """Garante que cada pista sustenta a solução."""
    lux = {(d, h, s): x for d, h, s, x in luz}
    porta = [(d, h, e) for d, h, a, e, _ in eventos if a == "porta"]
    assert [x for x in porta if x[0] == DIAS[3]][1:3] == [(DIAS[3], "15:06", "fechou"), (DIAS[3], "15:11", "abriu")]
    assert [x for x in porta if x[0] == DIAS[1]][1:3] == [(DIAS[1], "10:11", "fechou"), (DIAS[1], "10:16", "abriu")]
    assert [sum(x[0] == d for x in porta) for d in DIAS] == [2, 4, 2, 4]
    # No dia 8, os quatro sensores escurecem juntos. Na limpeza, só o S1.
    assert max(lux[DIAS[3], h, s] for h in ("15:05", "15:06", "15:07", "15:08") for s in ("S1", "S2", "S3", "S4")) < 15
    assert min(lux[DIAS[1], "10:12", s] for s in ("S2", "S3", "S4")) > 8000 > 6 >= lux[DIAS[1], "10:12", "S1"]
    # A queda é gradual no dia 8, e as nuvens nunca chegam perto disso.
    assert lux[DIAS[3], "13:45", "S1"] > 28000 and 10000 < lux[DIAS[3], "14:30", "S1"] < 20000
    assert min(x for (d, h, s), x in lux.items() if d in (DIAS[0], DIAS[2]) and s == "S1" and "10:00" <= h <= "17:00") > 2500
    assert [h for d, h, a, _, _ in eventos if d == DIAS[3] and a == "microfone"][1] > "15:11"
    tarde = [v[1] for v in vendas if v[0] == DIAS[3]]
    assert max(h for h in tarde if h < "15:06") >= "14:50" and min(h for h in tarde if h > "15:06") <= "15:22"


def main():
    rng = random.Random(SEMENTE)
    luz = medir(rng)
    eventos = acontecer(rng, luz)
    vendas = vender(rng)
    conferir(luz, eventos, vendas)

    BANCO.unlink(missing_ok=True)
    banco = sqlite3.connect(BANCO)
    banco.executescript("""
        CREATE TABLE sensores (sensor TEXT PRIMARY KEY, lugar TEXT, funcao TEXT);
        CREATE TABLE luz (dia TEXT, hora TEXT, sensor TEXT REFERENCES sensores (sensor), lux INTEGER);
        CREATE TABLE eventos (dia TEXT, hora TEXT, aparelho TEXT, evento TEXT, detalhe TEXT);
        CREATE TABLE vendas (dia TEXT, hora TEXT, produto TEXT, quantidade INTEGER, valor INTEGER);
        CREATE TABLE depoimentos (pessoa TEXT, papel TEXT, depoimento TEXT);
    """)
    for tabela, linhas in (("sensores", [s[:3] for s in SENSORES]), ("luz", luz), ("eventos", eventos),
                           ("vendas", vendas), ("depoimentos", DEPOIMENTOS)):
        banco.executemany(f"INSERT INTO {tabela} VALUES ({', '.join('?' * len(linhas[0]))})", linhas)
    banco.commit()
    banco.execute("VACUUM")
    banco.close()
    print("Banco criado: caso16.db.")


if __name__ == "__main__":
    main()
