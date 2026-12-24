"""Gera os arquivos do Caso 07.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
INICIO, FIM = date(2026, 8, 4), date(2026, 9, 27)
SISTEMA_NOVO = date(2026, 9, 1)
FECHADO = 0  # o restaurante não abre às segundas-feiras
IMPOSTO = 0.07
SERVICO = 0.18
GRUPO_GRANDE = 6

# garçom: (gorjeta habitual, chance de atender um grupo grande, chance de usar os fundos)
GARCONS = {
    "Carol": (0.182, 0.03, 0.12),
    "Dana": (0.187, 0.03, 0.12),
    "Lívia": (0.198, 0.27, 0.55),
    "Marcus": (0.179, 0.03, 0.12),
    "Pete": (0.176, 0.03, 0.12),
}

# mesa: (salão, lugares)
MESAS = {
    1: ("frente", 2), 2: ("frente", 2), 3: ("frente", 4), 4: ("frente", 4), 5: ("frente", 4),
    6: ("frente", 4), 7: ("frente", 4), 8: ("frente", 4), 9: ("frente", 10),
    10: ("fundos", 4), 11: ("fundos", 4), 12: ("fundos", 4), 13: ("fundos", 10), 14: ("fundos", 10),
}

DEPOIMENTOS = [
    ("Walt Brennan", "gerente",
     "A Lívia treinou metade desta equipe. Se o relatório diz que os clientes cansaram dela, "
     "eu quero ver a conta. O que o cliente paga pelo atendimento é de quem atendeu: essa "
     "sempre foi a regra da casa."),
    ("Lívia Duarte", "garçonete",
     "Os clientes me abraçam, perguntam da minha família e, no fim do mês, o papel diz que eles "
     "não gostam mais de mim. São 20 anos de casa. Talvez seja hora de parar. Mas, antes de "
     "decidir, quero ver as contas, uma por uma."),
    ("Carol Jenkins", "garçonete",
     "Tem gente que paga em dinheiro e deixa a gorjeta na mesa. Essa não passa pelo caixa. Vai ver que "
     "os clientes da Lívia passaram a pagar assim."),
    ("Dana Whitfield", "garçonete",
     "Quando chega um grupo grande, pedem a Lívia. Já teve família que esperou meia hora para "
     "ser atendida por ela."),
    ("Marcus Reed", "garçom",
     "Pintaram o salão dos fundos no fim de agosto, e ficou meio escuro. A Lívia trabalha muito "
     "lá. Cliente que não enxerga o prato não deixa gorjeta boa."),
    ("Pete Kowalski", "garçom",
     "O sistema novo do caixa entrou em 1º de setembro. É uma beleza: já calcula tudo sozinho."),
    ("Joan Miller", "cliente",
     "Fizemos o aniversário da minha mãe lá em setembro, com a família toda. A Lívia foi "
     "um amor, como sempre. A conta já veio com tudo incluído, achei prático."),
]


def dinheiro(valor):
    return round(valor + 1e-9, 2)


def escolher_mesa(rng, pessoas, chance_fundos):
    salao = "fundos" if rng.random() < chance_fundos else "frente"
    opcoes = [m for m, (s, lugares) in MESAS.items()
              if s == salao and lugares >= pessoas and (pessoas > 4 or lugares <= 4)]
    return rng.choice(opcoes)


def gerar_contas(rng):
    contas = []
    dia = INICIO
    while dia <= FIM:
        if dia.weekday() != FECHADO:
            do_dia = []
            for nome, (habitual, chance_grande, chance_fundos) in GARCONS.items():
                if rng.random() < 0.15:
                    continue  # folga
                for _ in range(rng.randint(4, 7)):
                    grande = rng.random() < chance_grande
                    pessoas = (rng.choice([6, 6, 7, 8, 8, 9, 10]) if grande
                               else rng.choice([1, 2, 2, 2, 3, 3, 4, 4, 5]))
                    mesa = escolher_mesa(rng, pessoas, chance_fundos)
                    consumo = dinheiro(sum(rng.uniform(11, 24) for _ in range(pessoas)))
                    cobrou = grande and dia >= SISTEMA_NOVO
                    servico = dinheiro(consumo * SERVICO) if cobrou else 0.0
                    pagamento = "dinheiro" if rng.random() < 0.2 else "cartão"
                    if pagamento == "dinheiro":
                        gorjeta = None  # ninguém registra
                    elif cobrou:
                        extra = rng.uniform(0.02, 0.05) if rng.random() < 0.2 else 0
                        gorjeta = dinheiro(consumo * extra)
                    else:
                        parte = min(max(rng.gauss(habitual, 0.025), 0.10), 0.28)
                        gorjeta = dinheiro(consumo * parte)
                    do_dia.append((dia.isoformat(), nome, mesa, pessoas, consumo,
                                   dinheiro(consumo * IMPOSTO), servico, gorjeta, pagamento))
            rng.shuffle(do_dia)
            contas += do_dia
        dia += timedelta(days=1)
    return contas


def porcentagem(contas, com_servico=False):
    """Gorjeta sobre consumo, só com as contas pagas no cartão, como no relatório."""
    cartao = [c for c in contas if c[8] == "cartão"]
    pago = sum(c[7] + (c[6] if com_servico else 0) for c in cartao)
    return 100 * pago / sum(c[4] for c in cartao)


def do_mes(contas, nome, mes):
    return [c for c in contas if c[1] == nome and c[0][5:7] == mes]


def gerar_relatorio(contas):
    return [(nome, *(round(porcentagem(do_mes(contas, nome, mes)), 1) for mes in ("08", "09")))
            for nome in GARCONS]


def conferir(contas):
    """Garante que os dados sustentam a solução e descartam as outras explicações."""
    relatorio = {nome: (agosto, setembro) for nome, agosto, setembro in gerar_relatorio(contas)}
    assert relatorio["Lívia"][0] > 19 and 8 <= relatorio["Lívia"][1] <= 11
    for nome, (agosto, setembro) in relatorio.items():
        assert 17 <= agosto <= 21, nome
        if nome != "Lívia":
            assert setembro > 14, nome
        # Com o serviço, setembro volta ao normal para todos.
        corrigido = porcentagem(do_mes(contas, nome, "09"), com_servico=True)
        assert abs(corrigido - agosto) < 1.5, (nome, agosto, corrigido)
        # Lívia tem a maior porcentagem nos dois meses, quando o serviço entra na conta.
        if nome != "Lívia":
            assert agosto < relatorio["Lívia"][0], nome
            assert corrigido < porcentagem(do_mes(contas, "Lívia", "09"), com_servico=True), nome

    # O serviço aparece em todos os grupos grandes de setembro, e só neles.
    for c in contas:
        assert (c[6] > 0) == (c[3] >= GRUPO_GRANDE and c[0] >= "2026-09-01")
        assert (c[7] is None) == (c[8] == "dinheiro")

    # Os dados mostram que o limite é seis: há grupos de cinco, com gorjeta normal.
    de_cinco = [c for c in contas if c[0] >= "2026-09-01" and c[3] == 5]
    assert len(de_cinco) >= 15 and 16 < porcentagem(de_cinco) < 21, len(de_cinco)
    assert any(c[3] == GRUPO_GRANDE and c[6] > 0 for c in contas)

    # Os grupos grandes pedem por Lívia: em cada mês, ela atende mais que os colegas juntos.
    for mes in ("08", "09"):
        grandes = [c[1] for c in contas if c[0][5:7] == mes and c[3] >= GRUPO_GRANDE]
        assert grandes.count("Lívia") > len(grandes) / 2, mes

    # O movimento de Lívia não caiu, e o uso de dinheiro não aumentou.
    antes, depois = do_mes(contas, "Lívia", "08"), do_mes(contas, "Lívia", "09")
    assert abs(len(antes) - len(depois)) <= 12
    em_dinheiro = [100 * sum(c[8] == "dinheiro" for c in p) / len(p) for p in (antes, depois)]
    assert abs(em_dinheiro[0] - em_dinheiro[1]) < 5, em_dinheiro

    # O salão não explica: em setembro, grupos pequenos dão gorjeta normal nos dois.
    setembro = [c for c in contas if c[0] >= "2026-09-01"]
    for salao in ("frente", "fundos"):
        pequenos = [c for c in setembro if MESAS[c[2]][0] == salao and c[3] < GRUPO_GRANDE]
        grandes = [c for c in setembro if MESAS[c[2]][0] == salao and c[3] >= GRUPO_GRANDE]
        assert 17 < porcentagem(pequenos) < 21
        assert porcentagem(grandes) < 3 and len(grandes) >= 6, (salao, len(grandes))


def gravar(nome, cabecalho, linhas):
    with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def main():
    contas = gerar_contas(random.Random(2066))
    conferir(contas)
    gravar("contas.csv", ["conta", "data", "garcom", "mesa", "pessoas", "consumo", "imposto",
                          "servico", "gorjeta", "pagamento"],
           [(i, *c) for i, c in enumerate(contas, 1)])
    gravar("mesas.csv", ["mesa", "salao", "lugares"],
           [(mesa, *dados) for mesa, dados in MESAS.items()])
    gravar("relatorio.csv", ["garcom", "agosto", "setembro"], gerar_relatorio(contas))
    gravar("depoimentos.csv", ["nome", "papel", "texto"], DEPOIMENTOS)
    print("Arquivos criados: contas.csv, mesas.csv, relatorio.csv e depoimentos.csv")


if __name__ == "__main__":
    main()
