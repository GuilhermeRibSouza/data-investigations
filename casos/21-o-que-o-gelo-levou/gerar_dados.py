"""Gera o banco do Caso 21. Tudo aqui é ficção: pessoas, empresa e barcos foram inventados."""

import math
import os
import random
import sqlite3
from datetime import date, datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(AQUI, "caso21.db")
R = random.Random(21112025)

INICIO = date(2025, 8, 1)
FIM = date(2025, 11, 11)

# ---------------------------------------------------------------- pessoas ---

PESSOAS = [
    ("Aldo Vanzin", "diretor", "manhã", "C-001"),
    ("Sílvia Tomazzoni", "gerente de produção", "manhã", "C-003"),
    ("Ivo Haas", "encarregado da câmara fria", "tarde", "C-087"),
    ("Nivaldo Brum", "conferente de pescado", "noite", "C-114"),
    ("Marlene Cardoso", "etiquetagem", "manhã", "C-140"),
    ("Jandir Possamai", "vigia", "noite", "C-160"),
    ("Edite Fronza", "balança", "manhã", "C-021"),
    ("Rubens Scheidt", "conferente de pescado", "manhã", "C-112"),
    ("Clóvis Mafra", "conferente de pescado", "tarde", "C-113"),
    ("Neuza Bitencourt", "etiquetagem", "manhã", "C-141"),
    ("Odete Girardi", "etiquetagem", "tarde", "C-142"),
    ("Valmor Búrigo", "empilhadeira", "tarde", "C-095"),
    ("Jair Steiner", "empilhadeira", "noite", "C-096"),
    ("Leocádia Pavan", "expedição", "manhã", "C-070"),
    ("Tarcísio Lemos", "expedição", "tarde", "C-071"),
    ("Doralice Mendes", "câmara fria", "manhã", "C-088"),
    ("Everaldo Rocha", "câmara fria", "noite", "C-089"),
    ("Sandra Bortolini", "escritório", "manhã", "C-010"),
    ("Hélio Zanatta", "manutenção", "manhã", "C-050"),
    ("Cleusa Deon", "limpeza", "noite", "C-180"),
    ("Moacir Brandão", "vigia", "tarde", "C-161"),
    ("Iraci Sagaz", "balança", "tarde", "C-022"),
]

TURNOS = {"manhã": (7, 15), "tarde": (15, 23), "noite": (19, 1)}

# ------------------------------------------------------------ embarcações ---
# (nome, dono, mestre, comprimento_m, arqueação_bruta, rastreador no cadastro)
BARCOS = [
    ("Novo Horizonte", "Dorival Küster", "Dorival Küster", 24.0, 98, "4412"),
    ("Guarapari", "Dorival Küster", "Elpídio Küster", 23.4, 94, "7781"),
    ("Mar Aberto", "Pesca Marujo Ltda", "Osni Cardoso", 22.1, 86, "4418"),
    ("Boa Esperança", "Pesca Marujo Ltda", "Lauro Tridapalli", 21.8, 82, "4421"),
    ("Rainha do Mar", "Armação Três Marias", "Gelson Vieira", 26.5, 120, "5102"),
    ("Pérola Negra", "Armação Três Marias", "Natal Furtado", 25.9, 116, "5108"),
    ("Vitória Régia", "Armação Três Marias", "Darci Luz", 19.6, 71, "5111"),
    ("São Jorge", "Irmãos Sgrott", "Vilmar Sgrott", 18.2, 63, "6203"),
    ("Catarina", "Irmãos Sgrott", "Nelson Sgrott", 17.8, 59, "6209"),
    ("Tainha de Ouro", "Jacinto Régis", "Jacinto Régis", 16.4, 52, "6215"),
    ("Netuno", "Pesca Oceano Azul", "Adílson Brandt", 28.3, 141, "7010"),
    ("Andorinha do Mar", "Pesca Oceano Azul", "Rogério Maia", 27.1, 133, "7014"),
    ("Flor de Maio", "Zenaide Coelho", "Zenaide Coelho", 14.2, 38, ""),
    ("Dois Irmãos", "Agenor Pacheco", "Agenor Pacheco", 13.6, 34, ""),
]

# Espécies e o preço por quilo que a fábrica paga ao barco.
PRECO = {
    "sardinha-verdadeira": 3.80,
    "corvina": 6.50,
    "pescada-olhuda": 9.00,
    "anchova": 12.00,
    "cavalinha": 4.20,
    "mistura": 1.20,
}

