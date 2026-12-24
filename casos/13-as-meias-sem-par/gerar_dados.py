"""Gera os arquivos do Caso 13.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
INICIO, FIM = date(2025, 9, 1), date(2027, 2, 28)
MAQUINA_NOVA = date(2026, 9, 1)  # a L5 começa a funcionar
CHEGADA_DE_CALEB = date(2027, 1, 4)
PRIMEIRA_OFICINA = date(2026, 11, 5)  # a partir daqui, Opal passa na lavanderia às quintas
OFICINA_ADIADA = date(2027, 2, 11)  # nesta semana, a oficina foi na sexta
FECHADA = {date(2025, 11, 27), date(2025, 12, 25), date(2026, 1, 1),
           date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}
NEVASCAS = {date(2026, 1, 27), date(2026, 12, 9), date(2027, 1, 21)}
RECESSOS = [(date(2025, 12, 21), date(2026, 1, 2)), (date(2026, 12, 21), date(2027, 1, 2))]
# meias que somem a cada 100 lavagens, sem contar Opal: no frio, há mais meias
FRIO = {1: 2.7, 2: 2.6, 3: 2.2, 4: 1.6, 5: 1.3, 6: 1.0, 7: 1.0, 8: 1.0, 9: 1.4, 10: 1.6, 11: 2.0, 12: 2.5}
NEUTRAS = {"branca": 24, "preta": 20, "cinza": 11}
COLORIDAS = {"listrada": 14, "vermelha": 10, "verde": 8, "amarela": 6, "de bolinhas": 7}
SEMENTE = 1378  # uma sorte em que as comparações ficam claras

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
DIAS = ["1 seg", "2 ter", "3 qua", "4 qui", "5 sex", "6 sáb", "7 dom"]
ESTACOES = ["inverno", "primavera", "verão", "outono"]


def evento(dia):
    if dia in FECHADA:
        return "feriado"
    if dia in NEVASCAS:
        return "nevasca"
    if any(a <= dia <= b for a, b in RECESSOS):
        return "recesso escolar"
    if dia == OFICINA_ADIADA + timedelta(days=1):
        return "oficina na biblioteca"
    if dia.weekday() == 3 and dia >= PRIMEIRA_OFICINA and dia != OFICINA_ADIADA:
        return "oficina na biblioteca"
    if dia.weekday() == 1:
        return "noite de bingo"
    if dia.weekday() == 4 and dia.month in (11, 12, 1, 2, 3):
        return "jogo de hóquei"
    if dia.weekday() == 5 and 5 <= dia.month <= 10:
        return "feira de produtores"
    return "nenhum"


def atendente(dia):
    if dia.weekday() >= 4:
        return "Rosa"
    return "Caleb" if dia >= CHEGADA_DE_CALEB else "Dennis"


def gerar(rng):
    """Devolve o calendário, as lavagens, as meias que sumiram e as que Opal levou."""
    calendario, lavagens, meias, de_opal = [], [], [], Counter()
    todas = NEUTRAS | COLORIDAS
    dia = INICIO
    while dia <= FIM:
        temporada = "2025_26" if dia < date(2026, 9, 1) else "2026_27"
        calendario.append((dia, f"{dia.year}_{dia.month:02d}", f"{dia.month:02d}_{MESES[dia.month - 1]}", temporada,
                           DIAS[dia.weekday()], ESTACOES[dia.month % 12 // 3], evento(dia), atendente(dia)))
        if dia not in FECHADA:
            total = 0
            for maquina in ["L1", "L2", "L3", "L4"] + ["L5"] * (dia >= MAQUINA_NOVA):
                media = (14 if dia.weekday() >= 5 else 10) * (1.12 if dia.month in (12, 1, 2) else 1)
                quantidade = round(media + rng.uniform(-3, 3))
                lavagens.append((dia, maquina, quantidade))
                total += quantidade
            do_dia = [rng.choices(list(todas), list(todas.values()))[0]
                      for _ in range(total) if rng.random() < FRIO[dia.month] / 100]
            if evento(dia) == "oficina na biblioteca":
                levadas = rng.choices(list(COLORIDAS), list(COLORIDAS.values()), k=rng.randint(4, 8))
                de_opal.update(levadas)
                do_dia += levadas
            rng.shuffle(do_dia)
            meias += [(dia, cor, "neutra" if cor in NEUTRAS else "colorida") for cor in do_dia]
        dia += timedelta(days=1)
    return calendario, lavagens, meias, de_opal


def conferir(calendario, lavagens, meias, de_opal):
    """Garante que cada pista sustenta a solução e que Caleb pode ser inocentado."""
    info = {linha[0]: linha for linha in calendario}

    def conta(filtro, tipo=None):
        return sum(filtro(info[m[0]]) and tipo in (None, m[2]) for m in meias)

    def taxa(filtro, tipo=None):
        return 100 * conta(filtro, tipo) / sum(x[2] for x in lavagens if filtro(info[x[0]]))

    def nos_meses(*meses):
        return lambda c: c[1] in meses

    # A conta de Gus está certa: mais que o dobro. Mas o inverno anterior também subiu.
    agora, antes = conta(nos_meses("2027_01", "2027_02")), conta(nos_meses("2026_01", "2026_02"))
    assert 2.2 < agora / conta(nos_meses("2026_09", "2026_10")) < 3
    assert antes > 1.5 * conta(nos_meses("2025_09", "2025_10"))
    assert agora > 1.5 * antes

    # Até outubro, nada muda de um ano para o outro. De novembro em diante, muda.
    for mes in ("09", "10"):
        assert abs(taxa(nos_meses(f"2026_{mes}")) - taxa(nos_meses(f"2025_{mes}"))) < 0.25
    for ano, mes in ((2026, "11"), (2026, "12"), (2027, "01"), (2027, "02")):
        assert taxa(nos_meses(f"{ano}_{mes}")) - taxa(nos_meses(f"{ano - 1}_{mes}")) > 0.6

    # Só às quintas, e só nas coloridas.
    def frio(temporada, dias=DIAS):
        return lambda c: c[3] == temporada and c[2][:2] in ("11", "12", "01", "02") and c[4] in dias

    quinta, outros = ["4 qui"], [d for d in DIAS if d != "4 qui"]
    assert taxa(frio("2026_27", quinta), "colorida") > 4 * taxa(frio("2025_26", quinta), "colorida")
    assert abs(taxa(frio("2026_27", outros), "colorida") - taxa(frio("2025_26", outros), "colorida")) < 0.25
    assert abs(taxa(frio("2026_27"), "neutra") - taxa(frio("2025_26"), "neutra")) < 0.15
    por_dia = {d: conta(frio("2026_27", [d]), "colorida") for d in DIAS}
    assert por_dia["4 qui"] > 2.5 * max(v for d, v in por_dia.items() if d != "4 qui")

    # Sem oficina, a quinta é um dia comum. Com oficina na sexta, some na sexta.
    sem = [c[0] for c in calendario if frio("2026_27", quinta)(c) and c[6] not in ("oficina na biblioteca", "feriado")]
    coloridas = Counter(m[0] for m in meias if m[2] == "colorida")
    assert len(sem) == 4 and sum(coloridas[d] for d in sem) <= 3 and coloridas[date(2027, 1, 21)] == 0
    assert coloridas[OFICINA_ADIADA + timedelta(days=1)] >= 6 and coloridas[OFICINA_ADIADA] <= 1

    # Sem as oficinas, Caleb perde tantas meias quanto Dennis no inverno anterior.
    def de_segunda_a_quarta(mes_inicial):
        return lambda c: c[1] in mes_inicial and c[4] in DIAS[:3]

    assert abs(taxa(de_segunda_a_quarta(("2027_01", "2027_02"))) - taxa(de_segunda_a_quarta(("2026_01", "2026_02")))) < 0.3

    # A estimativa do aluno chega perto do programa.
    oficinas = [c[0] for c in calendario if c[6] == "oficina na biblioteca"]
    comuns = [c[0] for c in calendario if frio("2026_27")(c) and c[6] not in ("oficina na biblioteca", "feriado")]
    normal = sum(coloridas[d] for d in comuns) / len(comuns) * len(oficinas)
    assert abs(sum(coloridas[d] for d in oficinas) - normal - de_opal.total()) <= 3


def main():
    calendario, lavagens, meias, de_opal = gerar(random.Random(SEMENTE))
    conferir(calendario, lavagens, meias, de_opal)

    def gravar(nome, cabecalho, dados):
        with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, lineterminator="\n")
            escritor.writerow(cabecalho)
            escritor.writerows(dados)

    gravar("calendario.csv", ["data", "ano_mes", "mes", "temporada", "dia_semana", "estacao", "evento", "atendente"],
           calendario)
    gravar("lavagens.csv", ["data_lavagem", "maquina", "quantidade"], lavagens)
    gravar("meias.csv", ["meia", "data_sumico", "cor", "tipo"],
           [(f"S{n:04d}", *linha) for n, linha in enumerate(meias, 1)])

    papeis = {"listrada": "Lagartas da floresta, de meia listrada", "vermelha": "Raposas, de meia vermelha",
              "verde": "Sapos do coro, de meia verde", "amarela": "Pintinhos, de meia amarela",
              "de bolinhas": "Joaninhas, de meia de bolinhas"}
    elenco = "\n".join(f"- {papel}: {de_opal[cor]}" for cor, papel in papeis.items())
    (PASTA / "programa.txt").write_text(
        "BIBLIOTECA DE PINE HARBOR\n"
        "Teatro de fantoches: \"A Floresta das Meias\"\n"
        "Sábado, 6 de março de 2027, às 15h. Entrada gratuita.\n\n"
        "ELENCO, feito pelas crianças da oficina\n"
        f"{elenco}\n\nTotal: {de_opal.total()} fantoches, um por meia.\n\n"
        "AGRADECIMENTOS\n"
        "A Opal Jensen, que ensinou cada criança a costurar um nariz e trouxe as meias\n"
        "no dia de cada oficina. E à lavanderia Bolha Azul, pela generosa cesta de\n"
        "doações, com aquele cartaz tão simpático.\n", encoding="utf-8", newline="\n")
    print("Arquivos criados: calendario.csv, lavagens.csv, meias.csv e programa.txt.")


if __name__ == "__main__":
    main()
