"""Gera o banco de dados do Caso 19.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
Os arquivos tabela-do-edvaldo.csv e carga-oficial.csv não saem daqui: um traz a tabela real da Copa, e o outro, linhas do arquivo do ONS.
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BANCO = Path(__file__).parent / "caso19.db"
SEMENTE = 302
COMECO, DIAS = datetime(2022, 11, 7), 38  # de 7 de novembro a 14 de dezembro
PASSO = timedelta(minutes=5)
LIMITE, FORNO, BOMBA = 60, 5, 4  # em kW

# O consumo de um dia comum, sem o forno e sem a bomba: (hora, kW).
CURVA = [(0, 14), (5, 11), (7, 24), (9, 22), (12, 27), (14, 23), (16, 22), (18, 32), (19, 47), (20.5, 49), (22, 33), (24, 14)]


def h(texto):
    return datetime.strptime("2022-" + texto, "%Y-%m-%d %H:%M")


# Os jogos do Brasil: começo real, consumo na hora do intervalo (sem o forno) e no começo do intervalo.
JOGOS = [(h("11-24 16:00"), 63, 34), (h("11-28 13:00"), 62, 31), (h("12-02 16:00"), 64, 35),
         (h("12-05 16:00"), 27, 21), (h("12-09 12:00"), 63, 33)]
TELAO = h("12-05 16:00")  # os vizinhos assistem juntos, no salão

QUEDAS = [(h("11-22 10:20"), h("11-22 10:41")),  # a solda do elevador
          (h("11-24 16:52"), h("11-24 17:09")), (h("11-28 13:51"), h("11-28 14:04")),
          (h("12-02 16:53"), h("12-02 17:12")), (h("12-09 12:51"), h("12-09 13:06"))]

VIAGEM = ["2022-12-01", "2022-12-02", "2022-12-03", "2022-12-04"]
# Nos dias de jogo do Brasil, as encomendas aumentam, e o forno também trabalha de manhã.
EXTRAS = [("11-24 09:30", "11-24 12:30"), ("11-28 10:30", "11-28 14:30"), ("12-05 09:30", "12-05 12:30"), ("12-09 09:30", "12-09 13:30")]
CONSERTO = ["2022-11-29", "2022-11-30", "2022-12-01"]  # a bomba parada


def usar():
    """Quando cada equipamento ficou ligado: (equipamento, liga, desliga)."""
    usos = [("forno do 302", h(a), h(b)) for a, b in EXTRAS]
    for n in range(DIAS):
        dia = COMECO + timedelta(days=n)
        texto = f"{dia:%Y-%m-%d}"
        if texto >= "2022-11-14" and dia.weekday() != 6 and texto not in VIAGEM + ["2022-11-28", "2022-12-09"]:
            usos.append(("forno do 302", dia + timedelta(hours=16), dia + timedelta(hours=18)))
        if texto not in CONSERTO:
            usos.append(("bomba d'água", dia + timedelta(hours=18, minutes=30), dia + timedelta(hours=20)))
    return sorted(usos, key=lambda u: (u[1], u[0]))


def base(hora):
    for (a, x), (b, y) in zip(CURVA, CURVA[1:]):
        if a <= hora <= b:
            return x + (y - x) * (hora - a) / (b - a)


def medir(rng, usos):
    """O maior consumo do prédio a cada cinco minutos, em kW."""
    medidas = []
    for n in range(DIAS * 288):
        t = COMECO + n * PASSO
        kw = base(t.hour + t.minute / 60) + rng.gauss(0, 1.1)
        for comeco, pico, entrada in JOGOS:
            m = (t - comeco).total_seconds() / 60
            fim = 165 if comeco == h("12-09 12:00") else 110
            if -10 <= m < fim:
                kw = (17 if comeco == TELAO else 21) + rng.gauss(0, 0.8)
            if m == 45:
                kw = entrada
            elif m == 50:
                kw = pico
            elif m in (55, 60):
                kw = pico * 0.6
            elif m == 110 or (fim == 165 and m == 165):
                kw += 9
        for nome, liga, desliga in usos:
            if liga <= t < desliga:
                kw += FORNO if nome.startswith("forno") else BOMBA
        if t == h("11-22 10:20"):
            kw = 64
        for caiu, voltou in QUEDAS:
            if caiu < t and t + PASSO <= voltou:
                kw = 0
        medidas.append((f"{t:%Y-%m-%d %H:%M}", round(kw, 1)))
    return medidas


REGISTROS = [
    ("2022-11-10", "limpeza da caixa-d'água"),
    ("2022-11-14", "Tainá se mudou para o 302"),
    ("2022-11-22", "visita do técnico do elevador, das 10h às 11h30, com uma máquina de solda"),
    ("2022-11-29", "a bomba-d'água foi para o conserto; a água vem da rua até o dia 1º"),
    ("2022-12-01", "Tainá viajou e deixou a chave na portaria; volta no dia 5"),
    ("2022-12-05", "confraternização no salão de festas, das 15h30 às 18h30: 74 pessoas e uma pipoqueira"),
    ("2022-12-08", "feriado"),
    ("2022-12-12", "pintura do corredor do 2º andar"),
]

DEPOIMENTOS = [
    ("Seu Valter", "síndico", "Moro aqui há 30 anos. Não tivemos uma queda sequer na semana antes de ela chegar. Depois que ela chegou, foram cinco. Forno elétrico em prédio velho dá nisso."),
    ("Tainá", "moradora do 302", "Meu forno puxa 5 quilowatts, e eu uso quase todo dia. Se fosse ele, a luz cairia quase todo dia. Numa das vezes, eu nem estava em Salvador."),
    ("Edvaldo", "porteiro", "Quando cai, quem desce para religar sou eu. O disjuntor geral desarma acima de 60 quilowatts. Em dia comum, no meio da tarde, a gente fica em torno da metade disso."),
    ("Dona Irene", "moradora do 501", "Só sei que duas vezes a pipoca ficou crua dentro do micro-ondas. E eu não era a única reclamando no corredor."),
]


def conferir(medidas, usos):
    """Garante que cada pista sustenta a solução."""
    kw = dict(medidas)
    ligado = lambda t: any(nome.startswith("forno") and a <= t < b for nome, a, b in usos)
    assert [ligado(caiu) for caiu, _ in QUEDAS] == [False, True, True, False, True]
    for caiu, _ in QUEDAS:
        t = caiu - timedelta(minutes=caiu.minute % 5)
        assert kw[f"{t:%Y-%m-%d %H:%M}"] - (FORNO if ligado(caiu) else 0) > LIMITE  # cairia mesmo sem o forno
    instantes = {f"{c - timedelta(minutes=c.minute % 5):%Y-%m-%d %H:%M}" for c, _ in QUEDAS}
    assert max(v for t, v in medidas if t not in instantes) < 58
    assert max(v for t, v in medidas if "14:10" <= t[11:] < "17:50" and t[:10] not in ("2022-11-24", "2022-12-02", "2022-12-05")) < 42


def main():
    rng = random.Random(SEMENTE)
    usos = usar()
    medidas = medir(rng, usos)
    conferir(medidas, usos)

    BANCO.unlink(missing_ok=True)
    banco = sqlite3.connect(BANCO)
    banco.executescript("""
        CREATE TABLE quedas (queda INTEGER PRIMARY KEY, caiu TEXT, voltou TEXT);
        CREATE TABLE consumo (horario TEXT PRIMARY KEY, kw REAL);
        CREATE TABLE usos (equipamento TEXT, liga TEXT, desliga TEXT);
        CREATE TABLE registros (dia TEXT, registro TEXT);
        CREATE TABLE depoimentos (pessoa TEXT, papel TEXT, depoimento TEXT);
    """)
    quedas = [(n, f"{a:%Y-%m-%d %H:%M}", f"{b:%Y-%m-%d %H:%M}") for n, (a, b) in enumerate(QUEDAS, 1)]
    linhas = [(e, f"{a:%Y-%m-%d %H:%M}", f"{b:%Y-%m-%d %H:%M}") for e, a, b in usos]
    for tabela, valores in (("quedas", quedas), ("consumo", medidas), ("usos", linhas), ("registros", REGISTROS), ("depoimentos", DEPOIMENTOS)):
        banco.executemany(f"INSERT INTO {tabela} VALUES ({', '.join('?' * len(valores[0]))})", valores)
    banco.commit()
    banco.execute("VACUUM")
    banco.close()
    print("Banco criado: caso19.db.")


if __name__ == "__main__":
    main()