ESQUEMA = {"Novo Horizonte", "Mar Aberto", "Boa Esperança"}
VIRADA_GELO = date(2025, 9, 15)   # quando a "nova política de gelo" começou
DEFESO = date(2025, 10, 1)        # início do defeso da sardinha-verdadeira


def hora(d, h, m):
    return datetime(d.year, d.month, d.day, h, m)


def txt(dt):
    return dt.strftime("%Y-%m-%d %H:%M")


# ------------------------------------------------------------- descargas ----

def monta_descargas():
    descargas, pagamentos = [], []
    n = 0
    for barco, dono, mestre, comp, ab, rast in BARCOS:
        dia = INICIO + timedelta(days=R.randint(0, 5))
        while dia <= FIM:
            n += 1
            # Os três barcos do esquema alternam: a maior parte das viagens volta
            # como "mistura" pesada, e no meio delas vêm viagens comuns.
            no_esquema = barco in ESQUEMA and dia >= DEFESO and R.random() < 0.72
            if no_esquema:
                especie = "mistura"
                bruto = R.randint(16200, 21400)
            elif comp < 15:
                especie = R.choice(["corvina", "pescada-olhuda", "mistura"])
                bruto = R.randint(1800, 4600)
            else:
                if dia < DEFESO:
                    especie = R.choice(
                        ["sardinha-verdadeira", "sardinha-verdadeira", "corvina",
                         "cavalinha", "pescada-olhuda", "anchova", "mistura"])
                else:
                    especie = R.choice(
                        ["corvina", "cavalinha", "cavalinha", "pescada-olhuda",
                         "anchova", "mistura"])
                bruto = R.randint(6400, 19800) if especie != "mistura" else R.randint(1400, 3200)

            if dia < VIRADA_GELO:
                frac = R.uniform(0.070, 0.102)
            elif no_esquema:
                frac = R.uniform(0.221, 0.268)
            else:
                frac = R.uniform(0.171, 0.212)
            gelo = int(round(bruto * frac, -1))

            h = R.choice([4, 5, 6, 7, 16, 17, 18, 22, 23])
            chegada = hora(dia, h, R.choice([0, 10, 20, 30, 40, 50]))
            inicio = chegada + timedelta(minutes=R.randint(20, 70))
            fim = inicio + timedelta(minutes=R.randint(70, 180))
            # Naquela noite o berço estava ocupado pelo Novo Horizonte: nenhuma
            # outra descarga acontece entre as 21h de 11/11 e as 5h de 12/11.
            if (datetime(2025, 11, 11, 21, 0) <= chegada <= datetime(2025, 11, 12, 5, 0)
                    or datetime(2025, 11, 11, 21, 0) <= fim <= datetime(2025, 11, 12, 5, 0)):
                chegada -= timedelta(days=1)
                inicio -= timedelta(days=1)
                fim -= timedelta(days=1)
            conf = ("Nivaldo Brum" if inicio.hour >= 19 or inicio.hour < 2 else
                    "Rubens Scheidt" if inicio.hour < 15 else "Clóvis Mafra")

            descargas.append((f"D{n:04d}", barco, txt(chegada), txt(inicio), txt(fim),
                              especie, bruto, gelo, conf))
            liquido = bruto - gelo
            preco = PRECO[especie]
            pagamentos.append((f"D{n:04d}", liquido, preco, round(liquido * preco, 2)))
            dia += timedelta(days=R.randint(4, 9))

    # A noite do caso: o Novo Horizonte atraca no berço 2 e descarrega 19,2 t de "mistura".
    n += 1
    descargas.append(("D9001", "Novo Horizonte", "2025-11-11 22:10", "2025-11-11 23:05",
                      "2025-11-12 00:40", "mistura", 19200, 5050, "Nivaldo Brum"))
    pagamentos.append(("D9001", 14150, 1.20, 16980.00))
    descargas.sort(key=lambda r: r[2])
    return descargas, pagamentos


# -------------------------------------------------------------- posições ----

PIER = (-26.9062, -48.6531)          # berço 2, dentro do rio
BARRA = (-26.9005, -48.6290)


