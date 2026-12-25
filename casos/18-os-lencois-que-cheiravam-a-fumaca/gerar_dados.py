"""Gera o banco de dados do Caso 18.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
O arquivo medicao-oficial.csv não sai daqui: ele é uma cópia das linhas do Queens no arquivo da EPA.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

BANCO = Path(__file__).parent / "caso18.db"
SEMENTE = 5631  # uma sorte em que as pistas ficam claras
DIAS = [date(2023, 6, 1) + timedelta(days=n) for n in range(38)]  # de 1º de junho a 8 de julho
PRECO = 3  # dólares por peça

# A chance de um pedido voltar com cheiro de fumaça. Os dias seguem a qualidade real do ar no Queens.
COMUM = 0.010
FUMACA = {date(2023, 6, 6): 0.36, date(2023, 6, 7): 0.72, date(2023, 6, 8): 0.42,  # incêndios no Canadá
          date(2023, 6, 29): 0.14, date(2023, 6, 30): 0.32, date(2023, 7, 1): 0.15,  # a fumaça volta
          date(2023, 7, 4): 0.30}  # fogos do feriado
CHURRASCO = date(2023, 6, 24)  # Otis acende o carvão: só o varal norte, do lado dele, sofre
MENOS = {date(2023, 6, 7): 0.6, date(2023, 6, 8): 0.6}  # parte da roupa foi para as secadoras

OUTROS = [("mancha", 0.018), ("amassado", 0.016), ("atraso", 0.014)]


def lavar(rng):
    """Os pedidos estendidos em cada dia: (dia, varal, peças)."""
    pedidos = []
    for dia in DIAS:
        quantos = round(rng.uniform(56, 66) * (1.15 if dia.weekday() >= 5 else 1) * MENOS.get(dia, 1))
        pedidos += [(dia, rng.choice(["norte", "sul"]), rng.randint(3, 10)) for _ in range(quantos)]
    return pedidos


def reclamar(rng, pedidos):
    """As reclamações, que chegam de 1 a 6 dias depois: (dia, pedido, motivo, reembolso)."""
    reclamacoes = []
    for numero, (dia, varal, pecas) in enumerate(pedidos, 1):
        chance = FUMACA.get(dia, COMUM)
        if dia == CHURRASCO and varal == "norte":
            chance = 0.45
        motivos = [("cheiro de fumaça", chance)] + OUTROS
        for motivo, p in motivos:
            if rng.random() < p:
                espera = rng.choice([1, 1, 2, 2, 3, 4, 5, 6])
                reclamacoes.append((dia + timedelta(days=espera), numero, motivo, pecas * PRECO))
                break
    return sorted(reclamacoes)


REGISTROS = [
    ("2023-06-07", "metade da roupa foi para as secadoras"),
    ("2023-06-08", "metade da roupa foi para as secadoras"),
    ("2023-06-10", "Otis usou a churrasqueira elétrica no terraço dele"),
    ("2023-06-14", "trocamos a marca do sabão"),
    ("2023-06-20", "conserto da máquina 2"),
    ("2023-06-24", "Otis acendeu a churrasqueira a carvão, das 15h às 23h"),
    ("2023-07-01", "Otis usou a churrasqueira elétrica no terraço dele"),
    ("2023-07-04", "feriado; abrimos normalmente"),
]

DEPOIMENTOS = [
    ("Marge Doyle", "dona da lavanderia", "Seco roupa neste terraço há 22 anos, e ela sempre cheirou a sol. Este verão, cheirou a churrasco. "
     "Só conheço uma pessoa que faz churrasco por aqui."),
    ("Otis Bell", "vizinho", "Carvão, eu acendi uma vez só, no aniversário da minha neta. Nos outros dias, usei a elétrica. "
     "Se a fumaça daquele dia pegou nos lençóis dela, eu pago. O resto, não fui eu."),
    ("Wanda Price", "funcionária do balcão", "As pessoas reclamam dias depois, quando abrem o pacote em casa. A Marge anota o dia da reclamação e pronto. "
     "Eu nunca sei de que varal veio."),
]


def conferir(pedidos, reclamacoes):
    """Garante que cada pista sustenta a solução."""
    fumaca = [pedidos[n - 1] for _, n, m, _ in reclamacoes if m == "cheiro de fumaça"]
    def taxa(dia, varal=None):
        total = [p for p in pedidos if p[0] == dia and varal in (None, p[1])]
        return sum(p[0] == dia and varal in (None, p[1]) for p in fumaca) / len(total)
    especiais = [*FUMACA, CHURRASCO]
    assert max(taxa(d) for d in DIAS if d not in especiais) < 0.055
    assert min(taxa(d) for d in especiais) > 0.10
    assert 0.10 < taxa(date(2023, 6, 29)) < 0.18 and 0.26 < taxa(date(2023, 6, 30)) < 0.38
    assert taxa(date(2023, 6, 7)) > 0.6 and 0.25 < taxa(date(2023, 7, 4)) < 0.38
    # Na fumaça e nos fogos, os dois varais sofrem parecido. No churrasco, só o norte.
    for dia in FUMACA:
        assert abs(taxa(dia, "norte") - taxa(dia, "sul")) < 0.08
    assert 0.35 < taxa(CHURRASCO, "norte") < 0.55 and taxa(CHURRASCO, "sul") == 0
    assert 0.12 < taxa(date(2023, 7, 1)) < 0.19 and taxa(date(2023, 6, 10)) == 0
    # O desconto errado de Marge, pelo dia da reclamação, não pode repetir o total de nenhum dia de secagem.
    desconto = sum(m == "cheiro de fumaça" and date(2023, 6, 6) <= d <= date(2023, 6, 8) for d, _, m, _ in reclamacoes)
    assert desconto not in [sum(p[0] == d for p in fumaca) for d in DIAS]


def main():
    rng = random.Random(SEMENTE)
    pedidos = lavar(rng)
    reclamacoes = reclamar(rng, pedidos)
    conferir(pedidos, reclamacoes)

    BANCO.unlink(missing_ok=True)
    banco = sqlite3.connect(BANCO)
    banco.executescript("""
        CREATE TABLE pedidos (pedido INTEGER PRIMARY KEY, dia TEXT, varal TEXT, pecas INTEGER, valor INTEGER);
        CREATE TABLE reclamacoes (reclamacao INTEGER PRIMARY KEY, dia TEXT, pedido INTEGER REFERENCES pedidos (pedido), motivo TEXT, reembolso INTEGER);
        CREATE TABLE registros (dia TEXT, registro TEXT);
        CREATE TABLE depoimentos (pessoa TEXT, papel TEXT, depoimento TEXT);
    """)
    linhas = [(n, d.isoformat(), v, p, p * PRECO) for n, (d, v, p) in enumerate(pedidos, 1)]
    queixas = [(n, d.isoformat(), p, m, r) for n, (d, p, m, r) in enumerate(reclamacoes, 1)]
    for tabela, valores in (("pedidos", linhas), ("reclamacoes", queixas), ("registros", REGISTROS), ("depoimentos", DEPOIMENTOS)):
        banco.executemany(f"INSERT INTO {tabela} VALUES ({', '.join('?' * len(valores[0]))})", valores)
    banco.commit()
    banco.execute("VACUUM")
    banco.close()
    print("Banco criado: caso18.db.")


if __name__ == "__main__":
    main()
