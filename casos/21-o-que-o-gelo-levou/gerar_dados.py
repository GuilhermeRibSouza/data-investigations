"""Gera o banco do Caso 21. Tudo aqui é ficção: pessoas, empresa e barcos foram inventados.

Todas as tabelas nascem da mesma linha do tempo. A ordem é sempre esta:

    descargas -> posições, combustível, crachá do conferente
    descargas -> peixe de verdade -> produção, lotes, estoque -> etiquetas

Assim um registro nunca desmente o outro por acidente: o que não bate é o que o
caso esconde. Depois de gerar, rode o verificar.py, que tenta derrubar o gabarito.
"""

import math
import os
import random
import sqlite3
from datetime import date, datetime, timedelta

AQUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(AQUI, "caso21.db")
R = random.Random(21112025)      # pesos, espécies e gelo
S = random.Random(12112025)      # horários, crachás, rotas, produção e vendas

INICIO = date(2025, 8, 1)
FIM = date(2025, 11, 11)           # o último dia com descarga
ULTIMO = date(2025, 11, 12)        # o último dia dos registros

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

TURNOS = {"manhã": (7, 15), "tarde": (15, 23), "noite": (23, 7)}

# Quem tem crachá liberado em cada câmara (a gerente tem, mas não entra).
CAMARA_2 = {"Ivo Haas", "Doralice Mendes", "Everaldo Rocha"}