def monta_posicoes():
    """PREPS: uma posição por hora, de 1 a 12 de novembro.

    Cada barco repete o mesmo ciclo: atracado, travessia para fora, pesca,
    travessia de volta. A travessia é feita a 7 ou 8 nós; a pesca, a 2 ou 4.
    """
    linhas = []
    rastreadores = [r for (_b, _d, _m, _c, _a, r) in BARCOS if r]

    def anda(lat, lon, alvo, nos):
        """Avança uma hora na direção do alvo e devolve a posição nova."""
        km = nos * 1.852
        dy = (alvo[0] - lat) * 111.0
        dx = (alvo[1] - lon) * 111.0 * math.cos(math.radians(lat))
        falta = math.hypot(dx, dy)
        if falta <= km:
            return alvo[0], alvo[1], True
        f = km / falta
        return (lat + (alvo[0] - lat) * f, lon + (alvo[1] - lon) * f, False)

    inicio = datetime(2025, 11, 1, 0, 0)
    for rast in rastreadores:
        lat, lon = PIER
        estado, resta = "atracado", R.randint(4, 30)
        alvo, rumo = None, R.uniform(0, 6.28)
        for k in range(12 * 24):
            t = inicio + timedelta(hours=k)
            if estado == "atracado":
                lat, lon = PIER[0] + R.uniform(-.0004, .0004), PIER[1] + R.uniform(-.0004, .0004)
                resta -= 1
                if resta <= 0:
                    estado = "saindo"
                    alvo = (BARRA[0] + R.uniform(-.45, .35), BARRA[1] + R.uniform(.25, .75))
            elif estado == "saindo":
                lat, lon, chegou = anda(lat, lon, alvo, R.uniform(7.2, 8.4))
                if chegou:
                    estado, resta = "pescando", R.randint(16, 40)
            elif estado == "pescando":
                nos = R.uniform(2.0, 4.4)
                rumo += R.uniform(-0.9, 0.9)
                lat += nos * 1.852 * math.cos(rumo) / 111.0
                lon += nos * 1.852 * math.sin(rumo) / (111.0 * math.cos(math.radians(lat)))
                lat = max(min(lat, -26.35), -27.60)
                lon = max(min(lon, -47.55), BARRA[1] + .08)
                resta -= 1
                if resta <= 0:
                    estado = "voltando"
            else:
                lat, lon, chegou = anda(lat, lon, BARRA, R.uniform(7.2, 8.4))
                if chegou:
                    lat, lon = PIER
                    estado, resta = "atracado", R.randint(8, 34)
            linhas.append((rast, txt(t), round(lat, 4), round(lon, 4)))

    # O rastreador 4412, que o cadastro diz ser do Novo Horizonte, está instalado
    # no Guarapari desde 7 de outubro: na noite do caso ele pesca longe da costa.
    linhas = [l for l in linhas if l[0] != "4412"]
    lat, lon = -27.02, -48.08
    estado, resta, rumo = "saindo", 0, R.uniform(0, 6.28)
    alvo = (-27.12, -47.86)
    for k in range(12 * 24):
        t = inicio + timedelta(hours=k)
        dia = (t - inicio).days
        if dia in (3, 4) and estado != "atracado":
            estado = "voltando"
        if estado == "atracado":
            lat, lon = PIER[0] + R.uniform(-.0004, .0004), PIER[1] + R.uniform(-.0004, .0004)
            resta -= 1
            if resta <= 0:
                estado, alvo = "saindo", (-27.20, -47.78)
        elif estado == "saindo":
            lat, lon, chegou = anda(lat, lon, alvo, R.uniform(7.2, 8.4))
            if chegou:
                estado = "pescando"
        elif estado == "pescando":
            nos = R.uniform(2.0, 4.4)
            rumo += R.uniform(-0.9, 0.9)
            lat += nos * 1.852 * math.cos(rumo) / 111.0
            lon += nos * 1.852 * math.sin(rumo) / (111.0 * math.cos(math.radians(lat)))
            lat = max(min(lat, -26.70), -27.45)
            lon = max(min(lon, -47.70), -48.15)
        else:
            lat, lon, chegou = anda(lat, lon, BARRA, R.uniform(7.2, 8.4))
            if chegou:
                lat, lon = PIER
                estado, resta = "atracado", 14
        linhas.append(("4412", txt(t), round(lat, 4), round(lon, 4)))

    # O 7781, que o cadastro diz ser do Guarapari, está no Novo Horizonte:
    # ele volta do mar na tarde de 11 e fica amarrado no berço 2 a noite toda.
    linhas = [l for l in linhas if not (l[0] == "7781" and l[1] >= "2025-11-11 13:00")]
    anterior = max(l for l in linhas if l[0] == "7781")
    origem = (anterior[2], anterior[3])    # de onde ele estava, para não dar salto
    t = datetime(2025, 11, 11, 13, 0)
    while t <= datetime(2025, 11, 12, 23, 0):
        if t.day == 11 and t.hour <= 20:
            f = (t.hour - 13) / 7.0
            lat = origem[0] + (BARRA[0] - origem[0]) * f + R.uniform(-.002, .002)
            lon = origem[1] + (BARRA[1] - origem[1]) * f + R.uniform(-.002, .002)
        elif t.day == 11 and t.hour == 21:
            lat, lon = PIER[0] - 0.004, PIER[1] + 0.010      # manobrando no berço
        elif t <= datetime(2025, 11, 12, 4, 0):
            lat, lon = PIER[0] + R.uniform(-.0003, .0003), PIER[1] + R.uniform(-.0003, .0003)
        else:
            f = (t - datetime(2025, 11, 12, 4, 0)).total_seconds() / 3600.0 / 8.0
            lat = PIER[0] + (origem[0] - PIER[0]) * min(f, 1.0)
            lon = PIER[1] + (origem[1] - PIER[1]) * min(f, 1.0)
        linhas.append(("7781", txt(t), round(lat, 4), round(lon, 4)))
        t += timedelta(hours=1)

    linhas.sort(key=lambda r: (r[1], r[0]))
    return linhas


