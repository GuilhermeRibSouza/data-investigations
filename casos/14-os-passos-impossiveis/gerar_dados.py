"""Gera os arquivos do Caso 14.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
INICIO, FIM = date(2027, 4, 5), date(2027, 5, 30)  # oito semanas, de segunda a domingo
APP_NOVO = date(2027, 5, 3)  # na quinta semana, o aplicativo mudou
CHEGADA_DO_RELOGIO = date(2027, 4, 14)
RELOGIO_FORA = (date(2027, 5, 11), date(2027, 5, 13))  # voltou para a casa do cliente
BATIDAS = 120  # do pêndulo, por minuto
CHUVA = {date(2027, 4, d) for d in (8, 9, 17, 20, 21, 29)} | {date(2027, 5, d) for d in (4, 5, 12, 16, 19, 20, 27, 28)}
SEMENTE = 13  # uma sorte em que as comparações ficam claras

DIAS = ["1 seg", "2 ter", "3 qua", "4 qui", "5 sex", "6 sáb", "7 dom"]
NAIR, EVALDO, DAVI, BRUNA, REGINA = "P07", "P23", "P15", "P31", "P12"
# nome, idade, bairro, ocupação, ritmo típico (passos por minuto), caminhadas por dia, faz passeios longos
PESSOAS = """Alice Moura,34,Centro,dentista,102,2,1|Benedito Reis,66,Praia,pescador,94,2,1|Carla Nunes,41,Vila Nova,costureira,99,1,0
Celso Braga,52,Coqueiral,pedreiro,101,3,0|Cida Rocha,58,Morro do Farol,feirante,97,3,1|Diego Matos,27,Praia,surfista,108,2,1
Nair Lopes,78,Morro do Farol,cozinheira de marmitas,92,5,0|Edite Campos,63,Centro,professora aposentada,95,2,1|Fábio Leal,38,Centro,bancário,106,1,1
Gilda Torres,49,Vila Nova,enfermeira,104,3,0|Hélio Prado,71,Coqueiral,músico,88,1,0|Regina Alves,36,Centro,professora de academia,107,2,1
Iara Pinto,30,Praia,bióloga,103,2,1|Jairo Melo,45,Vila Nova,motorista,98,1,0|Davi Castro,24,Coqueiral,corredor,158,1,1
Juliana Dias,33,Centro,arquiteta,105,2,0|Kátia Ramos,55,Morro do Farol,cabeleireira,96,2,1|Lauro Vieira,60,Praia,garçom,100,3,0
Leila Costa,43,Coqueiral,jornalista,104,1,1|Márcio Luz,39,Vila Nova,eletricista,103,2,0|Marta Freitas,68,Centro,florista,91,2,1
Nelson Barros,57,Praia,barqueiro,95,2,1|Evaldo Pires,61,Centro,relojoeiro,97,2,0|Neide Cunha,46,Morro do Farol,padeira,101,2,0
Otto Farias,29,Vila Nova,programador,109,1,1|Paula Rios,37,Coqueiral,veterinária,106,2,1|Raul Teles,64,Praia,vigia,93,3,0
Rita Gomes,50,Centro,contadora,100,1,1|Sandra Melo,42,Vila Nova,fotógrafa,103,2,1|Sérgio Paiva,59,Morro do Farol,carteiro,105,3,0
Bruna Lins,26,Praia,triatleta,150,1,1|Tânia Porto,47,Coqueiral,advogada,102,1,0|Tomé Araújo,73,Morro do Farol,marceneiro,87,2,0
Vera Duarte,53,Centro,bibliotecária,98,2,1|Vitor Sales,31,Vila Nova,mecânico,107,1,0|Wanda Peixoto,69,Praia,doceira,89,2,0
Yara Brito,28,Coqueiral,estudante,110,2,1|Zeca Fontes,56,Morro do Farol,jardineiro,99,3,1|Zilda Matias,75,Vila Nova,tricoteira,86,1,0
Ângela Serra,40,Praia,guia de turismo,104,3,1"""
PARTICIPANTES = {f"P{n:02d}": (*p[:1], int(p[1]), *p[2:4], int(p[4]), int(p[5]), p[6] == "1")
                 for n, p in enumerate((x.split(",") for x in PESSOAS.replace("\n", "|").split("|")), 1)}


def escrever(rng, codigo):
    """O código, do jeito que as pessoas digitam."""
    return rng.choices([codigo, codigo.lower(), f" {codigo}", f"{codigo} "], [70, 14, 8, 8])[0]


def gerar(rng):
    """Devolve as caminhadas reais: (pessoa, dia, início, minutos, passos, metros, é do pêndulo?)."""
    caminhadas = []

    def anotar(pessoa, dia, hora, minutos, ritmo, pendulo=False):
        passos = round(minutos * ritmo)
        passada = 0.68 if pendulo else rng.uniform(0.6, 0.76)
        caminhadas.append((pessoa, dia, f"{hora:02d}h{rng.randint(0, 59):02d}", minutos, passos, round(passos * passada), pendulo))

    dia = INICIO
    while dia <= FIM:
        chove = dia in CHUVA
        for pessoa, (_, _, _, _, ritmo, vezes, longos) in PARTICIPANTES.items():
            animo = 0.93 if pessoa == NAIR else 0.8
            if chove and pessoa != REGINA:  # ela caminha na esteira
                animo *= 0.4
            horas = [6, 8, 11, 13, 16] if pessoa == NAIR else rng.sample([6, 7, 17, 18, 19], vezes)
            for hora in horas:
                if rng.random() < animo:
                    minutos = rng.randint(30, 50) if pessoa == NAIR else rng.randint(15, 48)
                    if pessoa in (DAVI, BRUNA) or (longos and dia.weekday() >= 5 and rng.random() < 0.5):
                        minutos = rng.randint(50, 105)
                    anotar(pessoa, dia, hora, minutos, ritmo * rng.uniform(0.92, 1.08))
            if pessoa == NAIR and dia.weekday() == 4:
                anotar(pessoa, dia, 20, rng.randint(80, 120), rng.uniform(98, 116))  # forró, com chuva ou sem
            if pessoa == EVALDO and dia >= CHEGADA_DO_RELOGIO and not RELOGIO_FORA[0] <= dia <= RELOGIO_FORA[1]:
                anotar(pessoa, dia, rng.randint(9, 13), rng.randint(130, 180), BATIDAS, True)
        dia += timedelta(days=1)
    return caminhadas


def sujar(rng, caminhadas):
    """Transforma as caminhadas no que cada aplicativo exportou, com envios repetidos."""
    antigo, novo = [], []
    for c in caminhadas:
        envios = 1 + (rng.random() < (0.3 if c[0] == NAIR else 0.015))
        for _ in range(envios):
            codigo = escrever(rng, c[0])
            (novo if c[1] >= APP_NOVO else antigo).append((codigo, *c[1:6]))
    for n in range(6):  # testes de quem instalou o aplicativo
        novo.append(("TESTE", APP_NOVO, f"00h{n * 7:02d}", 10, 1000, 700))
    for lista in (antigo, novo):
        rng.shuffle(lista)
        lista.sort(key=lambda x: x[1])
    return antigo, novo


def conferir(caminhadas, antigo, novo):
    """Garante que cada pista sustenta a solução e que dona Nair pode ser inocentada."""
    def total(linhas):
        soma = Counter()
        for x in linhas:
            soma[x[0].strip().upper()] += x[4]
        return soma

    sujo, limpo = total([x for x in antigo + novo if x[0] != "TESTE"]), total(caminhadas)
    honesto = total([x for x in caminhadas if not x[6]])
    assert len(sujo) == 40 and len({(x[0], x[1], x[2]) for x in caminhadas}) == len(caminhadas)

    # Antes da limpeza, Nair lidera. Depois, Evaldo. Sem o pêndulo, Nair, com folga.
    assert [p for p, _ in sujo.most_common(2)] == [NAIR, EVALDO] and sujo[NAIR] > 1.06 * sujo[EVALDO]
    assert [p for p, _ in limpo.most_common(2)] == [EVALDO, NAIR] and limpo[EVALDO] > 1.05 * limpo[NAIR]
    assert honesto.most_common(1)[0][0] == NAIR and honesto[NAIR] > 1.3 * honesto.most_common(2)[1][1]
    assert sorted(honesto, key=honesto.get, reverse=True).index(EVALDO) >= 15

    # Tirar as repetições antes de arrumar os códigos deixa sobras.
    cruas = {(x[0], x[1], x[2]) for x in antigo + novo if x[0] != "TESTE"}
    assert len(cruas) > len(caminhadas) + 20

    # Na chuva, todos andam bem menos, menos Evaldo e Regina, que caminha na esteira.
    por_dia = defaultdict(lambda: [0, 0])
    for x in caminhadas:
        por_dia[x[0]][x[1] in CHUVA] += x[4]
    dias = (FIM - INICIO).days + 1
    razao = {p: (chuva / len(CHUVA)) / (seco / (dias - len(CHUVA))) for p, (seco, chuva) in por_dia.items()}
    assert set(sorted(razao, key=razao.get)[-2:]) == {EVALDO, REGINA} and razao[NAIR] < 0.6
    assert min(razao[EVALDO], razao[REGINA]) > 0.75 and sorted(razao.values())[-3] < 0.7

    # Entre as caminhadas de duas horas, só as de Evaldo têm sempre o mesmo ritmo.
    ritmos = defaultdict(list)
    for x in caminhadas:
        if x[3] >= 60:
            ritmos[x[0]].append(x[4] / x[3])
    assert max(ritmos[EVALDO]) == min(ritmos[EVALDO]) == BATIDAS and len(ritmos[EVALDO]) == 44
    assert all(max(r) - min(r) > 5 for p, r in ritmos.items() if p != EVALDO and len(r) >= 5)
    assert sum(len(r) >= 5 for r in ritmos.values()) >= 15
    assert not any(x[4] == BATIDAS * x[3] for x in caminhadas if not x[6])

    # Nos três dias sem o relógio, Evaldo continua andando, como sempre.
    fora = [x for x in caminhadas if x[0] == EVALDO and RELOGIO_FORA[0] <= x[1] <= RELOGIO_FORA[1]]
    assert len({x[1] for x in fora}) == 3


def main():
    rng = random.Random(SEMENTE)
    caminhadas = gerar(rng)
    antigo, novo = sujar(rng, caminhadas)
    conferir(caminhadas, antigo, novo)

    def gravar(nome, cabecalho, dados):
        with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, lineterminator="\n")
            escritor.writerow(cabecalho)
            escritor.writerows(dados)

    gravar("app_antigo.csv", ["registro", "participante", "data", "inicio", "minutos", "passos", "metros"],
           [(f"A{n:04d}", *x) for n, x in enumerate(antigo, 1)])
    gravar("app_novo.csv", ["registro", "codigo", "data", "inicio", "segundos", "passos", "metros"],
           [(f"N{n:04d}", *x[:3], x[3] * 60, *x[4:]) for n, x in enumerate(novo, 1)])
    gravar("participantes.csv", ["pessoa", "nome", "idade", "bairro", "ocupacao"],
           [(codigo, *p[:4]) for codigo, p in PARTICIPANTES.items()])
    todos = [INICIO + timedelta(days=n) for n in range((FIM - INICIO).days + 1)]
    gravar("dias.csv", ["dia", "semana", "dia_semana", "tempo"],
           [(d, f"S{n // 7 + 1}", DIAS[d.weekday()], "chuva" if d in CHUVA else "seco") for n, d in enumerate(todos)])

    (PASTA / "prova_lacrada.txt").write_text(
        "RELOJOARIA PIRES\nFicha de conserto 0312\n\n"
        "Peça: relógio de parede, com pêndulo\n"
        "Cliente: Hotel Farol\n"
        "Entrada: 14 de abril de 2027\n"
        f"Defeito: atrasava. Regulado para {BATIDAS} batidas por minuto.\n"
        "Devolvido ao cliente: 11 de maio, de manhã cedo\n"
        "Voltou para a oficina: 13 de maio, no fim do dia\n\n"
        "Observação, com a letra da recepcionista do hotel:\n"
        "\"O tique-taque está certinho, obrigada. Só trouxemos de volta porque ficou um\n"
        "aparelhinho amarrado no pêndulo. É do senhor? Ele não para de contar.\"\n", encoding="utf-8", newline="\n")
    print("Arquivos criados: app_antigo.csv, app_novo.csv, participantes.csv, dias.csv e prova_lacrada.txt.")


if __name__ == "__main__":
    main()
