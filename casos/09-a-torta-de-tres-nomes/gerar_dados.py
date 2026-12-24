"""Gera os arquivos do Caso 09.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
import random
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
DIAS = {"SEX": datetime(2026, 10, 9), "SAB": datetime(2026, 10, 10), "DOM": datetime(2026, 10, 11)}
ABERTURA, ENCERRAMENTO = 10 * 60, 17 * 60  # em minutos
LENTIDAO = (14 * 60, 16 * 60)  # sábado, com a internet lenta

INSCRICOES = [
    (1, "Dorothy Hayes", "Maçã com canela"),
    (2, "Frank Cole", "Noz-pecã"),
    (3, "Ruth Ellison", "Pêssego com gengibre"),
    (4, "June Ellis", "Pêssego com creme"),
    (5, "Dorothea Hays", "Maçã com caramelo"),
    (6, "Sam Porter", "Abóbora com especiarias"),
    (7, "Lucille Grant", "Limão com merengue"),
    (8, "Henry Wu", "Cereja"),
    (9, "Beatriz Lima", "Banana com canela"),
    (10, "Nora Fields", "Mirtilo"),
]

# número da torta: quantos eleitores escreveram cada nome (zero é o voto sem dono)
ESCRITAS = {
    1: {"Maçã com canela": 113, "Maca com canela": 5, "Torta de maçã com canela": 6},
    2: {"Noz-pecã": 116, "Noz pecã": 4, "Torta de noz-pecã": 3},
    3: {"Pêssego com gengibre": 43, "Pessego com gengibre": 4, "Pêssego da biblioteca": 46,
        "Pessego da biblioteca": 3, "Torta da Ruth": 35},
    4: {"Pêssego com creme": 45, "Torta de pêssego com creme": 3},
    5: {"Maçã com caramelo": 52, "Maca com caramelo": 5},
    6: {"Abóbora com especiarias": 74, "Abobora com especiarias": 5, "Torta de abóbora com especiarias": 4},
    7: {"Limão com merengue": 67, "Limao com merengue": 4, "Torta de limão com merengue": 3},
    8: {"Cereja": 62, "Torta de cereja": 4},
    9: {"Banana com canela": 67, "Torta de banana com canela": 4},
    10: {"Mirtilo": 50, "Torta de mirtilo": 2},
    0: {"Pêssego": 5},
}

# número da torta: (votos no tablet durante a lentidão, quantos deles foram enviados de novo)
NA_LENTIDAO = {1: (32, 19), 2: (18, 11), 3: (8, 5), 4: (3, 2), 5: (4, 2), 6: (6, 4), 7: (5, 3),
               8: (4, 2), 9: (4, 3), 10: (3, 1), 0: (0, 0)}

# quem votou no tablet e no papel: (torta do primeiro voto, torta do segundo, origem do primeiro)
DUAS_VEZES = [(3, 1, "tablet"), (3, 2, "tablet"), (6, 1, "tablet"), (9, 8, "tablet"),
              (1, 7, "papel"), (2, 2, "papel")]

ANOTACOES = [
    ("sexta", "09:55", "A torta número 3 chegou sem placa. Fiz uma à mão: 'Pêssego da biblioteca', porque o "
     "dinheiro das fatias vai para a reforma de lá."),
    ("sexta", "10:00", "Votação aberta. Cada visitante recebe uma cédula com código, que só vale no dia."),
    ("sexta", "17:00", "Mesa fechada. Urna e tablet trancados no armário."),
    ("sábado", "10:50", "Chegou a placa oficial da número 3. Coloquei ao lado da minha."),
    ("sábado", "14:00", "A internet ficou lenta. O botão 'Enviar' demora a responder, e muita gente aperta de novo."),
    ("sábado", "14:05", "Walter subiu ao palco para apresentar o concurso de abóboras gigantes."),
    ("sábado", "14:20", "O coral inteiro da Dorothy veio provar a torta dela. Fila no tablet."),
    ("sábado", "16:00", "A internet voltou ao normal. Walter desceu do palco agora, sem voz."),
    ("domingo", "12:30", "Mais um visitante votou no tablet e depois pôs a ficha na urna. Expliquei que só vale "
     "o primeiro voto."),
    ("domingo", "17:00", "Votação encerrada. Lacrei a urna, desliguei o tablet e entreguei tudo a Walter."),
]

DEPOIMENTOS = [
    ("Frank Cole", "segundo lugar",
     "Perdi por quatro votos. Fui olhar a planilha e achei votos de novembro. A feira acabou em 11 de "
     "outubro! Alguém acrescentou votos depois, e só o Walter ficou com os arquivos."),
    ("Walter Boone", "responsável pela apuração",
     "Sou amigo da Dorothy há 30 anos, e todo mundo sabe disso. Somei o que estava escrito. Só juntei "
     "os nomes que mudavam em letra maiúscula ou espaço. Vi outros parecidos mais abaixo na lista, "
     "mas não cabia a mim decidir o que era a mesma torta."),
    ("Dorothy Hayes", "primeiro lugar",
     "Se eu ganhei com voto errado, não quero a fita azul. E, se o Walter fez a conta, ele fez direito."),
    ("Helena Duarte", "voluntária da mesa de votação",
     "Fiquei na mesa os três dias, da abertura ao encerramento. Anotei tudo o que me pareceu fora do comum."),
    ("Marian Doyle", "bibliotecária",
     "Os visitantes me perguntavam onde ficava a torta da Ruth, e eu mandava todos para a mesa número 3. "
     "Cada fatia ajuda a pagar o nosso telhado."),
    ("June Ellis", "concorrente",
     "Havia duas tortas de pêssego. A minha é a de creme. Se alguém escreveu só 'pêssego', nem eu sei "
     "dizer de qual gostou."),
    ("Dorothea Hays", "concorrente",
     "Vivem me confundindo com a Dorothy. Não somos parentes, e a minha torta leva caramelo."),
    ("Ruth Ellison", "concorrente",
     "Nem fui ver o resultado. Vendi todas as fatias, e o telhado da biblioteca já tem metade do dinheiro."),
]


def baguncar(rng, texto):
    """Muda só maiúsculas e espaços, como acontece quando cada um digita do seu jeito."""
    sorteio = rng.random()
    if sorteio < 0.15:
        texto = texto.lower()
    elif sorteio < 0.22:
        texto = texto.upper()
    sorteio = rng.random()
    if sorteio < 0.08:
        texto += " "
    elif sorteio < 0.12:
        texto = " " + texto
    elif sorteio < 0.16:
        texto = texto.replace(" ", "  ")
    return texto


def gerar_votos(rng):
    """Devolve (código, momento, origem, torta, texto) de todos os envios, repetidos ou não."""
    primeiros = []
    for torta, escritas in ESCRITAS.items():
        textos = [nome for nome, vezes in escritas.items() for _ in range(vezes)]
        rng.shuffle(textos)
        na_lentidao, repetidos = NA_LENTIDAO[torta]
        for i, texto in enumerate(textos):
            if i < na_lentidao:
                dia, origem, minuto = "SAB", "tablet", rng.randrange(*LENTIDAO)
            else:
                dia = rng.choices(["SEX", "SAB", "DOM"], [30, 25, 45])[0]
                origem = rng.choice(["papel", "tablet"])
                minuto = rng.randrange(ABERTURA, ENCERRAMENTO - 30)
                if dia == "SAB" and origem == "tablet" and LENTIDAO[0] <= minuto < LENTIDAO[1]:
                    origem = "papel"
            primeiros.append({"dia": dia, "minuto": minuto, "origem": origem, "torta": torta,
                              "texto": baguncar(rng, texto), "repetir": i < repetidos})

    # Os códigos seguem a ordem de chegada, com falhas de quem não votou.
    primeiros.sort(key=lambda v: (list(DIAS).index(v["dia"]), v["minuto"]))
    numero = Counter()
    for voto in primeiros:
        numero[voto["dia"]] += rng.choice([1, 1, 1, 2])
        voto["codigo"] = f"{voto['dia']}-{numero[voto['dia']]:04d}"

    envios = [(v["codigo"], v["dia"], v["minuto"], v["origem"], v["torta"], v["texto"]) for v in primeiros]
    for v in primeiros:
        if v["repetir"]:
            envios.append((v["codigo"], v["dia"], v["minuto"] + rng.choice([0, 1, 1, 2]), "tablet",
                           v["torta"], v["texto"]))

    usados = set()
    oficiais = {numero: nome for numero, _, nome in INSCRICOES}
    for primeira, segunda, origem in DUAS_VEZES:
        voto = rng.choice([v for v in primeiros if v["torta"] == primeira and v["origem"] == origem
                           and not v["repetir"] and v["codigo"] not in usados])
        usados.add(voto["codigo"])
        envios.append((voto["codigo"], voto["dia"], voto["minuto"] + rng.randint(4, 25),
                       "papel" if origem == "tablet" else "tablet", segunda, oficiais[segunda]))

    return [(codigo, DIAS[dia] + timedelta(minutes=minuto), origem, torta, texto)
            for codigo, dia, minuto, origem, torta, texto in envios]


def simplificar(texto):
    return " ".join(texto.lower().split())


def apurar_como_walter(votos):
    return Counter(simplificar(texto) for *_, texto in votos).most_common()


def sem_repetidos(votos):
    vistos = {}
    for voto in sorted(votos, key=lambda v: v[1]):
        vistos.setdefault(voto[0], voto)
    return list(vistos.values())


def conferir(votos):
    """Garante que os dados sustentam a solução e que uma correção sozinha não basta."""
    oficial = apurar_como_walter(votos)
    assert oficial[0][0] == "maçã com canela" and oficial[1][0] == "noz-pecã"
    assert oficial[0][1] - oficial[1][1] == 4, oficial[:3]
    assert not any("pêssego" in nome or "ruth" in nome for nome, _ in oficial[:5])

    # Só tirar as repetições dá a vitória a Frank. Só juntar os nomes mantém Dorothy na frente.
    limpos = sem_repetidos(votos)
    assert apurar_como_walter(limpos)[0][0] == "noz-pecã"
    so_nomes = Counter(voto[3] for voto in votos).most_common()
    assert so_nomes[0][0] == 1 and so_nomes[0][1] > so_nomes[1][1]

    # Com as duas correções, Ruth vence por mais que os votos sem dono.
    final = Counter(voto[3] for voto in limpos).most_common()
    assert final[0][0] == 3 and final[1][0] == 1
    assert final[0][1] - final[1][1] > dict(final)[0], final

    # Todos os votos são do período da votação, e o código confirma o dia.
    for codigo, momento, *_ in votos:
        assert DIAS[codigo[:3]].date() == momento.date()
        assert ABERTURA <= momento.hour * 60 + momento.minute <= ENCERRAMENTO

    # Os envios repetidos no tablet são todos do período de internet lenta.
    por_tablet = Counter(codigo for codigo, _, origem, *_ in votos if origem == "tablet")
    for codigo, momento, origem, *_ in votos:
        if origem == "tablet" and por_tablet[codigo] > 1:
            assert codigo[:3] == "SAB" and 14 <= momento.hour <= 16


def gravar(nome, cabecalho, linhas):
    with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def main():
    rng = random.Random(2026)
    votos = gerar_votos(rng)
    conferir(votos)

    # As fichas saíram da urna fora de ordem. O tablet grava em ordem de chegada.
    papel = [voto for voto in votos if voto[2] == "papel"]
    rng.shuffle(papel)
    tablet = sorted((voto for voto in votos if voto[2] == "tablet"), key=lambda v: v[1])

    gravar("votos_papel.csv", ["cedula", "data_hora", "torta"],
           [(c, momento.strftime("%m/%d/%Y %H:%M"), texto) for c, momento, _, _, texto in papel])
    gravar("votos_tablet.csv", ["codigo", "enviado_em", "voto"],
           [(c, momento.strftime("%d/%m/%Y %H:%M"), texto) for c, momento, _, _, texto in tablet])
    gravar("inscricoes.csv", ["numero", "concorrente", "torta"], INSCRICOES)
    gravar("resultado.csv", ["torta", "votos"], apurar_como_walter(votos)[:5])
    gravar("anotacoes.csv", ["dia", "hora", "anotacao"], ANOTACOES)
    gravar("depoimentos.csv", ["nome", "papel", "texto"], DEPOIMENTOS)
    print("Arquivos criados: votos_papel.csv, votos_tablet.csv, inscricoes.csv, resultado.csv, "
          "anotacoes.csv e depoimentos.csv")


if __name__ == "__main__":
    main()