# ----------------------------------------------------------- estoque/lotes --

def monta_estoque(descargas):
    lotes, estoque = [], []
    # Lotes normais de agosto e setembro.
    base = [("SV-0812", date(2025, 8, 12), "sardinha-verdadeira", 2800),
            ("SV-0826", date(2025, 8, 26), "sardinha-verdadeira", 3100),
            ("SV-0909", date(2025, 9, 9), "sardinha-verdadeira", 2650),
            ("SV-0928", date(2025, 9, 28), "sardinha-verdadeira", 3200),
            ("CV-0905", date(2025, 9, 5), "corvina", 1900),
            ("CV-1017", date(2025, 10, 17), "corvina", 2200),
            ("CA-1003", date(2025, 10, 3), "cavalinha", 2400),
            ("CA-1029", date(2025, 10, 29), "cavalinha", 2100),
            ("PO-1012", date(2025, 10, 12), "pescada-olhuda", 1600),
            ("AN-1024", date(2025, 10, 24), "anchova", 1250),
            ("AN-0916", date(2025, 9, 16), "anchova", 1180),
            ("PO-0820", date(2025, 8, 20), "pescada-olhuda", 1450),
            ("PO-0918", date(2025, 9, 18), "pescada-olhuda", 1520),
            ("PO-1105", date(2025, 11, 5), "pescada-olhuda", 1380),
            ("CV-0830", date(2025, 8, 30), "corvina", 2050),
            ("CV-1031", date(2025, 10, 31), "corvina", 2150),
            ("CA-0908", date(2025, 9, 8), "cavalinha", 2250),
            ("CA-1110", date(2025, 11, 10), "cavalinha", 1950),
            ("MX-0818", date(2025, 8, 18), "mistura", 410),
            ("MX-0922", date(2025, 9, 22), "mistura", 380),
            ("MX-1015", date(2025, 10, 15), "mistura", 360),
            ("MX-1106", date(2025, 11, 6), "mistura", 330)]
    for lote, dp, esp, caixas in base:
        lotes.append((lote, dp.isoformat(), esp, caixas))
        estoque.append((dp.isoformat(), "câmara 2" if esp == "sardinha-verdadeira" else "câmara 1",
                        lote, esp, caixas, caixas * 20, "entrada", f"PR-{lote[-4:]}"))

    # Saídas de venda, espalhadas.
    doc = 4100
    for lote, dp, esp, caixas in base:
        restam = caixas
        d = dp + timedelta(days=R.randint(6, 20))
        while restam > 300 and d <= FIM:
            sai = min(restam - 100, R.randint(240, 900))
            doc += 1
            estoque.append((d.isoformat(), "câmara 2" if esp == "sardinha-verdadeira" else "câmara 1",
                            lote, esp, -sai, -sai * 20, "saída de venda", f"NF-{doc}"))
            restam -= sai
            d += timedelta(days=R.randint(5, 16))

    # Cada descarga de "mistura" dos três barcos vira caixa de sardinha num lote
    # de setembro, dois ou três dias depois. O lote recebe peixe muito depois da
    # data de produção dele, e sempre dentro do defeso.
    sv = ["SV-0909", "SV-0928", "SV-0826", "SV-0812"]
    ajustes, i, seq = [], 0, {}
    for descarga, barco, chegada, _ini, _fim, esp, bruto, _gelo, _conf in descargas:
        if esp != "mistura" or barco not in ESQUEMA or chegada[:10] < DEFESO.isoformat():
            continue
        dia = date.fromisoformat(chegada[:10])
        caixas = int(round(bruto / 20))
        if descarga == "D9001":
            # A última: 420 caixas saíram na mesma noite, o resto no dia seguinte.
            seq["SV-0928"] = seq.get("SV-0928", 1) + 1
            ajustes.append((date(2025, 11, 11), "SV-0928", 420,
                            f"PR-0928-{seq['SV-0928']}", True))
            seq["SV-0928"] += 1
            ajustes.append((date(2025, 11, 12), "SV-0928", caixas - 420,
                            f"PR-0928-{seq['SV-0928']}", False))
            continue
        lote = sv[i % len(sv)]
        i += 1
        seq[lote] = seq.get(lote, 1) + 1
        entrada = min(dia + timedelta(days=R.randint(1, 3)), date(2025, 11, 12))
        ajustes.append((entrada, lote, caixas, f"PR-{lote[-4:]}-{seq[lote]}", False))

    for entrada, lote, caixas, documento, _noite in ajustes:
        estoque.append((entrada.isoformat(), "câmara 2", lote, "sardinha-verdadeira",
                        caixas, caixas * 20, "entrada", documento))
        # Esse peixe é vendido logo, antes que chame atenção na contagem.
        saida = entrada + timedelta(days=R.randint(6, 18))
        if saida <= date(2025, 11, 12):
            vendido = int(caixas * R.uniform(0.62, 0.88))
            doc += 1
            estoque.append((saida.isoformat(), "câmara 2", lote, "sardinha-verdadeira",
                            -vendido, -vendido * 20, "saída de venda", f"NF-{doc}"))
    estoque.sort(key=lambda r: (r[0], r[2]))
    return lotes, estoque, ajustes


