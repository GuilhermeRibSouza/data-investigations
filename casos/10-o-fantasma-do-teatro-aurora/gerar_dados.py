"""Gera os arquivos do Caso 10.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

PASTA = Path(__file__).parent
INICIO, FIM = date(2026, 9, 1), date(2026, 11, 22)
DIAS = [INICIO + timedelta(days=n) for n in range((FIM - INICIO).days + 1)]

TOMADA = date(2026, 10, 5)  # a pianola passa a dividir a tomada do desumidificador
SENSOR_NOVO = datetime(2026, 10, 13, 11)  # mede em Celsius, mas é convertido como Fahrenheit
NOTICIA = date(2026, 10, 29)
OFICINA = (date(2026, 11, 16), date(2026, 11, 17))  # noites sem o mecanismo da pianola
LIMITE = 70
ROLO = 12  # minutos


def dias(mes, *numeros):
    return [date(2026, mes, n) for n in numeros]


# Uma "noite" leva a data em que o plantão começa, às 22h.
UMIDAS_ANTES = dias(9, 4, 5, 12, 13, 19, 20, 27, 28) + dias(10, 2)
UMIDAS_DEPOIS = (dias(10, 5, 6, 7, 9, 10, 12, 14, 15, 19, 24, 25, 28, 30, 31)
                 + dias(11, 3, 7, 8, 13, 14, 16, 17, 18, 20))
SEM_EXPLICACAO = date(2026, 11, 1)  # passa um pouco do limite, e a pianola não toca
FOLGAS_EXTRAS = dias(9, 7) + dias(10, 18) + dias(11, 2)  # além das quartas-feiras

# noite: (entrada no ateliê, início e fim da música, saída do ateliê, nome no caderno)
NOITES_DE_IRIS = {
    date(2026, 10, 21): ("23:31", "23:38", "00:12", "00:15", "Íris"),
    date(2026, 11, 4): ("00:18", "00:25", "01:06", "01:11", "I. M."),
    date(2026, 11, 12): ("23:44", "23:52", "00:20", "00:26", "iris moura"),
}
CHAVE_ESQUECIDA = dias(10, 8) + dias(11, 17)  # voltou no dia seguinte, sem música de Íris

# Alguém ficou até tarde, mas não houve música: porta aberta não é prova de nada.
PORTAS_SEM_MUSICA = [
    (date(2026, 9, 11), "22:41", "palco"), (date(2026, 9, 24), "23:05", "palco"),
    (date(2026, 10, 8), "22:20", "ateliê"), (date(2026, 10, 8), "23:10", "ateliê"),
    (date(2026, 10, 22), "00:40", "palco"), (date(2026, 11, 10), "01:15", "palco"),
    (date(2026, 11, 17), "23:48", "ateliê"),
]

MANUTENCAO = [
    ("08/09/2026", "Davi", "Troquei seis lâmpadas da plateia."),
    ("22/09/2026", "Genaro", "Afinação anual do piano. Pus um rolo novo no mecanismo."),
    ("30/09/2026", "Davi", "Mancha de mofo atrás do palco. Pedi um desumidificador."),
    ("05/10/2026", "Davi", "Instalei o desumidificador em uma tomada automática, que lê a umidade do sensor do "
     "palco e só libera energia da meia-noite às 5h, acima de 70%. Atrás do palco só havia uma tomada, já "
     "ocupada. Usei um T."),
    ("13/10/2026", "Davi", "O sensor de clima do palco queimou. Pus um novo, às 11h. O programa o reconheceu na hora."),
    ("20/10/2026", "Davi", "Medi o palco às 15h com o termômetro de mão: 22 °C."),
    ("27/10/2026", "Davi", "Lubrifiquei as dobradiças da porta da rua."),
    ("09/11/2026", "Davi", "Troquei a fechadura do depósito."),
    ("16/11/2026", "Genaro", "O rolo do piano estava pulando notas. Levei o mecanismo para a oficina."),
    ("18/11/2026", "Genaro", "Mecanismo de volta no lugar, às 15h. Ficou novo."),
]

COMPRAS = [
    ("12/03/2024", "Sensor de clima TF-10 (envia em °F)", 2), ("12/03/2024", "Programa de clima para TF-10", 1),
    ("03/09/2026", "Lâmpada", 12), ("10/09/2026", "Tecido de algodão (metros)", 30),
    ("18/09/2026", "Linha branca (carretéis)", 20), ("21/09/2026", "Rolo de música para piano", 1),
    ("02/10/2026", "Desumidificador", 1), ("02/10/2026", "Tomada automática", 1),
    ("08/10/2026", "Tinta para cenário (litros)", 18), ("13/10/2026", "Sensor de clima TC-20 (envia em °C)", 1),
    ("23/10/2026", "Papel para cartazes (folhas)", 200), ("30/10/2026", "Lanterna", 10),
    ("06/11/2026", "Fechadura", 1), ("13/11/2026", "Tecido de veludo (metros)", 12),
]

DEPOIMENTOS = [
    ("Otília Campos", "presidente do conselho",
     "Das 24 noites em que o piano tocou, o Benício estava de plantão em 18. São três em cada quatro. Ele "
     "sempre disse que faria qualquer coisa para o teatro não fechar."),
    ("Benício Rocha", "porteiro da noite",
     "Quarenta anos nesta porta. Nunca toquei naquele piano. Já ouvi coisas bonitas vindo do palco, sim, e "
     "algumas não me cabe contar."),
    ("Tadeu Lins", "porteiro substituto",
     "Cubro as folgas. O Benício só me deu um conselho: se a música parar e recomeçar no meio, deixe quem "
     "estiver lá em paz."),
    ("Genaro Pires", "afinador",
     "Todo mundo diz 'piano', mas aquilo é uma pianola. Basta o motor receber energia para ela tocar o rolo "
     "inteiro, sem errar uma nota. Doze minutos, e para. Também dá para tocar com as mãos."),
    ("Davi Nunes", "técnico",
     "O frio do palco é de arrepiar no computador. Subi lá várias vezes e nunca precisei de casaco. Vai ver "
     "que o fantasma não gosta de mim."),
    ("Lorena Dias", "jornalista",
     "Publiquei a reportagem em 29 de outubro, com o título 'A mulher de branco do Aurora'. Nunca "
     "vendemos tanto jornal."),
    ("Íris Moura", "costureira",
     "Quando há figurino para entregar, fico até mais tarde. Fantasma, nunca vi. Quem toca de madrugada deve "
     "ter os seus motivos para não tocar de dia."),
    ("Irineu Matos", "cenógrafo",
     "De 2 a 8 de novembro, montei um cenário em outra cidade. Voltei, e só se falava em fantasma."),
]

EQUIPE = {
    "Irineu": ["Irineu", "irineu", "Irineu Matos", "I. M.", "Irineu "],
    "Davi": ["Davi", "davi", "Davi Nunes", " Davi"],
    "Tarcísio": ["Tarcísio", "Tarcisio", "TARCÍSIO"],
    "Íris": ["Íris", "Iris", "íris", "Íris Moura", "ÍRIS ", "iris moura"],
}

VISITANTES = ["Alba", "Bruno", "Cátia", "Diego", "Elza", "Fábio", "Gina", "Hugo", "Inês", "Jair", "Kátia",
              "Leandro", "Marta", "Nélio", "Olga", "Paulo", "Rute", "Sílvio", "Tânia", "Ugo", "Vera", "Wagner",
              "Yara", "Zeca", "Cida", "Edu", "Lia", "Nando", "Rosana", "Téo"]
VI_O_VULTO = [
    "Vi a mulher de branco perto da cortina.", "Uma mulher de branco atravessou o palco!",
    "Minha filha viu a mulher de branco na coxia.", "Era ela, a mulher de branco, igual à do jornal.",
    "Um vulto de branco no fundo do palco. Arrepiei.", "A mulher de branco olhou para mim.",
]
SENTIU = [
    "Senti um frio na nuca assim que as luzes se apagaram.", "Ouvi passos, mas não vi ninguém.",
    "Não vi nada, mas adorei a visita.", "O guia mostrou a temperatura no computador. Menos seis!",
]


def as_horas(dia, texto):
    """Horário de uma noite: antes do meio-dia, já é o dia seguinte."""
    hora, minuto = map(int, texto.split(":"))
    return datetime(dia.year, dia.month, dia.day, hora, minuto) + timedelta(days=1 if hora < 12 else 0)


def gerar_clima(rng):
    """Devolve as leituras de hora em hora, já como o programa mostra."""
    leituras = []
    calor = 0.0
    umidas = set(UMIDAS_ANTES + UMIDAS_DEPOIS)
    for dia in DIAS:
        calor = 0.7 * calor + rng.uniform(-1.2, 1.2)
        tarde_umida = rng.random() < 0.2
        ontem = dia - timedelta(days=1)
        pico = rng.randint(0, 3) if ontem in umidas else None
        for hora in range(24):
            momento = datetime(dia.year, dia.month, dia.day, hora)
            distancia = min(abs(hora - 15), 24 - abs(hora - 15))
            plateia = 22.5 + calor - 0.35 * distancia + rng.uniform(-0.3, 0.3)
            if momento == datetime(2026, 10, 20, 15):
                plateia = 22.4
            palco = plateia - 0.4 + rng.uniform(-0.2, 0.2)
            if pico is not None and hora <= 5:
                umidade = rng.randint(64, 69) if hora < pico or hora == 5 else rng.randint(72, 81)
            elif tarde_umida and 13 <= hora <= 18:
                umidade = rng.randint(71, 78)
            else:
                umidade = rng.randint(54, 66)
            if momento == as_horas(SEM_EXPLICACAO, "02:00"):
                umidade = LIMITE + 1
            mostrado = (palco - 32) * 5 / 9 if momento >= SENSOR_NOVO else palco
            leituras.append((momento, "plateia", round(plateia, 1), umidade - rng.randint(1, 4)))
            leituras.append((momento, "palco", round(mostrado, 1), umidade))
    return leituras


def noites_da_pianola():
    return [noite for noite in UMIDAS_DEPOIS if noite not in OFICINA]


def gerar_sons(rng, clima):
    """Devolve (início, minutos, tipo, volume)."""
    sons = []
    umidade = {momento: u for momento, sensor, _, u in clima if sensor == "palco"}
    for dia in DIAS:
        base = datetime(dia.year, dia.month, dia.day)
        if dia.weekday() in (1, 2, 3, 5):  # ensaios
            for _ in range(rng.randint(1, 3)):
                sons.append((base + timedelta(minutes=rng.randint(14 * 60, 17 * 60)), rng.randint(5, 55),
                             "musica", rng.randint(58, 82)))
        if dia.weekday() in (4, 5):  # espetáculos
            sons.append((base + timedelta(hours=20, minutes=rng.randint(0, 9)), rng.randint(60, 95), "musica",
                         rng.randint(74, 88)))
            sons.append((base + timedelta(hours=21, minutes=rng.randint(40, 59)), rng.randint(1, 4), "palmas",
                         rng.randint(80, 92)))
        for _ in range(rng.choice([0, 0, 1, 1, 2])):  # a madeira velha estala
            sons.append((base + timedelta(minutes=rng.randint(0, 24 * 60 - 1)), 1, "batida", rng.randint(40, 60)))
    for noite in noites_da_pianola():
        hora = as_horas(noite, "00:00")
        while umidade[hora] <= LIMITE:
            hora += timedelta(hours=1)
        sons.append((hora + timedelta(minutes=rng.randint(1, 3)), ROLO, "musica", rng.randint(66, 68)))
    for noite, (_, comeco, fim, _, _) in NOITES_DE_IRIS.items():
        comeco, fim = as_horas(noite, comeco), as_horas(noite, fim)
        sons.append((comeco, int((fim - comeco).total_seconds() // 60), "musica", rng.randint(52, 60)))
    return sorted(sons)


def gerar_portas(rng):
    portas = []
    for dia in DIAS:
        base = datetime(dia.year, dia.month, dia.day)
        for hora in (6, 22):  # troca de turno
            portas.append((base + timedelta(hours=hora, minutes=rng.randint(0, 6)), "rua"))
        if dia.weekday() != 0:
            for porta, vezes in (("rua", 8), ("palco", 6), ("ateliê", 4)):
                for _ in range(rng.randint(vezes - 3, vezes + 3)):
                    portas.append((base + timedelta(minutes=rng.randint(9 * 60, 21 * 60 + 30)), porta))
    for noite, (entrada, _, _, saida, _) in NOITES_DE_IRIS.items():
        portas.append((as_horas(noite, entrada), "ateliê"))
        portas.append((as_horas(noite, saida), "ateliê"))
        portas.append((as_horas(noite, saida) + timedelta(minutes=rng.randint(3, 6)), "rua"))
    portas += [(as_horas(noite, horario), porta) for noite, horario, porta in PORTAS_SEM_MUSICA]
    return sorted(portas)


def gerar_chaves(rng):
    """Devolve (retirada, devolução, chave, nome como foi escrito)."""
    chaves = []
    ausente = dias(11, 2, 3, 4, 5, 6, 7, 8)
    for dia in DIAS:
        if dia.weekday() == 0:
            continue
        base = datetime(dia.year, dia.month, dia.day)

        def retirar(chave, nome):
            chaves.append((base + timedelta(minutes=rng.randint(9 * 60, 10 * 60 + 30)),
                           base + timedelta(minutes=rng.randint(17 * 60, 18 * 60 + 30)), chave, nome))

        noite_fora = dia in NOITES_DE_IRIS or dia in CHAVE_ESQUECIDA
        if noite_fora:
            nome = NOITES_DE_IRIS[dia][4] if dia in NOITES_DE_IRIS else rng.choice(EQUIPE["Íris"])
            chaves.append((base + timedelta(minutes=rng.randint(9 * 60, 10 * 60)),
                           base + timedelta(days=1, minutes=rng.randint(8 * 60 + 30, 9 * 60)), "ateliê", nome))
        elif dia.weekday() == 6:
            if dia not in ausente and rng.random() < 0.5:
                retirar("ateliê", rng.choice(EQUIPE["Irineu"]))
        else:
            retirar("ateliê", rng.choice(EQUIPE["Íris"]))
        if dia not in ausente and rng.random() < 0.6:
            retirar("depósito", rng.choice(EQUIPE["Irineu"]))
        if rng.random() < 0.5:
            retirar("cabine", rng.choice(EQUIPE["Davi"]))
        if rng.random() < 0.6:
            retirar("camarins", rng.choice(EQUIPE["Tarcísio"]))
    return sorted(chaves)


def porteiro(dia):
    return "Tadeu" if dia.weekday() == 2 or dia in FOLGAS_EXTRAS else "Benício"


def gerar_relatos(rng):
    """Devolve (envio, noite, nome, texto)."""
    relatos = [
        (datetime(2026, 10, 10, 8, 40), date(2026, 10, 9), "Norma, da farmácia",
         "Moro em frente. O piano do teatro tocou de madrugada, uma música só, e parou."),
        (datetime(2026, 10, 22, 7, 55), date(2026, 10, 21), "Raul, taxista",
         "Passei pela praça perto da meia-noite. Pela janela do palco, vi uma mulher ao piano. Cabelo preso, "
         "óculos na ponta do nariz e uma fita comprida pendurada no pescoço. Parava, voltava e tocava o mesmo "
         "pedaço de novo."),
        (datetime(2026, 10, 26, 9, 15), date(2026, 10, 25), "Norma, da farmácia",
         "De novo o piano, a mesma música do outro dia, do começo ao fim."),
        (datetime(2026, 11, 5, 8, 20), date(2026, 11, 4), "Norma, da farmácia",
         "Desta vez a música era outra, e quem tocava errou, riu e recomeçou. Fantasma ri?"),
    ]
    visitas = [d for d in DIAS if d > NOTICIA and d.weekday() in (4, 5)]
    for noite in visitas:
        for _ in range(rng.randint(5, 8)):
            texto = rng.choice(VI_O_VULTO if rng.random() < 0.7 else SENTIU)
            envio = as_horas(noite, "09:00") + timedelta(minutes=rng.randint(0, 700))
            relatos.append((envio, noite, rng.choice(VISITANTES), texto))
    return sorted(relatos)


def gerar_bilheteria(rng):
    vendas = []
    for dia in DIAS:
        if dia.weekday() in (4, 5):
            vendas.append((dia, "espetáculo", rng.randint(48, 85)))
            if dia > NOTICIA:
                vendas.append((dia, "visita noturna", rng.randint(170, 220) - 40))
    return vendas


def repetir(rng, linhas, chance):
    """A rede cai, e o aparelho envia de novo o que já tinha enviado."""
    saida = []
    for linha in linhas:
        saida.append(linha)
        if rng.random() < chance:
            saida.append(linha)
    return saida


def noite_de(momento):
    return (momento - timedelta(hours=12)).date()


def conferir(clima, sons, portas, chaves, relatos):
    """Garante que cada pista sustenta a solução e que Benício pode ser inocentado."""
    umidade = {m: u for m, sensor, _, u in clima if sensor == "palco"}
    maior = {d: max(umidade[as_horas(d, f"{h:02d}:00")] for h in range(5)) for d in DIAS[:-1]}
    musica = {}
    for inicio, minutos, tipo, _ in sons:
        if tipo == "musica" and (inicio.hour >= 23 or inicio.hour < 6):
            assert noite_de(inicio) not in musica
            musica[noite_de(inicio)] = minutos

    # A regra da tomada explica 21 das 24 noites, e as três restantes são as de Íris.
    assert len(musica) == 24 and min(musica) == TOMADA
    pianola = {d for d in musica if maior[d] > LIMITE}
    assert pianola == set(noites_da_pianola()) and len(pianola) == 21
    assert set(musica) - pianola == set(NOITES_DE_IRIS)
    assert all((musica[d] == ROLO) == (d in pianola) for d in musica)
    # Noites úmidas sem música: antes da tomada, com o mecanismo na oficina ou a que fica em aberto.
    caladas = {d for d in maior if maior[d] > LIMITE} - pianola
    assert caladas == set(UMIDAS_ANTES) | set(OFICINA) | {SEM_EXPLICACAO}

    # Ninguém entra no palco nas noites da pianola.
    entradas = {noite_de(m) for m, porta in portas if porta != "rua" and (m.hour >= 22 or m.hour < 6)}
    assert not entradas & pianola
    assert entradas & set(musica) == set(NOITES_DE_IRIS)
    assert entradas - set(musica) == {noite for noite, _, _ in PORTAS_SEM_MUSICA}

    # Otília tem razão na conta, mas a proporção é menor nos plantões de Benício.
    plantoes = [d for d in DIAS[:-1] if d >= TOMADA]
    de_benicio = [d for d in plantoes if porteiro(d) == "Benício"]
    com_musica = [d for d in musica if porteiro(d) == "Benício"]
    assert len(com_musica) == 18
    assert len(com_musica) / len(de_benicio) < (24 - 18) / (len(plantoes) - len(de_benicio))

    # A chave do ateliê dormiu fora em cinco noites, sempre com Íris ou "I. M.".
    fora = {r.date(): nome for r, d, chave, nome in chaves if chave == "ateliê" and d.date() > r.date()}
    assert set(fora) == set(NOITES_DE_IRIS) | set(CHAVE_ESQUECIDA)
    assert {d for d, nome in fora.items() if nome == "I. M."} == {date(2026, 11, 4)}

    # O palco volta ao normal quando a conversão é desfeita.
    plateia = {m: t for m, sensor, t, _ in clima if sensor == "plateia"}
    for m, sensor, t, _ in clima:
        if sensor == "palco":
            real = t * 9 / 5 + 32 if m >= SENSOR_NOVO else t
            assert abs(real - plateia[m]) < 1.2
    assert not any("branco" in texto for envio, _, _, texto in relatos if envio.date() <= NOTICIA)


def gravar(nome, cabecalho, linhas):
    with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def main():
    rng = random.Random(1924)
    clima = gerar_clima(rng)
    sons = gerar_sons(rng, clima)
    portas, chaves, relatos = gerar_portas(rng), gerar_chaves(rng), gerar_relatos(rng)
    vendas = gerar_bilheteria(rng)
    conferir(clima, sons, portas, chaves, relatos)

    def data(d):
        return d.strftime("%d/%m/%Y")

    def data_hora(m):
        return m.strftime("%Y-%m-%d %H:%M")

    # O aparelho de som mudou de versão a cada mês. O arquivo de novembro repete o dia 31 de outubro.
    def do_periodo(comeco, fim):
        return repetir(rng, [s for s in sons if comeco <= s[0].date() <= fim], 0.06)

    tipos = {"musica": "música", "palmas": "palmas", "batida": "batida"}
    gravar("som_setembro.csv", ["inicio", "fim", "tipo", "volume_db"],
           [(data_hora(i), data_hora(i + timedelta(minutes=n)), tipos[t], v)
            for i, n, t, v in do_periodo(INICIO, date(2026, 9, 30))])
    gravar("som_outubro.csv", ["comeco", "termino", "som", "volume_db"],
           [(data_hora(i), data_hora(i + timedelta(minutes=n)), tipos[t].upper(), v)
            for i, n, t, v in do_periodo(date(2026, 10, 1), date(2026, 10, 31))])
    gravar("som_novembro.csv", ["data_hora", "duracao_min", "tipo", "volume_db"],
           [(data_hora(i), n, t, v) for i, n, t, v in do_periodo(date(2026, 10, 31), FIM)])

    gravar("clima.csv", ["data_hora", "sensor", "temperatura_c", "umidade"],
           [(data_hora(m), *resto) for m, *resto in repetir(rng, clima, 0.02)])
    gravar("portas.csv", ["data_hora", "porta"], [(data_hora(m), porta) for m, porta in portas])
    gravar("chaves.csv", ["retirada", "devolucao", "chave", "nome"],
           [(r.strftime("%d/%m/%Y %H:%M"), d.strftime("%d/%m/%Y %H:%M"), chave, nome)
            for r, d, chave, nome in chaves])
    gravar("plantoes.csv", ["data", "porteiro"], [(data(d), porteiro(d)) for d in DIAS])
    gravar("relatos.csv", ["enviado_em", "noite", "nome", "relato"],
           [(data_hora(e), data(n), nome, texto) for e, n, nome, texto in relatos])
    gravar("bilheteria.csv", ["data", "sessao", "ingressos"], [(data(d), s, n) for d, s, n in vendas])
    gravar("manutencao.csv", ["data", "responsavel", "servico"], MANUTENCAO)
    gravar("compras.csv", ["data", "item", "quantidade"], COMPRAS)
    gravar("depoimentos.csv", ["nome", "papel", "texto"], DEPOIMENTOS)
    print("Arquivos criados: 12 tabelas em CSV.")


if __name__ == "__main__":
    main()
