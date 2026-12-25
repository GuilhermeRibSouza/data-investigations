"""Gera o banco de dados do Caso 17.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

BANCO = Path(__file__).parent / "caso17.db"
SEMENTE = 818  # uma sorte em que as pistas ficam claras
PRECO = 5  # reais por coxinha
DIAS = [d for d in (date(2021, 9, 13) + timedelta(days=n) for n in range(27)) if d.weekday() != 6]  # fecha aos domingos
DIA = date(2021, 10, 4)  # o dia da queda mundial do WhatsApp
MAQUININHA = date(2021, 9, 22)  # o dia em que a maquininha de cartão falhou, usado na aula

# Horários em minutos desde a meia-noite. O WhatsApp caiu perto das 12h40 (15:40 UTC) e voltou aos poucos, perto das 19h.
ULTIMA, VOLTA = 12 * 60 + 38, 19 * 60 + 4
SAIU, VOLTOU = 14 * 60 + 10, 15 * 60 + 5  # Nina no dentista
PARADA = (16 * 60 + 5, 17 * 60 + 20)  # a maquininha sem conexão

# canal, pedidos em um dia comum, quantas coxinhas costumam ser pedidas
CANAIS = [("mensagem", 120, [2, 3, 4, 4, 5, 6]), ("telefone", 12, [3, 4, 4, 5, 6]), ("balcão", 70, [1, 1, 2, 2, 3])]
MOVIMENTO = [1, 1, 1.05, 1.1, 1.3, 1.35]  # de segunda a sábado


def hhmm(minuto):
    return f"{minuto // 60:02d}:{minuto % 60:02d}"


def horario(rng):
    """O minuto de um pedido, das 10h às 20h, com mais movimento no almoço e no fim da tarde."""
    while True:
        minuto = round(rng.choice([rng.uniform(600, 1199), rng.gauss(750, 50), rng.gauss(1050, 60)]))
        if 600 <= minuto <= 1199:
            return minuto


def vender(rng):
    """Todos os pedidos: (dia, minuto, canal, quem atendeu, coxinhas)."""
    pedidos = []
    for dia in DIAS:
        for canal, comum, tamanhos in CANAIS:
            quantos = round(comum * MOVIMENTO[dia.weekday()] * rng.uniform(0.96, 1.04))
            for _ in range(quantos):
                minuto, coxinhas = horario(rng), rng.choice(tamanhos)
                if dia == MAQUININHA and canal == "balcão" and PARADA[0] <= minuto < PARADA[1]:
                    continue
                if dia == DIA and canal == "mensagem" and ULTIMA < minuto < VOLTA:
                    if rng.random() > 0.43:  # a maioria desiste, e uma parte telefona
                        continue
                    minuto = min(minuto + rng.randint(12, 30), 1195)
                    pedidos.append((dia, minuto, "telefone", None, coxinhas))
                    continue
                pedidos.append((dia, minuto, canal, None, coxinhas))
    return sorted((d, m, c, atendente(d, m, c), q) for d, m, c, _, q in pedidos)


def atendente(dia, minuto, canal):
    """Nina cuida do celular e do telefone, e Rui, do balcão. Na ausência dela, ele atende tudo."""
    fora = dia == DIA and SAIU <= minuto < VOLTOU
    return "Rui" if canal == "balcão" or fora else "Nina"


def fritar(rng, pedidos):
    """Quantas coxinhas foram feitas, vendidas e sobraram em cada dia."""
    producao = []
    for dia in DIAS:
        vendidas = sum(p[4] for p in pedidos if p[0] == dia)
        sobraram = 160 if dia == DIA else 28 if dia == MAQUININHA else rng.randint(4, 15)
        producao.append((dia.isoformat(), vendidas + sobraram, vendidas, sobraram))
    return producao


REGISTROS = [
    ("2021-09-14", "09:20", "fornecedor", "entrega de farinha e frango"),
    ("2021-09-16", "09:05", "fritadeira", "troca do óleo"),
    ("2021-09-21", "09:15", "fornecedor", "entrega de farinha e frango"),
    ("2021-09-22", "16:05", "maquininha de cartão", "sem conexão"),
    ("2021-09-22", "17:20", "maquininha de cartão", "conexão de volta"),
    ("2021-09-22", "18:00", "rua", "começou uma obra na calçada"),
    ("2021-09-28", "09:25", "fornecedor", "entrega de farinha e frango"),
    ("2021-09-30", "09:00", "fritadeira", "troca do óleo"),
    ("2021-10-04", "09:40", "celular da loja", "ligado na tomada, como todo dia"),
    ("2021-10-04", "13:30", "maquininha de cartão", "conferência do meio do dia: tudo certo"),
    ("2021-10-04", "14:10", "agenda", "Nina saiu para o dentista; Rui ficou no lugar dela"),
    ("2021-10-04", "15:00", "salgaderia da esquina", "começou a promoção leve 3, pague 2"),
    ("2021-10-04", "15:05", "agenda", "Nina voltou"),
    ("2021-10-05", "09:20", "fornecedor", "entrega de farinha e frango"),
]

DEPOIMENTOS = [
    ("Dona Cotinha", "dona da salgaderia", "Eu estava em Contagem, na casa da minha irmã. Cheguei às oito da noite e dei de cara com 160 coxinhas na estufa. "
     "O celular da loja é responsabilidade da Nina."),
    ("Nina", "atendente", "Já faz cinco meses, e eu não guardo data. Do dia das coxinhas, só me lembro de que passei a tarde atendendo o telefone. "
     "Celular da loja eu não largo."),
    ("Rui", "atendente do balcão", "No balcão, foi um dia como outro qualquer. Sei que a Nina saiu um pouco à tarde, porque fiquei no lugar dela."),
]


def conferir(pedidos, producao):
    """Garante que cada pista sustenta a solução."""
    def conta(dia, canal, a=0, b=1440):
        return sum(p[0] == dia and p[2] == canal and a <= p[1] < b for p in pedidos)
    segundas = [d for d in DIAS if d.weekday() == 0 and d != DIA]
    horas = [p[1] for p in pedidos if p[0] == DIA and p[2] == "mensagem"]
    assert ULTIMA in horas and VOLTA in horas and not any(ULTIMA < h < VOLTA for h in horas)
    assert sum(h < ULTIMA and h >= ULTIMA - 20 for h in horas) >= 5  # o celular estava movimentado até parar
    assert all(conta(d, "mensagem", ULTIMA + 1, ULTIMA + 21) >= 5 for d in segundas)
    assert conta(DIA, "telefone") >= 3 * max(conta(d, "telefone") for d in segundas)
    assert abs(conta(DIA, "balcão") - sum(conta(d, "balcão") for d in segundas) / 3) <= 4
    assert conta(DIA, "telefone", SAIU, VOLTOU) >= 3
    feitas, vendidas = ({p[0]: p[i] for p in producao} for i in (1, 2))
    comum = [vendidas[d.isoformat()] for d in segundas]
    perdidas = [v - vendidas[DIA.isoformat()] for v in comum]
    assert min(perdidas) > 110 and 140 <= sum(perdidas) / 3 <= 160 and max(comum) - min(comum) < 45
    assert abs(feitas[DIA.isoformat()] - sum(feitas[d.isoformat()] for d in segundas) / 3) < 15


def main():
    rng = random.Random(SEMENTE)
    pedidos = vender(rng)
    producao = fritar(rng, pedidos)
    conferir(pedidos, producao)

    BANCO.unlink(missing_ok=True)
    banco = sqlite3.connect(BANCO)
    banco.executescript("""
        CREATE TABLE pedidos (pedido INTEGER PRIMARY KEY, dia TEXT, hora TEXT, canal TEXT, atendente TEXT, coxinhas INTEGER, valor INTEGER);
        CREATE TABLE producao (dia TEXT PRIMARY KEY, feitas INTEGER, vendidas INTEGER, sobraram INTEGER);
        CREATE TABLE registros (dia TEXT, hora TEXT, origem TEXT, registro TEXT);
        CREATE TABLE depoimentos (pessoa TEXT, papel TEXT, depoimento TEXT);
    """)
    linhas = [(n, d.isoformat(), hhmm(m), c, a, q, q * PRECO) for n, (d, m, c, a, q) in enumerate(pedidos, 1)]
    for tabela, valores in (("pedidos", linhas), ("producao", producao), ("registros", REGISTROS), ("depoimentos", DEPOIMENTOS)):
        banco.executemany(f"INSERT INTO {tabela} VALUES ({', '.join('?' * len(valores[0]))})", valores)
    banco.commit()
    banco.execute("VACUUM")
    banco.close()
    print("Banco criado: caso17.db.")


if __name__ == "__main__":
    main()