# ------------------------------------------------------------- produção -----

def monta_producao():
    linhas = []
    d = INICIO
    while d <= FIM:
        if d.weekday() < 6:
            for linha in ("linha 1", "linha 2"):
                if d >= DEFESO:
                    esp = R.choice(["corvina", "cavalinha", "pescada-olhuda", "anchova"])
                else:
                    esp = R.choice(["sardinha-verdadeira", "corvina", "cavalinha",
                                    "pescada-olhuda", "anchova"])
                h = round(R.uniform(5.5, 9.0), 1)
                linhas.append((d.isoformat(), linha, esp, h, round(h * R.uniform(1.1, 2.3), 1)))
        d += timedelta(days=1)
    return linhas


# --------------------------------------------------------------- crachá -----

def monta_cracha():
    ev = []
    d = date(2025, 11, 1)
    while d <= date(2025, 11, 12):
        for nome, funcao, turno, _ in PESSOAS:
            if d.weekday() == 6 and funcao not in ("vigia", "câmara fria"):
                continue
            h0, h1 = TURNOS[turno]
            ent = hora(d, h0, R.randint(0, 20)) - timedelta(minutes=R.randint(0, 25))
            sai = hora(d, h1 % 24, R.randint(0, 40)) + (timedelta(days=1) if h1 == 1 else timedelta())
            if nome == "Nivaldo Brum" and d == date(2025, 11, 11):
                continue
            if nome == "Ivo Haas" and d == date(2025, 11, 11):
                continue
            ev.append((txt(ent), nome, "portaria", "entrada"))
            ev.append((txt(sai), nome, "portaria", "saída"))
            if funcao in ("câmara fria", "encarregado da câmara fria", "empilhadeira"):
                for _ in range(R.randint(1, 4)):
                    t = ent + timedelta(minutes=R.randint(40, 420))
                    camara = R.choice(["câmara 1", "câmara 2"])
                    ev.append((txt(t), nome, camara, "entrada"))
                    ev.append((txt(t + timedelta(minutes=R.randint(4, 25))), nome, camara, "saída"))
            if funcao == "expedição":
                for _ in range(R.randint(1, 3)):
                    t = ent + timedelta(minutes=R.randint(30, 400))
                    ev.append((txt(t), nome, "expedição", "entrada"))
                    ev.append((txt(t + timedelta(minutes=R.randint(5, 40))), nome, "expedição", "saída"))
        d += timedelta(days=1)

    # A noite de 11 para 12 de novembro.
    ev += [
        ("2025-11-11 14:52", "Ivo Haas", "portaria", "entrada"),
        ("2025-11-11 16:20", "Ivo Haas", "câmara 2", "entrada"),
        ("2025-11-11 16:41", "Ivo Haas", "câmara 2", "saída"),
        ("2025-11-11 22:05", "Ivo Haas", "portaria", "saída"),
        ("2025-11-11 23:52", "Ivo Haas", "câmara 2", "entrada"),
        ("2025-11-12 00:01", "Ivo Haas", "câmara 2", "saída"),
        ("2025-11-12 00:31", "Ivo Haas", "portaria", "saída"),
        ("2025-11-11 19:38", "Nivaldo Brum", "portaria", "entrada"),
        ("2025-11-11 21:14", "Nivaldo Brum", "câmara 2", "entrada"),
        ("2025-11-11 21:29", "Nivaldo Brum", "câmara 2", "saída"),
        ("2025-11-12 00:14", "Nivaldo Brum", "portaria", "saída"),
    ]
    ev.sort()
    return ev