# ------------------------------------------------------------ embarcações ---
# (nome, dono, mestre, comprimento_m, arqueação_bruta, rastreador no cadastro)
BARCOS = [
    ("Novo Horizonte", "Dorival Küster", "Dorival Küster", 24.0, 98, "4412"),
    ("Guarapari", "Dorival Küster", "Elpídio Küster", 23.4, 94, "7781"),
    ("Mar Aberto", "Pesca Marujo Ltda", "Osni Pereira", 22.1, 86, "4418"),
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
ULTIMO_DESEMBARQUE = date(2025, 10, 3)   # a norma ainda tolera desembarque até aqui
TROCA = date(2025, 10, 7)         # os rastreadores 4412 e 7781 trocam de casco


def hora(d, h, m):
    return datetime(d.year, d.month, d.day, h, m)


def txt(dt):
    return dt.strftime("%Y-%m-%d %H:%M")


def dia_util(d):
    """A linha, a etiquetagem e a expedição não trabalham no domingo."""
    return d + timedelta(days=1) if d.weekday() == 6 else d


# ------------------------------------------------------------- descargas ----

def monta_descargas():
    """Sorteia as viagens (barco, dia, espécie, peso e gelo) e depois marca os horários.

    Há um berço de descarga só, então dois barcos nunca descarregam ao mesmo tempo.
    """
    viagens = []
    for barco, dono, mestre, comp, ab, rast in BARCOS:
        dia = INICIO + timedelta(days=R.randint(0, 5))
        while dia <= FIM:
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
            espera = R.randint(20, 70)
            # A balança pesa de 150 a 250 quilos por minuto, mais dez minutos de preparo.
            duracao = 10 + round(bruto / (150 + (R.randint(70, 180) - 70) / 1.1))
            fim = chegada + timedelta(minutes=espera + duracao)
            # A noite de 11 para 12 é do Novo Horizonte: ninguém mais descarrega.
            if (datetime(2025, 11, 11, 21, 0) <= chegada <= datetime(2025, 11, 12, 5, 0)
                    or datetime(2025, 11, 11, 21, 0) <= fim <= datetime(2025, 11, 12, 5, 0)):
                chegada -= timedelta(days=1)
            viagens.append({"barco": barco, "quer": chegada, "espera": espera,
                            "duracao": duracao, "especie": especie, "bruto": bruto,
                            "gelo": gelo, "esquema": no_esquema, "fixa": False})
            dia += timedelta(days=R.randint(4, 9))

    # A noite do caso: o Novo Horizonte atraca no berço 2 e descarrega 19,2 t de "mistura".
    viagens.append({"barco": "Novo Horizonte", "quer": datetime(2025, 11, 11, 22, 10),
                    "espera": 55, "duracao": 95, "especie": "mistura", "bruto": 19200,
                    "gelo": 5050, "esquema": True, "fixa": True})

    for v in viagens:
        if not v["esquema"] or v["fixa"]:
            continue
        d = max(v["quer"].date(), ULTIMO_DESEMBARQUE + timedelta(days=1))
        if d == FIM:                          # o Mar Aberto do dia 11 chega cedo
            v["fixa"] = True
        elif d == TROCA:                      # os dois barcos precisam estar no cais
            v["quer"] = hora(d, 1, 0)
        else:                                 # carga de defeso prefere a madrugada
            v["quer"] = hora(d, S.choice([0, 1, 2, 22, 23]), S.choice([0, 10, 20, 30, 40, 50]))

    ocupado = []

    def livre(ini, fim):
        folga = timedelta(minutes=20)
        return all(fim + folga <= a or ini >= b + folga for a, b in ocupado)

    def marca(v, chegada):
        v["chegada"] = chegada
        v["inicio"] = chegada + timedelta(minutes=v["espera"])
        v["fim"] = v["inicio"] + timedelta(minutes=v["duracao"])
        ocupado.append((v["chegada"], v["fim"]))

    ocupado.append((datetime(2025, 11, 11, 21, 0), datetime(2025, 11, 11, 22, 9)))
    for v in sorted(viagens, key=lambda v: (not v["fixa"], not v["esquema"], v["quer"])):
        if v["fixa"]:
            marca(v, v["quer"])
            continue
        d = v["quer"].date()
        opcoes = [hora(d, m // 60, m % 60) for m in range(0, 1440, 10)]
        total = timedelta(minutes=v["espera"] + v["duracao"])
        opcoes = [t for t in opcoes if livre(t, t + total)]
        marca(v, min(opcoes, key=lambda t: abs(t - v["quer"])))

    viagens.sort(key=lambda v: v["chegada"])
    descargas, pagamentos = [], []
    for n, v in enumerate(viagens, 1):
        v["id"] = f"D{n:04d}"
        h = v["inicio"].hour
        v["conferente"] = ("Rubens Scheidt" if 7 <= h < 15 else
                           "Clóvis Mafra" if 15 <= h < 23 else "Nivaldo Brum")
        descargas.append((v["id"], v["barco"], txt(v["chegada"]), txt(v["inicio"]),
                          txt(v["fim"]), v["especie"], v["bruto"], v["gelo"], v["conferente"]))
        liquido, preco = v["bruto"] - v["gelo"], PRECO[v["especie"]]
        pagamentos.append((v["id"], liquido, preco, round(liquido * preco, 2)))
        # O peixe que existe de verdade. Antes da virada o gelo declarado é o gelo
        # real; depois dela o gelo real continua o mesmo, e só o papel muda.
        gelo_real = (v["gelo"] / v["bruto"] if v["chegada"].date() < VIRADA_GELO
                     else S.uniform(0.070, 0.102))
        v["peixe"] = v["bruto"] * (1 - gelo_real) * S.uniform(0.988, 0.998)
    return viagens, descargas, pagamentos


# -------------------------------------------------------------- posições ----

PIER = (-26.9062, -48.6531)          # berço 2, dentro do rio
FUNDEIO = (-26.9040, -48.6615)       # onde o barco espera depois de descarregar
BARRA = (-26.9005, -48.6290)
MILHA = 1.852


def km_entre(a, b):
    dy = (b[0] - a[0]) * 111.0
    dx = (b[1] - a[1]) * 111.0 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def desloca(p, km, rumo):
    """Anda km a partir de p. Rumo em radianos: 0 é norte, pi/2 é leste."""
    lat = p[0] + km * math.cos(rumo) / 111.0
    return lat, p[1] + km * math.sin(rumo) / (111.0 * math.cos(math.radians(lat)))


def no_caminho(pontos, km):
    """Posição depois de andar km por uma linha de pontos."""
    for a, b in zip(pontos, pontos[1:]):
        trecho = km_entre(a, b)
        if km <= trecho:
            f = km / trecho if trecho else 0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        km -= trecho
    return pontos[-1]


def monta_posicoes(viagens):
    """PREPS: uma posição por hora, de 1 a 12 de novembro.

    A rota sai das descargas: o barco está no berço enquanto descarrega, espera no
    fundeadouro, vai para o mar a 7 ou 8 nós, pesca a 2 ou 4 e volta a tempo da
    descarga seguinte. O aparelho acompanha o casco em que está instalado.
    """
    linhas = []
    comeco, final = datetime(2025, 11, 1), datetime(2025, 11, 12, 23)
    for barco, _dono, _mestre, _comp, _ab, cadastro in BARCOS:
        if not cadastro:
            continue
        aparelho = {"Novo Horizonte": "7781", "Guarapari": "4412"}.get(barco, cadastro)
        minhas = [v for v in viagens if v["barco"] == barco]
        for v, prox in zip(minhas, minhas[1:] + [None]):
            volta = prox["chegada"] if prox else None
            if volta and volta < comeco:
                continue
            caso = v["fim"] == datetime(2025, 11, 12, 0, 40)
            if caso:                                     # descarregou e sumiu
                sai_berco = saida = datetime(2025, 11, 12, 1, 10)
            else:
                sai_berco = v["fim"] + timedelta(minutes=15)
                espera = 4 if barco == "Guarapari" else S.uniform(6, 20)
                saida = v["fim"] + timedelta(hours=espera)
                if volta:
                    saida = min(saida, volta - timedelta(hours=48))
            milhas = 38 if barco == "Guarapari" else S.uniform(22, 52)
            rumo = math.radians(97 if barco == "Guarapari" else S.uniform(70, 112))
            pesqueiro = desloca(PIER, milhas * MILHA, rumo)
            ida = [FUNDEIO if not caso else PIER, PIER, BARRA, pesqueiro]
            km_ida = sum(km_entre(a, b) for a, b in zip(ida, ida[1:]))
            vel = S.uniform(7.3, 8.2) * MILHA
            t = v["chegada"].replace(minute=0)
            if t < v["chegada"]:
                t += timedelta(hours=1)
            p, prumo, retorno = pesqueiro, S.uniform(0, 6.28), None
            while t <= final and (volta is None or t < volta):
                if t <= sai_berco:
                    q = (PIER[0] + S.uniform(-.0003, .0003), PIER[1] + S.uniform(-.0003, .0003))
                elif t <= saida:
                    q = (FUNDEIO[0] + S.uniform(-.0006, .0006),
                         FUNDEIO[1] + S.uniform(-.0006, .0006))
                elif (t - saida).total_seconds() / 3600 * vel < km_ida:
                    q = no_caminho(ida, (t - saida).total_seconds() / 3600 * vel)
                    p = q
                else:
                    if retorno is None and volta:
                        falta = (volta - t).total_seconds() / 3600
                        rota = [p, BARRA, PIER]
                        km_volta = sum(km_entre(a, b) for a, b in zip(rota, rota[1:]))
                        if (falta - 1) * 8.0 * MILHA <= km_volta:
                            retorno = (t, rota, km_volta / falta)
                    if retorno:
                        t0, rota, v_volta = retorno
                        q = no_caminho(rota, (t - t0).total_seconds() / 3600 * v_volta)
                    else:
                        prumo += S.uniform(-0.9, 0.9)
                        if km_entre(p, pesqueiro) > 2.5 * MILHA:      # não larga o cardume
                            dy = pesqueiro[0] - p[0]
                            dx = (pesqueiro[1] - p[1]) * math.cos(math.radians(p[0]))
                            prumo = math.atan2(dx, dy) + S.uniform(-0.4, 0.4)
                        p = desloca(p, S.uniform(2.0, 4.4) * MILHA, prumo)
                        q = p
                if t >= comeco:
                    linhas.append((aparelho, txt(t), round(q[0], 4), round(q[1], 4)))
                t += timedelta(hours=1)
    linhas.sort(key=lambda r: (r[1], r[0]))
    return linhas


# ------------------------------------------------ produção, lotes, estoque --

SIGLA = {"sardinha-verdadeira": "SV", "corvina": "CV", "pescada-olhuda": "PO",
         "anchova": "AN", "cavalinha": "CA", "mistura": "MX"}


def congela(fim):
    """O dia em que a carga vira caixa: no mesmo dia se ela chegou até as oito."""
    d = fim.date() if fim.hour < 8 else fim.date() + timedelta(days=1)
    return dia_util(d)


def monta_fabrica(viagens):
    """Tudo o que entra na fábrica sai das descargas, espécie por espécie.

    Carga comum: passa pela linha, vira lote do dia e entra no estoque.
    Carga do esquema: não passa pela linha no papel. Vira caixa de sardinha dentro
    de um lote de setembro.
    """
    por_lote = {}
    for v in viagens:
        if not v["esquema"]:
            por_lote.setdefault((congela(v["fim"]), v["especie"]), []).append(v)

    lotes, producao, estoque, tiragens = [], [], [], []
    ocupada = {}                              # horas de cada linha em cada dia
    for (dia, especie), cargas in sorted(por_lote.items()):
        kg = sum(v["peixe"] for v in cargas)
        caixas = int(kg // 20)
        lote = f"{SIGLA[especie]}-{dia:%m%d}"
        lotes.append((lote, dia.isoformat(), especie, caixas))
        toneladas = round(kg / 1000, 2)
        # Vai para a linha mais livre. A linha roda das 7h às 23h, no máximo.
        linha = min(("linha 1", "linha 2"), key=lambda n: ocupada.get((dia, n), 0))
        horas = round(toneladas / S.uniform(2.4, 3.1), 1)
        ocupada[dia, linha] = ocupada.get((dia, linha), 0) + horas
        producao.append((dia.isoformat(), linha, especie, horas, toneladas))
        estoque.append([dia, lote, especie, caixas, "entrada"])
        cedo = 14 if any(v["fim"].date() == dia for v in cargas) else 8
        tiragens.append((dia, lote, caixas, cedo))
        # Venda aos poucos. A sardinha sai mais devagar: é estoque para o defeso.
        lento = especie == "sardinha-verdadeira"
        d, restam = dia, caixas
        for _ in range(S.randint(1, 3)):
            d = dia_util(d + timedelta(days=S.randint(8, 24) if lento else S.randint(3, 14)))
            sai = min(restam, int(caixas * S.uniform(0.22, 0.40)))
            if d > ULTIMO or sai < 10:
                break
            estoque.append([d, lote, especie, -sai, "saída de venda"])
            restam -= sai

    # O esquema: os quatro últimos lotes de sardinha de setembro servem de esconderijo.
    sardinha = [l for l in lotes if l[2] == "sardinha-verdadeira" and l[1] < "2025-10-01"]
    escolhidos = [l[0] for l in sorted(sardinha, key=lambda l: l[1])[-4:]]
    i = 0
    for v in viagens:
        if not v["esquema"]:
            continue
        caixas = int(v["peixe"] // 20)
        if v["chegada"].date() == FIM and v["barco"] == "Mar Aberto":
            # Congelada durante o dia 11. Ivo etiqueta 420 caixas à noite, longe da
            # equipe do dia; o resto sai na manhã seguinte, pela linha.
            partes = [(FIM, escolhidos[-1], 240, None), (ULTIMO, escolhidos[-1], 180, None),
                      (ULTIMO, escolhidos[-1], caixas - 420, 8)]
        elif v["chegada"].date() == FIM:
            partes = [(ULTIMO, escolhidos[0], caixas, 13)]
        else:
            entrada = min(dia_util(congela(v["fim"]) + timedelta(days=S.randint(1, 2))), ULTIMO)
            partes = [(entrada, escolhidos[i % 4], caixas, 8)]
            i += 1
        for entrada, lote, cx, cedo in partes:
            estoque.append([entrada, lote, "sardinha-verdadeira", cx, "entrada"])
            tiragens.append((entrada, lote, cx, cedo))
            if entrada == ULTIMO:
                continue
            # Esse peixe é vendido logo, antes que chame atenção na contagem.
            saida = dia_util(entrada + timedelta(days=S.randint(5, 14)))
            if saida <= ULTIMO:
                estoque.append([saida, lote, "sardinha-verdadeira",
                                -int(cx * S.uniform(0.62, 0.88)), "saída de venda"])

    # Documentos numerados na ordem em que foram emitidos.
    estoque.sort(key=lambda r: (r[0], r[4], r[1]))
    pr, nf, linhas = 5200, 4100, []
    for dia, lote, especie, caixas, operacao in estoque:
        if operacao == "entrada":
            pr += 1
            documento = f"PR-{pr}"
        else:
            nf += 1
            documento = f"NF-{nf}"
        camara = "câmara 2" if especie == "sardinha-verdadeira" else "câmara 1"
        linhas.append((dia.isoformat(), camara, lote, especie, caixas, caixas * 20,
                       operacao, documento))
    return lotes, producao, linhas, tiragens


# --------------------------------------------------------------- crachá -----

def monta_cracha(viagens):
    """De 1º de novembro à 0h até 12 de novembro às 23h59.

    Cada pessoa entra antes do turno e sai depois dele. O conferente só sai depois
    da última pesagem que começou, e trabalha no domingo se houver descarga.
    """
    ev = []
    d = date(2025, 10, 31)
    while d <= ULTIMO:
        for nome, funcao, turno, _ in PESSOAS:
            h0, h1 = TURNOS[turno]
            abre = hora(d, h0, 0)
            fecha = abre + timedelta(hours=8)
            minhas = [v for v in viagens if v["conferente"] == nome and abre <= v["inicio"] < fecha]
            if d.weekday() == 6 and funcao not in ("vigia", "câmara fria") and not minhas:
                continue
            if nome == "Nivaldo Brum" and d >= FIM:
                continue
            if nome == "Ivo Haas" and d == FIM:
                continue
            ent = abre - timedelta(minutes=S.randint(2, 22))
            sai = fecha + timedelta(minutes=S.randint(1, 32))
            for v in minhas:
                sai = max(sai, v["fim"] + timedelta(minutes=S.randint(6, 20)))
            if nome == "Odete Girardi" and d == FIM:
                sai = datetime(2025, 11, 11, 23, 9)
            ev.append((txt(ent), nome, "portaria", "entrada"))
            ev.append((txt(sai), nome, "portaria", "saída"))

            if d == FIM and nome in ("Everaldo Rocha", "Jair Steiner"):
                continue                    # a noite do caso está escrita abaixo
            if funcao in ("câmara fria", "encarregado da câmara fria", "empilhadeira"):
                t = abre + timedelta(minutes=S.randint(20, 90))
                for _ in range(S.randint(2, 4)):
                    fica = S.randint(4, 25)
                    if t + timedelta(minutes=fica + 15) > fecha:
                        break
                    camara = S.choice(["câmara 1", "câmara 2"]) if nome in CAMARA_2 else "câmara 1"
                    ev.append((txt(t), nome, camara, "entrada"))
                    ev.append((txt(t + timedelta(minutes=fica)), nome, camara, "saída"))
                    t += timedelta(minutes=fica + S.randint(40, 150))
            if funcao == "expedição":
                t = abre + timedelta(minutes=S.randint(30, 120))
                for _ in range(S.randint(1, 3)):
                    fica = S.randint(5, 40)
                    ev.append((txt(t), nome, "expedição", "entrada"))
                    ev.append((txt(t + timedelta(minutes=fica)), nome, "expedição", "saída"))
                    t += timedelta(minutes=fica + S.randint(30, 100))
        d += timedelta(days=1)

    # A noite de 11 para 12 de novembro.
    ev += [
        ("2025-11-11 14:52", "Ivo Haas", "portaria", "entrada"),
        ("2025-11-11 16:20", "Ivo Haas", "câmara 2", "entrada"),
        ("2025-11-11 16:41", "Ivo Haas", "câmara 2", "saída"),
        ("2025-11-11 19:12", "Ivo Haas", "câmara 1", "entrada"),
        ("2025-11-11 19:30", "Ivo Haas", "câmara 1", "saída"),
        ("2025-11-11 22:05", "Ivo Haas", "portaria", "saída"),
        ("2025-11-11 22:47", "Nivaldo Brum", "portaria", "entrada"),
        ("2025-11-12 00:14", "Nivaldo Brum", "portaria", "saída"),
        ("2025-11-12 00:31", "Ivo Haas", "portaria", "saída"),
        ("2025-11-11 23:36", "Ivo Haas", "câmara 2", "entrada"),
        ("2025-11-11 23:49", "Ivo Haas", "câmara 2", "saída"),
        ("2025-11-12 00:19", "Ivo Haas", "câmara 2", "entrada"),
        ("2025-11-12 00:27", "Ivo Haas", "câmara 2", "saída"),
        ("2025-11-11 23:21", "Everaldo Rocha", "câmara 1", "entrada"),
        ("2025-11-11 23:52", "Everaldo Rocha", "câmara 1", "saída"),
        ("2025-11-12 00:34", "Everaldo Rocha", "câmara 1", "entrada"),
        ("2025-11-12 00:59", "Everaldo Rocha", "câmara 1", "saída"),
        ("2025-11-12 03:10", "Everaldo Rocha", "câmara 1", "entrada"),
        ("2025-11-12 03:28", "Everaldo Rocha", "câmara 1", "saída"),
        ("2025-11-11 23:26", "Jair Steiner", "câmara 1", "entrada"),
        ("2025-11-11 23:44", "Jair Steiner", "câmara 1", "saída"),
        ("2025-11-12 00:02", "Jair Steiner", "câmara 1", "entrada"),
        ("2025-11-12 00:25", "Jair Steiner", "câmara 1", "saída"),
        ("2025-11-12 04:05", "Jair Steiner", "câmara 1", "entrada"),
        ("2025-11-12 04:21", "Jair Steiner", "câmara 1", "saída"),
    ]
    # Na portaria o recorte pode cortar um turno ao meio; numa sala, não.
    def no_recorte(t):
        return "2025-11-01 00:00" <= t <= "2025-11-12 23:59"

    salas = [e for e in ev if e[2] != "portaria"]
    inteiras = [e for a, b in zip(salas[::2], salas[1::2])
                if no_recorte(a[0]) and no_recorte(b[0]) for e in (a, b)]
    return sorted([e for e in ev if e[2] == "portaria" and no_recorte(e[0])] + inteiras)


# ------------------------------------------------------------- etiquetas ----

def monta_etiquetas(tiragens):
    """Uma etiqueta por caixa, no dia em que a caixa entra no estoque.

    Quem imprime é quem está no turno: Marlene e Neuza de manhã, Odete à tarde.
    """
    linhas = []
    for dia, lote, caixas, cedo in tiragens:
        if cedo is None:
            quando = "2025-11-11 23:58" if dia == FIM else "2025-11-12 00:06"
            linhas.append((quando, lote, caixas, "Ivo Haas"))
            continue
        partes, restam = [], caixas
        while restam > 0:
            sai = min(restam, S.randint(240, 760))
            if restam - sai < 60:
                sai = restam
            partes.append(sai)
            restam -= sai
        horas = sorted(S.sample([(h, m) for h in range(cedo, 22) for m in (5, 15, 25, 35, 45, 55)],
                                len(partes)))
        for sai, (h, m) in zip(partes, horas):
            quem = S.choice(["Marlene Cardoso", "Neuza Bitencourt"]) if h < 15 else "Odete Girardi"
            linhas.append((txt(hora(dia, h, m)), lote, sai, quem))
    return sorted(linhas)


# ----------------------------------------------------------- estoque/lotes --


# ----------------------------------------------------- maré, pontos, etc. ---

MARE = [
    ("2025-11-10 04:10", 0.4, "baixa-mar"), ("2025-11-10 10:20", 1.0, "preamar"),
    ("2025-11-10 16:30", 0.4, "baixa-mar"), ("2025-11-10 22:30", 1.1, "preamar"),
    ("2025-11-11 05:00", 0.3, "baixa-mar"), ("2025-11-11 11:10", 1.0, "preamar"),
    ("2025-11-11 17:20", 0.4, "baixa-mar"), ("2025-11-11 23:20", 1.1, "preamar"),
    ("2025-11-12 05:50", 0.3, "baixa-mar"), ("2025-11-12 12:00", 1.0, "preamar"),
    ("2025-11-12 18:10", 0.4, "baixa-mar"), ("2025-11-13 00:10", 1.1, "preamar"),
]

PONTOS = [
    ("barra", 0, "saída do rio para o mar aberto"),
    ("berço 2", 2300, "o único berço de descarga, com o portão do cais ao lado"),
    ("estacionamento", 2350, "pátio de carros e motos, ao lado da portaria"),
    ("portaria", 2360, "entrada de pessoas e de carros, na rua, com a guarita do vigia"),
    ("rampa 3", 2390, "rampa pública no fim da rua, do lado de fora do muro, com cabos na água"),
    ("porta das câmaras", 2400, "de frente para o cais, com uma lâmpada em cima"),
    ("trapiche velho", 2420, "plataforma de madeira atrás das câmaras, sem uso e sem luz"),
    ("fundeadouro", 3200, "onde os barcos esperam ancorados depois de descarregar"),
]

def monta_combustivel(viagens):
    """O barco abastece no berço, entre a atracação e o começo da descarga."""
    linhas = [("2025-11-11 22:40", "Novo Horizonte", 2400, "bomba 2")]
    litros = iter([3800, 3200, 2600, 2500, 3400, 1800, 1700])
    vistos = {"Novo Horizonte"}
    for v in viagens:
        if (v["chegada"].date() < date(2025, 11, 1) or v["barco"] in vistos
                or v["espera"] < 30 or v["barco"] in ("Flor de Maio", "Dois Irmãos")):
            continue
        n = next(litros, None)
        if n is None:
            break
        vistos.add(v["barco"])
        t = v["chegada"] + timedelta(minutes=S.randrange(10, v["espera"] - 9, 5))
        linhas.append((txt(t), v["barco"], n, S.choice(["bomba 1", "bomba 2"])))
    return sorted(linhas)


def monta_manutencao(viagens):
    """Serviço em aparelho só acontece com o barco no cais."""
    def visita(barco, depois):
        return next(v for v in viagens if v["barco"] == barco
                    and v["chegada"].date().isoformat() >= depois)["fim"].date().isoformat()
    return [
        (visita("Vitória Régia", "2025-08-18"), "Vitória Régia", "troca de antena"),
        (visita("São Jorge", "2025-09-02"), "São Jorge",
         "aparelho retirado para pintura do passadiço e reinstalado"),
        # Os dois barcos do Dorival no mesmo dia: foi aqui que os aparelhos trocaram de
        # casco. O registro não diz isso; quem diz são as posições.
        (TROCA.isoformat(), "Guarapari", "aparelho retirado para revisão e reinstalado"),
        (TROCA.isoformat(), "Novo Horizonte", "aparelho retirado para revisão e reinstalado"),
        (visita("Netuno", "2025-10-20"), "Netuno", "troca de bateria"),
        (visita("Mar Aberto", "2025-11-01"), "Mar Aberto", "teste de transmissão"),
    ]


DEPOIMENTOS = [
    ("Jandir Possamai", "vigia da noite",
     "À meia-noite eu deixo a guarita e faço a ronda por dentro, uns quarenta minutos, toda "
     "noite. No cais tinha barco descarregando, então não desci. Às 5h40, da guarita, vi a "
     "jaqueta boiando na rampa 3 e chamei a polícia. A moto do Nivaldo continuava no pátio, "
     "no lugar de sempre. A polícia tirou a carteira do bolso dele, com cento e oitenta "
     "reais dentro, e o relógio estava no pulso."),
    ("Sílvia Tomazzoni", "gerente de produção",
     "Ali é molhado e tem limo. Já pedi à prefeitura um corrimão na rampa 3, três vezes. O Nivaldo "
     "trabalhava com a gente há vinte e dois anos e conhecia cada pedra daquele chão."),
    ("Ivo Haas", "encarregado da câmara fria",
     "Saí às dez da noite e fui para casa. Quem fica na câmara depois disso é o pessoal "
     "do turno da noite. Meu crachá vive em cima da mesa da balança, qualquer um pega."),
    ("Dorival Küster", "mestre do Novo Horizonte",
     "Naquela noite eu estava no mar, a trinta e oito milhas. Pode conferir no rastreador. "
     "Briguei com o Nivaldo, sim, por causa de peso, e briguei na cara dele, no rádio, "
     "na frente de todo mundo."),
    ("Marlene Cardoso", "etiquetagem",
     "Eu não acuso ninguém. Só digo uma coisa, e podem anotar: caixa de peixe "
     "não envelhece para trás."),
    ("Edite Fronza", "balança",
     "A balança foi aferida em 10 de setembro e está no prazo. Ela pesa o que põem em cima "
     "dela. O que descontam depois não é comigo."),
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
    viagens, descargas, pagamentos = monta_descargas()
    c.executemany("INSERT INTO descargas VALUES (?,?,?,?,?,?,?,?,?)", descargas)

    c.execute("""CREATE TABLE pagamentos (descarga TEXT, peso_pago_kg INTEGER,
                 preco_kg REAL, valor_reais REAL)""")
    c.executemany("INSERT INTO pagamentos VALUES (?,?,?,?)", pagamentos)

    c.execute("""CREATE TABLE posicoes (rastreador TEXT, hora_local TEXT,
                 latitude REAL, longitude REAL)""")
    c.executemany("INSERT INTO posicoes VALUES (?,?,?,?)", monta_posicoes(viagens))

    c.execute("""CREATE TABLE manutencao_rastreador (data TEXT, embarcacao TEXT,
                 servico TEXT)""")
    c.executemany("INSERT INTO manutencao_rastreador VALUES (?,?,?)", monta_manutencao(viagens))

    c.execute("""CREATE TABLE combustivel (data_hora_local TEXT, embarcacao TEXT,
                 litros INTEGER, bomba TEXT)""")
    c.executemany("INSERT INTO combustivel VALUES (?,?,?,?)", monta_combustivel(viagens))

    lotes, producao, estoque, tiragens = monta_fabrica(viagens)
    c.execute("""CREATE TABLE lotes (lote TEXT, data_producao TEXT, especie TEXT,
                 caixas_iniciais INTEGER)""")
    c.executemany("INSERT INTO lotes VALUES (?,?,?,?)", lotes)
    c.execute("""CREATE TABLE estoque (data TEXT, camara TEXT, lote TEXT, especie TEXT,
                 caixas INTEGER, kg INTEGER, operacao TEXT, documento TEXT)""")
    c.executemany("INSERT INTO estoque VALUES (?,?,?,?,?,?,?,?)", estoque)

    c.execute("""CREATE TABLE producao (dia TEXT, linha TEXT, especie TEXT,
                 horas REAL, toneladas REAL)""")
    c.executemany("INSERT INTO producao VALUES (?,?,?,?,?)", producao)

    c.execute("""CREATE TABLE cracha (data_hora_local TEXT, pessoa TEXT, leitor TEXT,
                 sentido TEXT)""")
    c.executemany("INSERT INTO cracha VALUES (?,?,?,?)", monta_cracha(viagens))

    c.execute("""CREATE TABLE etiquetas (data_hora_local TEXT, lote TEXT, caixas INTEGER,
                 usuario TEXT)""")
    c.executemany("INSERT INTO etiquetas VALUES (?,?,?,?)", monta_etiquetas(tiragens))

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
