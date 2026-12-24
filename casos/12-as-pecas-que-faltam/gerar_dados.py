"""Gera os arquivos do Caso 12.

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
INICIO, FIM = date(2027, 1, 5), date(2027, 3, 28)  # doze semanas, de terça a domingo
GATO_FORA = (date(2027, 2, 15), date(2027, 2, 28))  # Bispo ficou em casa, com a pata machucada
MESA_DO_SOFA = "M4"
CHANCE_DO_GATO = 0.6  # de derrubar peças pequenas na mesa do sofá
CHANCE_COMUM = 0.015  # de alguém perder uma peça, em qualquer mesa
NAO_ACHADAS = 3  # peças que Bispo escondeu bem demais
SEMENTE = 41  # uma sorte em que os quatro atendentes ficam parecidos

# código: (nome, tamanho das peças, minutos de uma partida, procura)
JOGOS = {
    "J01": ("Castelos de Bolso", "pequenas", 40, 13), "J02": ("Corrida dos Dados", "pequenas", 25, 12),
    "J03": ("Fazenda em Miniatura", "pequenas", 60, 11), "J04": ("Ilhas e Navios", "pequenas", 75, 9),
    "J05": ("Damas", "médias", 20, 9), "J06": ("Dominó", "médias", 25, 8),
    "J07": ("Trilha", "médias", 15, 6), "J08": ("Xadrez", "médias", 45, 17),
    "J09": ("Cartas Gigantes", "grandes", 20, 6), "J10": ("Letras de Madeira", "grandes", 50, 7),
    "J11": ("Quebra-Cabeça da Cidade", "grandes", 95, 4), "J12": ("Torre de Blocos", "grandes", 15, 14),
}
# código: (nome, posição, lugares, procura)
MESAS = {
    "M1": ("Mesa 1", "janela", 4, 20), "M2": ("Mesa 2", "balcão", 2, 10), "M3": ("Mesa 3", "centro", 6, 18),
    "M4": ("Mesa 4", "sofá", 5, 21), "M5": ("Mesa 5", "corredor", 4, 14), "M6": ("Mesa 6", "fundo", 6, 17),
}
# código: (nome, turno, parte dos empréstimos)
ATENDENTES = {
    "A1": ("Igor", "tarde", 18), "A2": ("Lúcia", "noite", 13), "A3": ("Marisa", "tarde", 23),
    "A4": ("Theo", "tarde e noite", 46),
}


def sortear(rng, tabela):
    return rng.choices(list(tabela), [linha[-1] for linha in tabela.values()])[0]


def gerar(rng):
    """Devolve os empréstimos e as peças que Bispo levou de cada jogo."""
    linhas, do_gato = [], Counter()
    dia = INICIO
    while dia <= FIM:
        if dia.weekday() != 0:  # fechado às segundas
            movimento = rng.randint(17, 24) if dia.weekday() >= 4 else rng.randint(10, 15)
            for _ in range(movimento):
                jogo, mesa, atendente = sortear(rng, JOGOS), sortear(rng, MESAS), sortear(rng, ATENDENTES)
                minutos = round(JOGOS[jogo][2] * rng.uniform(0.7, 1.4))
                pecas = 1 if rng.random() < CHANCE_COMUM else 0
                gato = not GATO_FORA[0] <= dia <= GATO_FORA[1]
                if gato and mesa == MESA_DO_SOFA and JOGOS[jogo][1] == "pequenas" and rng.random() < CHANCE_DO_GATO:
                    levadas = rng.randint(1, 3)
                    pecas += levadas
                    do_gato[jogo] += levadas
                linhas.append((dia, jogo, mesa, atendente, rng.randint(2, MESAS[mesa][2]), minutos, pecas))
        dia += timedelta(days=1)
    return linhas, do_gato


def por_cem(linhas):
    return 100 * sum(x[6] for x in linhas) / len(linhas)


def conferir(linhas):
    """Garante que cada pista sustenta a solução e que Theo pode ser inocentado."""
    total = por_cem(linhas)

    # Theo lidera no total com folga, mas não na proporção.
    perdas, taxas = Counter(), {}
    for codigo in ATENDENTES:
        dele = [x for x in linhas if x[3] == codigo]
        perdas[codigo], taxas[codigo] = sum(x[6] for x in dele), por_cem(dele)
    assert perdas["A4"] > 1.7 * max(perdas[c] for c in ATENDENTES if c != "A4")
    assert max(taxas.values()) - min(taxas.values()) < 1.6 and max(taxas, key=taxas.get) != "A4", taxas

    # Só as peças pequenas, e só na mesa do sofá.
    def pequena(x):
        return JOGOS[x[1]][1] == "pequenas"

    def no_sofa(x):
        return x[2] == MESA_DO_SOFA

    assert por_cem([x for x in linhas if pequena(x) and no_sofa(x)]) > 6 * total
    assert por_cem([x for x in linhas if pequena(x) and not no_sofa(x)]) < 3
    assert por_cem([x for x in linhas if not pequena(x) and no_sofa(x)]) < 3

    # Sem Bispo, a mesa do sofá é como as outras.
    fora = [x for x in linhas if GATO_FORA[0] <= x[0] <= GATO_FORA[1] and no_sofa(x)]
    assert sum(pequena(x) for x in fora) >= 12 and sum(x[6] for x in fora) == 0


def main():
    linhas, do_gato = gerar(random.Random(SEMENTE))
    conferir(linhas)

    def gravar(nome, cabecalho, dados):
        with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, lineterminator="\n")
            escritor.writerow(cabecalho)
            escritor.writerows(dados)

    gravar("emprestimos.csv", ["emprestimo", "data", "jogo", "mesa", "atendente", "pessoas", "minutos", "pecas_faltando"],
           [(f"E{n:04d}", *linha) for n, linha in enumerate(linhas, 1)])
    gravar("jogos.csv", ["codigo_jogo", "nome_jogo", "tamanho_pecas"], [(c, j[0], j[1]) for c, j in JOGOS.items()])
    gravar("mesas.csv", ["codigo_mesa", "nome_mesa", "posicao", "lugares"], [(c, *m[:3]) for c, m in MESAS.items()])
    gravar("atendentes.csv", ["codigo_atendente", "nome_atendente", "turno"],
           [(c, *a[:2]) for c, a in ATENDENTES.items()])

    achadas = do_gato.copy()
    for jogo, _ in do_gato.most_common(NAO_ACHADAS):
        achadas[jogo] -= 1
    lista = "\n".join(f"- {JOGOS[jogo][0]}: {n}" for jogo, n in sorted(achadas.items()))
    (PASTA / "envelope.txt").write_text(
        "BILHETE DE DALVA, 30 de março de 2027\n\n"
        "Segui o seu conselho e arrastei o sofá da Mesa 4. Embaixo dele, em um ninho\n"
        "feito com um guardanapo e muito pelo cinza, encontrei peças de jogos:\n\n"
        f"{lista}\n\nTotal: {achadas.total()} peças.\n\n"
        "Bispo assistiu a tudo de cima do balcão, muito ofendido.\n", encoding="utf-8", newline="\n")
    print("Arquivos criados: emprestimos.csv, jogos.csv, mesas.csv, atendentes.csv e envelope.txt.")


if __name__ == "__main__":
    main()