# ------------------------------------------------------------- etiquetas ----

def monta_etiquetas(lotes, ajustes):
    """A etiqueta sai na hora em que a caixa é fechada, então ela acompanha a
    data de produção do lote. Quem imprime é a linha de etiquetagem."""
    linhas = []
    for lote, dp, esp, caixas in lotes:
        dp = date.fromisoformat(dp)
        restam = caixas
        atraso = 0
        while restam > 0 and atraso <= 2:
            d = dp + timedelta(days=atraso)
            for _ in range(R.randint(2, 4)):
                if restam <= 0:
                    break
                sai = min(restam, R.randint(180, 760))
                t = hora(d, R.randint(8, 16), R.choice([5, 15, 25, 35, 45, 55]))
                linhas.append((txt(t), lote, sai,
                               R.choice(["Marlene Cardoso", "Neuza Bitencourt",
                                         "Odete Girardi"])))
                restam -= sai
            atraso += 1

    # As caixas que entraram nos lotes de setembro muito depois da produção
    # também precisaram de etiqueta. Quase todas saíram de dia, pela linha.
    for entrada, lote, caixas, _documento, noite in ajustes:
        if noite:
            linhas.append(("2025-11-11 23:58", lote, 240, "Ivo Haas"))
            linhas.append(("2025-11-12 00:06", lote, 180, "Ivo Haas"))
            continue
        restam = caixas
        tiragens = R.randint(2, 3)
        for k in range(tiragens):
            sai = restam if k == tiragens - 1 else int(restam * R.uniform(0.40, 0.60))
            if sai <= 0:
                continue
            t = hora(entrada, R.randint(8, 16), R.choice([5, 15, 25, 35, 45, 55]))
            linhas.append((txt(t), lote, sai,
                           R.choice(["Marlene Cardoso", "Neuza Bitencourt", "Odete Girardi"])))
            restam -= sai
    linhas.sort()
    return linhas


# ----------------------------------------------------- maré, pontos, etc. ---

MARE = [
    ("2025-11-10 03:40", 0.4, "baixa-mar"), ("2025-11-10 09:50", 1.0, "preamar"),
    ("2025-11-10 15:20", 0.4, "baixa-mar"), ("2025-11-10 21:10", 1.1, "preamar"),
    ("2025-11-11 03:30", 0.3, "baixa-mar"), ("2025-11-11 10:20", 1.0, "preamar"),
    ("2025-11-11 16:00", 0.4, "baixa-mar"), ("2025-11-11 21:50", 1.1, "preamar"),
    ("2025-11-12 04:10", 0.3, "baixa-mar"), ("2025-11-12 11:00", 1.0, "preamar"),
    ("2025-11-12 16:40", 0.4, "baixa-mar"), ("2025-11-12 22:30", 1.1, "preamar"),
]

