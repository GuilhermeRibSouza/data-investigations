"""Gera o banco SQLite do Caso 05.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Leia só depois de concluir!

Uso: python gerar_banco.py
Não precisa instalar nada além do Python. O resultado é sempre o mesmo.
"""

import random
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

BANCO = Path(__file__).with_name("caso05.db")
INICIO, FESTA, DOMINGO = date(2026, 9, 21), date(2026, 10, 17), date(2026, 10, 18)

# O leitor do jardim ainda segue o antigo horário de verão: à meia-noite do
# terceiro domingo de outubro, adianta uma hora sozinho.
VIRADA = datetime(2026, 10, 18, 0, 0)
ADIANTADO = timedelta(hours=1)

TERREO, SUBSOLO = 0, -1
PESO_DO_ANAO = 14

ESQUEMA = """
CREATE TABLE pessoas (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    nascimento INTEGER NOT NULL,
    apartamento INTEGER,
    papel TEXT NOT NULL
);
CREATE TABLE caderno_chaveiros (
    id INTEGER PRIMARY KEY,
    data TEXT NOT NULL,
    chaveiro INTEGER NOT NULL,
    entregue_a TEXT NOT NULL,
    motivo TEXT NOT NULL
);
CREATE TABLE acessos (
    id INTEGER PRIMARY KEY,
    leitor TEXT NOT NULL CHECK (leitor IN ('portaria', 'jardim', 'escritório', 'oficina')),
    horario TEXT NOT NULL,
    chaveiro INTEGER NOT NULL,
    direcao TEXT NOT NULL CHECK (direcao IN ('entrada', 'saida'))
);
CREATE TABLE elevador (
    id INTEGER PRIMARY KEY,
    horario TEXT NOT NULL,
    chaveiro INTEGER NOT NULL,
    origem INTEGER NOT NULL,
    destino INTEGER NOT NULL,
    peso_kg INTEGER NOT NULL
);
CREATE TABLE impressoes (
    id INTEGER PRIMARY KEY,
    horario TEXT NOT NULL,
    usuario TEXT NOT NULL,
    paginas INTEGER NOT NULL
);
CREATE TABLE fotos (
    id INTEGER PRIMARY KEY,
    horario TEXT NOT NULL,
    autor_id INTEGER NOT NULL REFERENCES pessoas(id),
    descricao TEXT NOT NULL
);
CREATE TABLE patrimonio (
    id INTEGER PRIMARY KEY,
    item TEXT NOT NULL,
    local TEXT NOT NULL,
    peso_kg INTEGER NOT NULL,
    desde TEXT NOT NULL
);
CREATE TABLE depoimentos (
    id INTEGER PRIMARY KEY,
    pessoa_id INTEGER NOT NULL REFERENCES pessoas(id),
    texto TEXT NOT NULL
);
"""

