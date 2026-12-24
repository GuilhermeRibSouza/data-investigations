"""Gera os arquivos do Caso 11.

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
INICIO, FIM = date(2026, 10, 5), date(2026, 12, 12)  # dez semanas, de segunda a sábado
CARTAZ = date(2026, 11, 9)  # a partir daqui, a hidroginástica acha que o picolé está incluído
FOLGA_DE_NINA = date(2026, 11, 26)  # Otto cobre, e os picolés somem do mesmo jeito
AULA_CANCELADA = date(2026, 12, 1)  # Nina está lá, e nada some
PRECO = 4
ESQUECIDOS = 0.022  # em qualquer dia, alguém se esquece de pagar

DIAS = ["1 seg", "2 ter", "3 qua", "4 qui", "5 sex", "6 sáb"]
SABORES = {"coco": 30, "limão": 22, "uva": 18, "morango": 17, "maracujá": 13}
MOVIMENTO = {9: 1, 10: 2, 11: 2, 12: 1, 13: 1, 14: 2, 15: 3, 16: 3, 17: 2}  # peso de cada hora

MURAL = """MURAL DA PISCINA

O que está pendurado hoje, na ordem em que aparece:

1. "Proibido correr na borda da piscina."
2. "Tome uma ducha antes de entrar na água."
3. "Colônia de férias: picolé de uva incluído na aula!"
4. "Achou uma touca? Deixe na portaria."

Os cartazes 1, 2 e 4 são de sempre. O 3 estava no depósito e foi pendurado
por Beto na segunda-feira, 9 de novembro de 2026.
"""


def monitor(dia):
    if dia == FOLGA_DE_NINA:
        return "Otto"
    return {1: "Nina", 3: "Nina", 5: "Sofia"}.get(dia.weekday(), "Otto")


def atividade(dia, hora):
    semana = dia.weekday()
    if hora == 10 and semana != 5 or hora == 9 and semana == 5:
        return "natação infantil"
    if semana in (1, 3):
        if hora == 15 and dia != AULA_CANCELADA:
            return "hidroginástica"
        if hora == 17:
            return "treino da equipe"
    elif semana != 5 and hora == 15:
        return "natação adulta"
    return "livre"


def gerar(rng):
    """Devolve (data, hora, sabor, pago) de cada picolé retirado."""
    linhas = []
    dia = INICIO
    while dia <= FIM:
        if dia.weekday() != 6:
            sabado = dia.weekday() == 5
            for _ in range(rng.randint(52, 68) if sabado else rng.randint(13, 21)):
                hora = rng.choices(list(MOVIMENTO), MOVIMENTO.values())[0]
                if atividade(dia, hora) == "hidroginástica" and rng.random() < 0.7:
                    hora = 16  # a turma quase não comprava picolés
                sabor = rng.choices(list(SABORES), SABORES.values())[0]
                linhas.append((dia, hora, sabor, "não" if rng.random() < ESQUECIDOS else "sim"))
            if dia >= CARTAZ and atividade(dia, 15) == "hidroginástica":
                linhas += [(dia, 15, "uva", "não")] * rng.randint(11, 14)
        dia += timedelta(days=1)
    return sorted(linhas)


def conferir(linhas):
    """Garante que cada pista sustenta a solução e que Nina pode ser inocentada."""
    fiado = [linha for linha in linhas if linha[3] == "não"]
    da_turma = [x for x in fiado if atividade(x[0], x[1]) == "hidroginástica" and x[0] >= CARTAZ]
    resto = [x for x in fiado if x not in da_turma]

    # O salto começa na semana do cartaz.
    semanas = Counter((x[0] - INICIO).days // 7 for x in fiado)
    assert max(semanas[n] for n in range(5)) * 2 < min(semanas[n] for n in range(5, 10))
    # Sábado é o dia com mais picolés, mas não o com mais picolés sem pagamento.
    assert Counter(x[0].weekday() for x in linhas).most_common(1)[0][0] == 5
    assert {d for d, _ in Counter(x[0].weekday() for x in fiado).most_common(2)} == {1, 3}
    # Uva só lidera entre os não pagos.
    assert Counter(x[2] for x in linhas if x[3] == "sim").most_common(1)[0][0] == "coco"
    assert Counter(x[2] for x in fiado).most_common(1)[0][0] == "uva"
    # Sem a turma, Nina é igual aos outros.
    taxas = {}
    for nome in ("Nina", "Otto", "Sofia"):
        total = sum(monitor(x[0]) == nome for x in linhas) - sum(monitor(x[0]) == nome for x in da_turma)
        taxas[nome] = sum(monitor(x[0]) == nome for x in resto) / total
    assert max(taxas.values()) < 0.035 and max(taxas.values()) - min(taxas.values()) < 0.015, taxas
    # Os dois dias que separam Nina da turma.
    por_dia = Counter(x[0] for x in fiado)
    assert por_dia[FOLGA_DE_NINA] >= 11 and por_dia[AULA_CANCELADA] <= 1


def main():
    linhas = gerar(random.Random(11))
    conferir(linhas)
    with open(PASTA / "picoles.csv", "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(["picole", "data", "semana", "dia", "hora", "sabor", "valor", "pago", "atividade", "monitor"])
        for n, (dia, hora, sabor, pago) in enumerate(linhas, 1):
            segunda = dia - timedelta(days=dia.weekday())
            escritor.writerow([f"P{n:04d}", dia, segunda, DIAS[dia.weekday()], f"{hora:02d}h", sabor, PRECO, pago,
                               atividade(dia, hora), monitor(dia)])
    (PASTA / "mural.txt").write_text(MURAL, encoding="utf-8", newline="\n")
    print("Arquivos criados: picoles.csv e mural.txt.")


if __name__ == "__main__":
    main()