PONTOS = [
    ("barra", 0, "saída do rio para o mar aberto"),
    ("berço 2", 2300, "onde os barcos grandes atracam e descarregam"),
    ("rampa 3", 2600, "rampa de concreto, com cabos de amarração na água"),
    ("trapiche velho", 2720, "plataforma de madeira atrás da câmara fria, sem uso e sem luz"),
    ("portaria", 2500, "entrada de pessoas e de carros, na rua"),
    ("estacionamento", 2480, "pátio de carros e motos, ao lado da portaria"),
]

COMBUSTIVEL = [
    ("2025-11-03 05:20", "Netuno", 3800, "bomba 1"),
    ("2025-11-05 17:40", "Rainha do Mar", 3200, "bomba 1"),
    ("2025-11-07 06:10", "Mar Aberto", 2600, "bomba 2"),
    ("2025-11-08 23:20", "Boa Esperança", 2500, "bomba 2"),
    ("2025-11-09 16:50", "Pérola Negra", 3400, "bomba 1"),
    ("2025-11-11 22:40", "Novo Horizonte", 2400, "bomba 2"),
    ("2025-11-12 05:30", "São Jorge", 1800, "bomba 1"),
    ("2025-11-12 18:10", "Catarina", 1700, "bomba 1"),
]

MANUTENCAO = [
    ("2025-08-19", "5111", "Vitória Régia", "troca de antena, mesmo aparelho"),
    ("2025-09-02", "6203", "São Jorge", "reinstalação depois de pintura do passadiço"),
    ("2025-10-07", "4412", "Guarapari", "aparelho retirado do Novo Horizonte e instalado aqui"),
    ("2025-10-07", "7781", "Novo Horizonte", "aparelho retirado do Guarapari e instalado aqui"),
    ("2025-10-23", "7010", "Netuno", "troca de bateria, mesmo aparelho"),
    ("2025-11-04", "4418", "Mar Aberto", "teste de transmissão, mesmo aparelho"),
]

DEPOIMENTOS = [
    ("Jandir Possamai", "vigia da noite",
     "Fiz a ronda à meia-noite e não vi ninguém no cais. Às 5h40 vi a jaqueta boiando "
     "na rampa 3 e chamei a polícia. A moto do Nivaldo ainda estava no pátio de manhã, "
     "no mesmo lugar de sempre. A polícia tirou a carteira do bolso dele, com cento e "
     "oitenta reais dentro, e o relógio estava no pulso."),
    ("Sílvia Tomazzoni", "gerente de produção",
     "O cais é molhado e tem limo. Já pedi corrimão na rampa 3 três vezes. O Nivaldo "
     "trabalhava com a gente há vinte e dois anos e conhecia cada pedra daquele chão."),
    ("Ivo Haas", "encarregado da câmara fria",
     "Saí às dez da noite e fui para casa. Quem fica na câmara depois disso é o pessoal "
     "do turno da noite. Meu crachá vive em cima da mesa da balança, qualquer um pega."),
    ("Dorival Küster", "mestre do Novo Horizonte",
     "Naquela noite eu estava no mar, a trinta e oito milhas. Pode conferir no rastreador. "
     "Briguei com o Nivaldo, sim, por causa de peso, e briguei na cara dele, no rádio, "
     "na frente de todo mundo."),
    ("Marlene Cardoso", "etiquetagem",
     "Eu não acuso ninguém. Só sei que em outubro a gente imprimiu etiqueta de setembro, "
     "e que caixa de peixe não envelhece para trás."),
    ("Edite Fronza", "balança",
     "A balança foi aferida em 10 de setembro e está no prazo. O desconto de gelo não sai "
     "da balança, sai da planilha que a produção manda."),
    ("Maristela Brum", "viúva",
     "Ele andava com um caderno de capa azul no bolso do peito. Anotava peso de barco, "
     "dizia que era conta de pescador. O caderno não voltou para casa."),
    ("Zenaide Coelho", "mestra do Flor de Maio",
     "Desde setembro a gente entrega o mesmo peixe e recebe menos. Perguntei por que e "
     "me disseram que era o gelo. Meu barco não tem rastreador, tem catorze metros."),
]


# ----------------------------------------------------------------- banco ----