# nome, nascimento, apartamento, papel, peso, primeiro chaveiro
PESSOAS = [
    ("Jurandir Pires", 1968, None, "porteiro da noite", 80, 1),
    ("Eunice Carvalho", 1961, 201, "síndica", 66, 2),
    ("Hugo Bastos", 1987, 203, "morador", 78, 8),
    ("Raquel Nunes", 1990, 102, "moradora", 58, 14),
    ("Ciro Fontes", 1979, 104, "morador", 84, 9),
    ("Valdir Rocha", 1958, 302, "morador", 88, 17),
    ("Beatriz Moura", 1994, 504, "moradora", 61, 12),
    ("Théo Lacerda", 2013, 401, "morador", 47, 21),
    ("Simone Lacerda", 1984, 401, "moradora", 69, 20),
    ("Zulmira Teles", 1946, 602, "moradora", 55, 26),
    ("Olga Teles", 1972, 602, "moradora", 72, 27),
    ("Fábio Queiroz", 1982, 101, "morador", 91, 3),
    ("Ingrid Sales", 1996, 202, "moradora", 57, 6),
    ("Murilo Dantas", 1975, 301, "morador", 82, 11),
    ("Patrícia Gomes", 1988, 304, "moradora", 64, 15),
    ("Renan Coelho", 1999, 403, "morador", 73, 18),
    ("Sílvia Braga", 1965, 404, "moradora", 70, 19),
    ("Vicente Amorim", 1953, 501, "morador", 76, 23),
    ("Wanda Freire", 1969, 503, "moradora", 63, 24),
    ("Yuri Sampaio", 1992, 601, "morador", 86, 28),
]
PESO = {p[0]: p[4] for p in PESSOAS}
ANDAR = {p[0]: p[2] // 100 for p in PESSOAS if p[2]}

JURANDIR, EUNICE, HUGO, RAQUEL, CIRO, VALDIR, BEATRIZ, THEO = (p[0] for p in PESSOAS[:8])
ZULMIRA, OLGA, INGRID = "Zulmira Teles", "Olga Teles", "Ingrid Sales"
MURILO = "Murilo Dantas"

RECADASTRO = "recadastramento"
GAVETA = [4, 5, 7, 10, 13, 16, 22, 25, 29, 31]
TROCAS_COMUNS = 48
# Trocas da história. O 17 passa por três pessoas antes da festa.
TROCAS = [
    (date(2026, 9, 25), 30, VALDIR, "o 17 falhava"),
    (date(2026, 9, 26), 17, MURILO, "o 11 falhava"),
    (date(2026, 10, 2), 32, MURILO, "o 17 falhava"),
    (date(2026, 10, 3), 17, BEATRIZ, "o 12 falhava"),
]
# Estas pessoas só trocam de chaveiro nas datas acima.
FORA_DO_SORTEIO = {JURANDIR, VALDIR, MURILO, BEATRIZ}
# Como cada entrega da história foi escrita no caderno.
GRAFIAS = {(17, BEATRIZ): "Moura, Beatriz", (30, VALDIR): "Rocha, Valdir",
           (17, MURILO): "MURILO DANTAS", (12, BEATRIZ): "beatriz moura"}

FOTOS = [
    (f"{FESTA} 20:15", OLGA, "Mesa de doces no salão"),
    (f"{FESTA} 21:32", INGRID, "Selfie no jardim, com o Comendador"),
    (f"{FESTA} 22:47", OLGA, "Dona Zulmira dançando no salão"),
    (f"{FESTA} 23:20", RAQUEL, "Só eu e o Comendador no jardim, ele de chapéu de festa"),
    (f"{DOMINGO} 00:10", HUGO, "Luzinhas da festa no jardim, com o Comendador ao fundo"),
    (f"{DOMINGO} 00:41", OLGA, "Flores do jardim à noite, com um pedestal vazio no canto"),
    (f"{DOMINGO} 08:52", EUNICE, "Pedestal vazio, de perto"),
]

PATRIMONIO = [
    ("Mesa dobrável", "salão", 9, "2015-03-02"),
    ("Caixa de som", "salão", 20, "2021-11-20"),
    ("Escada de alumínio", "oficina", 11, "2018-06-14"),
    ("Anão de jardim (Comendador Alcides)", "jardim", PESO_DO_ANAO, "1996-10-18"),
    ("Impressora", "escritório", 7, "2023-02-08"),
    ("Regador grande", "jardim", 2, "2020-09-30"),
]

DEPOIMENTOS = [
    (EUNICE, "Tirei o relatório do portão: ninguém passou pelo jardim entre meia-noite e uma da "
             "manhã. E o bilhete saiu da nossa impressora, no usuário do Valdir. Para mim, está claro."),
    (VALDIR, "Reclamei desse anão três vezes e reclamaria a quarta: ele fica me olhando. Mas não "
             "encostei nele. Saí da festa por último, levando a caixa de som para guardar em casa. "
             "Hoje cedo, fui caminhar às 7h e voltei às 9h."),
    (JURANDIR, "Faço a ronda de duas em duas horas, sempre no mesmo passo e no mesmo caminho: "
               "portaria, jardim, escritório e oficina. À meia-noite, o Comendador estava lá. "
               "Na das duas, chovia fino e não reparei."),
    (BEATRIZ, "Fiquei na festa até meia-noite e meia, mais ou menos, e subi. Eu adoro o "
              "Comendador, todo mundo sabe. Não quero falar mais nada por enquanto."),
    (THEO, "Só sei que, quando acordei, olhei pela janela e o pedestal "
           "estava vazio."),
    (ZULMIRA, "Achei o bilhete no elevador às 8h40, quando descia para buscar o jornal. Era uma "
              "folha só. Estragaram o fim da minha festa!"),
    (HUGO, "Desci à oficina hoje de manhã atrás de uma chave de fenda. Tinha alguma coisa "
           "coberta com um pano na bancada. Peguei a chave e saí."),
    (RAQUEL, "Subi com um prato de bolo e duas garrafas de suco. Isso é crime?"),
]


def momento(dia, hora, minuto=0):
    return datetime(dia.year, dia.month, dia.day, hora, minuto)


def escrever(nome, sorteio):
    """Imita as variações de quem anota à mão."""
    formas = [nome, nome, nome.lower(), f" {nome}", f"{nome} ", nome.replace(" ", "  ")]
    if nome.isascii():  # O LOWER do SQLite não converte maiúsculas acentuadas.
        formas.append(nome.upper())
    return sorteio.choice(formas)


def entregas(sorteio):
    """Todas as entregas de chaveiro, em ordem: data, chaveiro, nome, como foi escrito, motivo.

    Quem recebe um chaveiro devolve o anterior, que só volta a circular em outro dia.
    """
    lista = [(date(2026, 8, 28 + (i % 2 if p[0] != VALDIR else 0)), p[5], p[0], RECADASTRO)
             for i, p in enumerate(PESSOAS)]
    atual = {p[0]: p[5] for p in PESSOAS}
    livres = {chaveiro: date(2026, 8, 28) for chaveiro in GAVETA}
    participantes = [nome for nome in atual if nome not in FORA_DO_SORTEIO]
    dias = sorted(INICIO + timedelta(days=sorteio.randint(1, 25)) for _ in range(TROCAS_COMUNS))
    trocaram = set()
    for dia in dias:
        nome = sorteio.choice([n for n in participantes if (n, dia) not in trocaram])
        chaveiro = sorteio.choice([c for c, desde in livres.items() if desde < dia])
        del livres[chaveiro]
        livres[atual[nome]] = dia
        lista.append((dia, chaveiro, nome, f"o {atual[nome]} falhava"))
        atual[nome] = chaveiro
        trocaram.add((nome, dia))
    return [(dia, chaveiro, nome,
             GRAFIAS.get((chaveiro, nome)) or (nome if nome == VALDIR else escrever(nome, sorteio)),
             motivo)
            for dia, chaveiro, nome, motivo in sorted(lista + TROCAS, key=lambda e: e[:2])]


class Predio:
    """Guarda os eventos com a hora real."""

    def __init__(self, sorteio):
        self.acessos, self.viagens, self.impressoes = [], [], []
        self.entregas = entregas(sorteio)

    def chaveiro(self, nome, quando):
        return [c for dia, c, dono, *_ in self.entregas
                if dono == nome and dia <= quando.date()][-1]

    def passar(self, leitor, nome, entrada, saida):
        for quando, direcao in ((entrada, "entrada"), (saida, "saida")):
            self.acessos.append((leitor, quando, self.chaveiro(nome, quando), direcao))

    def portaria(self, nome, quando, direcao):
        self.acessos.append(("portaria", quando, self.chaveiro(nome, quando), direcao))

    def viajar(self, nome, quando, origem, destino, extra=0):
        self.viagens.append((quando, self.chaveiro(nome, quando), origem, destino,
                             PESO[nome] + extra))


def gerar_rondas(predio):
    dia = INICIO
    while dia <= DOMINGO:
        for hora in (0, 2, 4, 6, 22):
            inicio = momento(dia, hora)
            if (dia, hora) == (DOMINGO, 22):
                continue
            for leitor, atraso in (("portaria", 0), ("jardim", 3),
                                   ("escritório", 6), ("oficina", 10)):
                entrada = inicio + timedelta(minutes=atraso)
                predio.passar(leitor, JURANDIR, entrada, entrada + timedelta(minutes=1))
        dia += timedelta(days=1)


def gerar_rotina(predio, sorteio):
    """Quatro semanas comuns, até a tarde da festa."""
    minutos = lambda n: timedelta(minutes=n)
    escritorio_livre = datetime.min
    dia = INICIO
    while dia <= FESTA:
        voltas = []
        for nome in ANDAR:
            if sorteio.random() < 0.15:
                continue
            andar = ANDAR[nome]
            acompanhado = sorteio.random() < 0.06 and nome != BEATRIZ
            desce = momento(dia, 7) + minutos(sorteio.randint(0, 150))
            companhia = sorteio.randint(48, 80) if acompanhado else 0
            predio.viajar(nome, desce, andar, TERREO, sorteio.randint(-1, 1) + companhia)
            predio.portaria(nome, desce + minutos(sorteio.randint(1, 5)), "saida")
            voltas.append((momento(dia, 15) + minutos(sorteio.randint(0, 210)), nome))
        for volta, nome in sorted(voltas):
            predio.portaria(nome, volta, "entrada")
            agora = volta + minutos(1)
            if sorteio.random() < 0.2:
                demora = sorteio.randint(3, 25)
                predio.passar("jardim", nome, agora, agora + minutos(demora))
                agora += minutos(demora + 1)
            if sorteio.random() < 0.12 and agora > escritorio_livre:
                demora = sorteio.randint(6, 12)
                predio.passar("escritório", nome, agora, agora + minutos(demora))
                usuario = sorteio.choice([nome, nome.lower(), nome + " "])
                predio.impressoes.append((agora + minutos(demora // 2), usuario,
                                          sorteio.randint(1, 9)))
                escritorio_livre = agora + minutos(demora + 1)
                agora = escritorio_livre
            compras = sorteio.randint(2, 6) if sorteio.random() < 0.15 else 0
            predio.viajar(nome, agora + minutos(sorteio.randint(0, 5)), TERREO, ANDAR[nome],
                          sorteio.randint(-1, 1) + compras)
            if sorteio.random() < 0.06:
                desce = momento(dia, 19, 10) + minutos(sorteio.randint(0, 20))
                demora = sorteio.randint(5, 20)
                predio.viajar(nome, desce, ANDAR[nome], SUBSOLO)
                predio.passar("oficina", nome, desce + minutos(2), desce + minutos(2 + demora))
                predio.viajar(nome, desce + minutos(4 + demora), SUBSOLO, ANDAR[nome])
        dia += timedelta(days=1)


def gerar_festa(predio, sorteio):
    """Sábado à noite, antes da meia-noite. Cinco convidados ficam até mais tarde."""
    minutos = lambda n: timedelta(minutes=n)
    ficam = {HUGO, RAQUEL, BEATRIZ, OLGA, VALDIR}
    for nome in ANDAR:
        predio.viajar(nome, momento(FESTA, 19, 50) + minutos(sorteio.randint(0, 40)),
                      ANDAR[nome], TERREO, sorteio.randint(-1, 1))
        entrada = momento(FESTA, 20, 45) + minutos(sorteio.randint(0, 110))
        if nome == INGRID:
            entrada = momento(FESTA, 21, 25)
        if nome == RAQUEL:
            entrada = momento(FESTA, 23, 12)
        saida = entrada + minutos(sorteio.randint(12, 30))
        predio.passar("jardim", nome, entrada, saida)
        if nome not in ficam:
            predio.viajar(nome, max(saida, momento(FESTA, 22, 50))
                          + minutos(sorteio.randint(2, 50)),
                          TERREO, ANDAR[nome], sorteio.randint(-1, 1))


def gerar_noite_do_sumico(predio):
    """O que aconteceu de verdade no domingo, minuto a minuto."""
    h = lambda hora, minuto: momento(DOMINGO, hora, minuto)
    predio.passar("jardim", HUGO, h(0, 7), h(0, 16))
    predio.viajar(HUGO, h(0, 19), TERREO, 2, 1)
    predio.passar("jardim", RAQUEL, h(0, 12), h(0, 21))
    predio.viajar(RAQUEL, h(0, 26), TERREO, 1, 5)

    # Beatriz leva o Comendador para casa e, cedo, para a oficina.
    predio.passar("jardim", BEATRIZ, h(0, 24), h(0, 33))
    predio.viajar(BEATRIZ, h(0, 37), TERREO, 5, PESO_DO_ANAO - 1)
    predio.viajar(BEATRIZ, h(6, 20), 5, SUBSOLO, PESO_DO_ANAO + 1)
    predio.passar("oficina", BEATRIZ, h(6, 23), h(7, 10))
    predio.viajar(BEATRIZ, h(7, 14), SUBSOLO, 5, 1)

    predio.passar("jardim", OLGA, h(0, 37), h(0, 52))
    predio.viajar(OLGA, h(0, 53), TERREO, 6, -1)

    # Valdir sobe com a caixa de som, logo depois da saída de 1h33 que o leitor marcou.
    predio.viajar(VALDIR, h(1, 36), TERREO, 3, 20)
    predio.viajar(VALDIR, h(6, 59), 3, TERREO, 1)
    predio.portaria(VALDIR, h(7, 2), "saida")
    predio.portaria(VALDIR, h(9, 5), "entrada")
    predio.viajar(VALDIR, h(9, 7), TERREO, 3)

    predio.viajar(INGRID, h(7, 29), 2, TERREO)
    predio.passar("escritório", INGRID, h(7, 31), h(7, 42))
    predio.impressoes.append((h(7, 36), "ingrid sales", 2))
    predio.viajar(INGRID, h(7, 44), TERREO, 2)

    # Théo imprime o bilhete no usuário de Valdir.
    predio.viajar(THEO, h(8, 2), 4, TERREO)
    predio.passar("escritório", THEO, h(8, 5), h(8, 16))
    predio.impressoes.append((h(8, 11), "valdir rocha", 1))
    predio.viajar(THEO, h(8, 20), TERREO, 4, 1)

    predio.viajar(ZULMIRA, h(8, 40), 6, TERREO)
    predio.viajar(ZULMIRA, h(8, 44), TERREO, 6)
    predio.viajar(HUGO, h(8, 46), 2, SUBSOLO)
    predio.passar("oficina", HUGO, h(8, 48), h(8, 57))
    predio.viajar(HUGO, h(9, 1), SUBSOLO, 2, 1)
    predio.viajar(EUNICE, h(8, 48), 2, TERREO)
    predio.passar("jardim", EUNICE, h(8, 50), h(8, 54))
    predio.passar("escritório", EUNICE, h(9, 15), h(9, 30))
    predio.impressoes.append((h(9, 21), "Eunice Carvalho", 4))


def hora_marcada(leitor, quando):
    if leitor == "jardim" and quando >= VIRADA:
        quando += ADIANTADO
    return quando.strftime("%Y-%m-%d %H:%M")


def conferir(predio):
    """Garante que o caso tem uma única solução e que as pistas falsas funcionam."""
    def dono(chaveiro, quando):
        return [n for d, c, n, *_ in predio.entregas
                if c == chaveiro and d <= quando.date()][-1]

    def exigir(condicao, mensagem):
        if not condicao:
            raise ValueError(mensagem)

    # Pelo relógio do jardim, ninguém passou entre meia-noite e uma.
    marcados = [hora_marcada(l, q) for l, q, *_ in predio.acessos if l == "jardim"]
    exigir(not [m for m in marcados if f"{DOMINGO} 00:00" <= m < f"{DOMINGO} 01:00"],
           "O leitor do jardim mostra alguém entre 0h e 1h.")

    # O período de posse calculado pelo caderno sempre leva ao morador do andar certo.
    for quando, chaveiro, origem, destino, _ in predio.viagens:
        exigir(ANDAR[dono(chaveiro, quando)] == max(origem, destino),
               f"O dono do {chaveiro} em {quando} não mora no andar da viagem.")

    # Ordenadas como texto, as datas do 17 apontam para Valdir.
    exigir(max((d.strftime("%d/%m/%Y"), n) for d, c, n, *_ in predio.entregas
               if c == 17)[1] == VALDIR, "A pista falsa do 17 deixou de funcionar.")

    # Só Beatriz viaja com o peso do anão a mais, na noite e na manhã.
    noite = momento(FESTA, 20)
    pesos = {}
    for quando, chaveiro, _, _, peso in predio.viagens:
        if quando < noite:
            pesos.setdefault(dono(chaveiro, quando), []).append(peso)
    suspeitas = [(dono(c, q), q.strftime("%H:%M")) for q, c, _, _, p in sorted(predio.viagens)
                 if q >= noite
                 and abs(p - sum(pesos[dono(c, q)]) / len(pesos[dono(c, q)]) - PESO_DO_ANAO) <= 3]
    exigir(suspeitas == [(BEATRIZ, "00:37"), (BEATRIZ, "06:20")],
           f"Viagens com o peso do anão: {suspeitas}")

    # Toda impressão, menos a do bilhete, bate com quem estava no escritório.
    estranhas = []
    for quando, usuario, _ in predio.impressoes:
        dentro = set()
        for leitor, hora, chaveiro, direcao in sorted(predio.acessos, key=lambda a: a[1]):
            if leitor == "escritório" and hora <= quando:
                (dentro.add if direcao == "entrada" else dentro.discard)(chaveiro)
        exigir(len(dentro) == 1, f"{len(dentro)} pessoas no escritório em {quando}.")
        if dono(dentro.pop(), quando).lower() != usuario.strip().lower():
            estranhas.append(usuario)
    exigir(estranhas == ["valdir rocha"], f"Impressões estranhas: {estranhas}")


def inserir(conexao, tabela, linhas):
    """Insere as linhas numerando os ids a partir de 1."""
    marcas = ", ".join("?" * (len(linhas[0]) + 1))
    conexao.executemany(f"INSERT INTO {tabela} VALUES ({marcas})",
                        [(i, *linha) for i, linha in enumerate(linhas, 1)])


def main():
    sorteio = random.Random(5)
    predio = Predio(sorteio)
    gerar_rondas(predio)
    gerar_rotina(predio, sorteio)
    gerar_festa(predio, sorteio)
    gerar_noite_do_sumico(predio)
    conferir(predio)

    ids = {p[0]: i for i, p in enumerate(PESSOAS, 1)}
    texto = lambda quando: quando.strftime("%Y-%m-%d %H:%M")
    caderno = [(dia.strftime("%d/%m/%Y"), chaveiro, escrito, motivo)
               for dia, chaveiro, _, escrito, motivo in predio.entregas]
    acessos = sorted(((leitor, hora_marcada(leitor, quando), chaveiro, direcao)
                      for leitor, quando, chaveiro, direcao in predio.acessos),
                     key=lambda a: (a[1], a[0], a[2]))

    BANCO.unlink(missing_ok=True)
    conexao = sqlite3.connect(BANCO)
    try:
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.executescript(ESQUEMA)
        inserir(conexao, "pessoas", [p[:4] for p in PESSOAS])
        inserir(conexao, "caderno_chaveiros", caderno)
        inserir(conexao, "acessos", acessos)
        inserir(conexao, "elevador", [(texto(q), *r) for q, *r in sorted(predio.viagens)])
        inserir(conexao, "impressoes", [(texto(q), *r) for q, *r in sorted(predio.impressoes)])
        inserir(conexao, "fotos", [(h, ids[n], d) for h, n, d in FOTOS])
        inserir(conexao, "patrimonio", PATRIMONIO)
        inserir(conexao, "depoimentos", [(ids[n], t) for n, t in DEPOIMENTOS])
        conexao.commit()
    finally:
        conexao.close()
    print(f"Banco criado: {BANCO}")


if __name__ == "__main__":
    main()
