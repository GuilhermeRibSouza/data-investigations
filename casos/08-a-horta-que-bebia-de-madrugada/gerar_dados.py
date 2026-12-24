"""Gera os arquivos do Caso 08.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
INICIO, FIM = datetime(2026, 10, 1), datetime(2026, 12, 1)
LEITURA_INICIAL = 183412

FALTA_DE_LUZ = datetime(2026, 11, 5, 14)  # o temporizador volta ao ajuste de fábrica
VAZAMENTO = datetime(2026, 11, 14, 10)  # uma estaca fura o cano do canteiro 4

CONTAS_ANTERIORES = [("07/2026", 23.4), ("08/2026", 24.6), ("09/2026", 24.1)]

# dia: milímetros de chuva
CHUVA = {
    date(2026, 10, 2): 12, date(2026, 10, 3): 5, date(2026, 10, 9): 18, date(2026, 10, 10): 7,
    date(2026, 10, 16): 22, date(2026, 10, 21): 9, date(2026, 10, 27): 14, date(2026, 10, 28): 4,
    date(2026, 11, 2): 16, date(2026, 11, 3): 8, date(2026, 11, 7): 21, date(2026, 11, 10): 11,
    date(2026, 11, 11): 6, date(2026, 11, 21): 19, date(2026, 11, 22): 13, date(2026, 11, 25): 9,
    date(2026, 11, 28): 24, date(2026, 11, 29): 5,
}

TEMPORIZADOR = [
    (1, "03:00", 30, "ligada", "desligada"),
    (2, "06:00", 30, "ligada", "ligada"),
]

DIARIO = [
    ("01/10/2026", "17:50", "Bento", "Reguei tudo com a mangueira. A alface está uma beleza."),
    ("05/10/2026", "09:20", "Célia", "A Rosa está de cama, com pneumonia, e vai ficar umas semanas sem "
     "vir. As mudas dela estão no canteiro 2."),
    ("10/10/2026", "10:10", "Tarsila", "Dia de chuva. Aproveitei para arrumar as ferramentas."),
    ("13/10/2026", "08:40", "Ivo", "A luz de pilha fraca do temporizador está piscando. Alguém sabe "
     "que pilha ele usa?"),
    ("17/10/2026", "10:30", "Célia", "Colheita do mês: doze cestas. Obrigada a todos!"),
    ("22/10/2026", "17:45", "Tarsila", "As mudas da Rosa estão bonitas. Quem está cuidando delas?"),
    ("26/10/2026", "05:10", "Odete", "Vi o Anselmo no portão com dois baldes. Não quis conversa."),
    ("31/10/2026", "09:00", "Bento", "Plantei coentro no canteiro 1."),
    ("04/11/2026", "05:15", "Odete", "O Anselmo de novo, com os dois baldes."),
    ("05/11/2026", "16:20", "Tarsila", "Faltou luz no bairro das 14h às 16h. Voltou sozinha."),
    ("06/11/2026", "17:55", "Bento", "Plantei quarenta mudas de alface no canteiro 5. Vão beber "
     "bastante água."),
    ("09/11/2026", "07:30", "Bento", "Os canteiros estavam encharcados logo cedo."),
    ("12/11/2026", "05:05", "Odete", "Anselmo, dois baldes, a mesma pressa."),
    ("14/11/2026", "10:15", "Célia", "Mutirão dos tomateiros: fincamos oito estacas de ferro no "
     "canteiro 4. Ficou lindo!"),
    ("17/11/2026", "16:40", "Tarsila", "Tem uma poça ao lado do canteiro 4. Deve ser da chuva."),
    ("18/11/2026", "05:10", "Odete", "Anselmo e os baldes, outra vez."),
    ("20/11/2026", "23:05", "Ivo", "Voltei para buscar o casaco. Torneiras fechadas, ninguém na horta, "
     "e o ponteiro do hidrômetro girando."),
    ("24/11/2026", "05:10", "Odete", "Quinta vez que vejo o Anselmo com os baldes."),
    ("30/11/2026", "18:00", "Célia", "Fechei o mês. Nunca gastamos tanta água."),
]

DEPOIMENTOS = [
    ("Célia Moura", "coordenadora",
     "A conta dobrou, e o dinheiro das sementes foi embora nela. Se alguém está levando água, o "
     "portão vai ter que ficar trancado, com uma chave só. Eu não queria chegar a esse ponto."),
    ("Odete Farias", "voluntária",
     "Vi o Anselmo cinco vezes, sempre antes do amanhecer, sempre com dois baldes de dez litros. "
     "Anotei tudo no diário. Quem não deve não se esconde."),
    ("Anselmo Prado", "voluntário",
     "Os baldes são meus. O que eu faço com eles é assunto meu e de mais ninguém. Mas da água da "
     "horta eu não tirei uma gota."),
    ("Bento Lacerda", "voluntário",
     "Em novembro choveu menos. Com a terra seca, a gente usa mais a mangueira. A conta sobe mesmo."),
    ("Ivo Tavares", "voluntário",
     "Esse hidrômetro ficou doido. Estava girando às onze da noite, com tudo fechado. Para mim, ele "
     "marca água que não existe."),
    ("Rui Sales", "instalador do temporizador",
     "O aparelho sai da fábrica com duas regas ligadas. Aqui, uma bastava, então desliguei a outra. "
     "Quando falta luz, é a pilha que guarda esse ajuste."),
    ("Rosa Nogueira", "voluntária, afastada por doença",
     "Passei quase dois meses de cama e achei que minhas mudas iam morrer. A Tarsila me mandou uma "
     "foto: estão enormes! Quem será que cuidou delas?"),
]


def consumo_da_hora(rng, hora):
    """Litros que passam pelo hidrômetro entre `hora` e a hora seguinte."""
    litros = 0
    if hora.hour == 6 or (hora.hour == 3 and hora > FALTA_DE_LUZ):
        litros += rng.randint(590, 610)  # o temporizador
    if hora.hour == 17 and hora.date() not in CHUVA:
        litros += rng.randint(150, 250)  # a mangueira
    if hora.hour in (8, 9, 10, 15, 16) and rng.random() < 0.3:
        litros += rng.randint(10, 50)  # lavar as mãos, as ferramentas e a colheita
    if hora == VAZAMENTO - timedelta(hours=1):
        litros = 0
    if hora >= VAZAMENTO:
        litros += rng.randint(24, 28)
    return litros


def gerar_consumos(rng):
    consumos = []
    hora = INICIO
    while hora < FIM:
        consumos.append((hora, consumo_da_hora(rng, hora)))
        hora += timedelta(hours=1)
    return consumos


def gerar_leituras(consumos):
    leitura = LEITURA_INICIAL
    leituras = [(INICIO, leitura)]
    for hora, litros in consumos:
        leitura += litros
        leituras.append((hora + timedelta(hours=1), leitura))
    return leituras


def do_mes(consumos, mes):
    return sum(litros for hora, litros in consumos if hora.month == mes)


def conferir(consumos):
    """Garante que os dados sustentam a solução e descartam as outras explicações."""
    outubro, novembro = do_mes(consumos, 10), do_mes(consumos, 11)
    assert 1.95 < novembro / outubro < 2.05, novembro / outubro

    # Antes do vazamento, a horta passa horas sem gastar nada. Depois, nenhuma.
    ultima_zerada = max(hora for hora, litros in consumos if litros == 0)
    assert ultima_zerada == VAZAMENTO - timedelta(hours=1)

    # A rega das 3h começa na madrugada seguinte à falta de luz.
    primeira = min(hora for hora, litros in consumos if hora.hour == 3 and litros > 0)
    assert primeira == datetime(2026, 11, 6, 3)

    # Os baldes não aparecem: às 5h, só o vazamento.
    vistos = [datetime.strptime(d, "%d/%m/%Y").date() for d, _, quem, _ in DIARIO if quem == "Odete"]
    assert len(vistos) == 5 and vistos[0] < date(2026, 11, 1)
    for hora, litros in consumos:
        if hora.hour == 5:
            assert litros == 0 if hora < VAZAMENTO else 24 <= litros <= 28

    # Choveu mais em novembro, e a mangueira foi menos usada.
    chuva = {mes: sum(mm for dia, mm in CHUVA.items() if dia.month == mes) for mes in (10, 11)}
    assert chuva[11] > chuva[10]
    # As alfaces de 6/11 não explicam o salto: o consumo das 17h quase não muda.
    secos = [(hora, litros) for hora, litros in consumos
             if hora.hour == 17 and hora < VAZAMENTO and hora.date() not in CHUVA]
    antes = [litros for hora, litros in secos if hora < datetime(2026, 11, 6)]
    depois = [litros for hora, litros in secos if hora >= datetime(2026, 11, 6)]
    assert sum(depois) / len(depois) - sum(antes) / len(antes) < 30
    # A poça do dia 17 não é da chuva.
    assert not any(date(2026, 11, 12) <= dia <= date(2026, 11, 20) for dia in CHUVA)


def gravar(nome, cabecalho, linhas):
    with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def main():
    consumos = gerar_consumos(random.Random(2026))
    conferir(consumos)
    contas = CONTAS_ANTERIORES + [
        (f"{mes}/2026", round(do_mes(consumos, mes) / 1000, 1)) for mes in (10, 11)]
    dias = [INICIO.date() + timedelta(days=n) for n in range((FIM - INICIO).days)]

    gravar("contas.csv", ["mes", "metros_cubicos"], contas)
    gravar("hidrometro.csv", ["data_hora", "leitura"],
           [(hora.strftime("%d/%m/%Y %H:%M"), leitura) for hora, leitura in gerar_leituras(consumos)])
    gravar("chuva.csv", ["data", "milimetros"],
           [(dia.strftime("%d/%m/%Y"), CHUVA.get(dia, 0)) for dia in dias])
    gravar("temporizador.csv", ["rega", "horario", "minutos", "de_fabrica", "na_horta"], TEMPORIZADOR)
    gravar("diario.csv", ["data", "hora", "voluntario", "anotacao"], DIARIO)
    gravar("depoimentos.csv", ["nome", "papel", "texto"], DEPOIMENTOS)
    print("Arquivos criados: contas.csv, hidrometro.csv, chuva.csv, temporizador.csv, "
          "diario.csv e depoimentos.csv")


if __name__ == "__main__":
    main()