def main():
    if os.path.exists(BANCO):
        os.remove(BANCO)
    con = sqlite3.connect(BANCO)
    c = con.cursor()

    c.execute("""CREATE TABLE embarcacoes (embarcacao TEXT, dono TEXT, mestre TEXT,
                 comprimento_m REAL, arqueacao_ab INTEGER, rastreador TEXT)""")
    c.executemany("INSERT INTO embarcacoes VALUES (?,?,?,?,?,?)", BARCOS)

    c.execute("""CREATE TABLE descargas (descarga TEXT, embarcacao TEXT, chegada_local TEXT,
                 inicio_local TEXT, fim_local TEXT, especie_declarada TEXT,
                 peso_bruto_kg INTEGER, gelo_declarado_kg INTEGER, conferente TEXT)""")
    descargas, pagamentos = monta_descargas()
    c.executemany("INSERT INTO descargas VALUES (?,?,?,?,?,?,?,?,?)", descargas)

    c.execute("""CREATE TABLE pagamentos (descarga TEXT, peso_pago_kg INTEGER,
                 preco_kg REAL, valor_reais REAL)""")
    c.executemany("INSERT INTO pagamentos VALUES (?,?,?,?)", pagamentos)

    c.execute("""CREATE TABLE posicoes (rastreador TEXT, hora_local TEXT,
                 latitude REAL, longitude REAL)""")
    c.executemany("INSERT INTO posicoes VALUES (?,?,?,?)", monta_posicoes())

    c.execute("""CREATE TABLE manutencao_rastreador (data TEXT, rastreador TEXT,
                 embarcacao TEXT, servico TEXT)""")
    c.executemany("INSERT INTO manutencao_rastreador VALUES (?,?,?,?)", MANUTENCAO)

    c.execute("""CREATE TABLE combustivel (data_hora_local TEXT, embarcacao TEXT,
                 litros INTEGER, bomba TEXT)""")
    c.executemany("INSERT INTO combustivel VALUES (?,?,?,?)", COMBUSTIVEL)

    lotes, estoque, ajustes = monta_estoque(descargas)
    c.execute("""CREATE TABLE lotes (lote TEXT, data_producao TEXT, especie TEXT,
                 caixas_iniciais INTEGER)""")
    c.executemany("INSERT INTO lotes VALUES (?,?,?,?)", lotes)
    c.execute("""CREATE TABLE estoque (data TEXT, camara TEXT, lote TEXT, especie TEXT,
                 caixas INTEGER, kg INTEGER, operacao TEXT, documento TEXT)""")
    c.executemany("INSERT INTO estoque VALUES (?,?,?,?,?,?,?,?)", estoque)

    c.execute("""CREATE TABLE producao (dia TEXT, linha TEXT, especie TEXT,
                 horas REAL, toneladas REAL)""")
    c.executemany("INSERT INTO producao VALUES (?,?,?,?,?)", monta_producao())

    c.execute("""CREATE TABLE cracha (data_hora_local TEXT, pessoa TEXT, leitor TEXT,
                 sentido TEXT)""")
    c.executemany("INSERT INTO cracha VALUES (?,?,?,?)", monta_cracha())

    c.execute("""CREATE TABLE etiquetas (data_hora_local TEXT, lote TEXT, caixas INTEGER,
                 usuario TEXT)""")
    c.executemany("INSERT INTO etiquetas VALUES (?,?,?,?)", monta_etiquetas(lotes, ajustes))

    c.execute("CREATE TABLE mare (data_hora_local TEXT, altura_m REAL, tipo TEXT)")
    c.executemany("INSERT INTO mare VALUES (?,?,?)", MARE)

    c.execute("CREATE TABLE pontos (ponto TEXT, metros_da_barra INTEGER, descricao TEXT)")
    c.executemany("INSERT INTO pontos VALUES (?,?,?)", PONTOS)

    c.execute("CREATE TABLE pessoas (nome TEXT, funcao TEXT, turno TEXT, cracha TEXT)")
    c.executemany("INSERT INTO pessoas VALUES (?,?,?,?)", PESSOAS)

    c.execute("CREATE TABLE depoimentos (pessoa TEXT, papel TEXT, depoimento TEXT)")
    c.executemany("INSERT INTO depoimentos VALUES (?,?,?)", DEPOIMENTOS)

    con.commit()

    tabelas = [t for (t,) in c.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    for nome in tabelas:
        n = c.execute(f"SELECT count(*) FROM {nome}").fetchone()[0]
        print(f"{nome:24s} {n:6d}")
    con.close()
    print("Banco pronto:", BANCO)


if __name__ == "__main__":
    main()
