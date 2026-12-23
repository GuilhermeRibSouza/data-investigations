"""Gera o banco SQLite do Caso 03.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Leia só depois de concluir!

Uso: python gerar_banco.py
Não precisa instalar nada além do Python. O resultado é sempre o mesmo.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

BANCO = Path(__file__).with_name("caso03.db")
INICIO = date(2026, 2, 2)
TROCA_INICIO, TROCA_FIM = date(2026, 4, 13), date(2026, 4, 17)
FIM = date(2026, 6, 12)
EMPRESTIMOS_COMUNS = 95

ESQUEMA = """
CREATE TABLE leitores (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    nascimento INTEGER NOT NULL,
    telefone TEXT NOT NULL UNIQUE,
    endereco TEXT NOT NULL
);
CREATE TABLE livros (
    id INTEGER PRIMARY KEY,
    titulo TEXT NOT NULL
);
CREATE TABLE caderno (
    id INTEGER PRIMARY KEY,
    data TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('retirada', 'devolução')),
    livro_id INTEGER NOT NULL REFERENCES livros(id),
    leitor TEXT NOT NULL,
    telefone TEXT NOT NULL
);
CREATE TABLE sistema (
    id INTEGER PRIMARY KEY,
    data TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('retirada', 'devolução')),
    livro_id INTEGER NOT NULL REFERENCES livros(id),
    leitor TEXT NOT NULL,
    telefone TEXT NOT NULL
);
CREATE TABLE pendencias (
    id INTEGER PRIMARY KEY,
    livro_id INTEGER NOT NULL REFERENCES livros(id),
    leitor TEXT NOT NULL,
    retirada TEXT NOT NULL
);
CREATE TABLE depoimentos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    papel TEXT NOT NULL,
    texto TEXT NOT NULL
);
"""

LEITORES = [
    ("Adilson Freitas", 1971, "3344-2187", "Rua do Sol, 15"),
    ("Bianca Torres", 1994, "99812-4410", "Rua das Palmeiras, 230"),
    ("Aurora Lins", 1948, "3344-1020", "Rua das Palmeiras, 12"),
    ("Cristina Vale", 1985, "99754-3098", "Travessa do Poço, 7"),
    ("Damião Costa", 1962, "3344-7751", "Rua da Estação, 88"),
    ("Elisa Prates", 2001, "99630-1275", "Rua do Sol, 102"),
    ("Fabrício Nogueira", 1979, "99741-8820", "Rua da Estação, 41"),
    ("Gilda Moreno", 1955, "3344-6093", "Rua das Palmeiras, 77"),
    ("Heitor Campos", 2008, "99518-3342", "Rua Nova, 9"),
    ("Irene Bastos", 1967, "3344-5518", "Travessa do Poço, 22"),
    ("Joana Teles", 1990, "99887-6121", "Rua Nova, 134"),
    ("Kleber Assis", 1983, "99602-7745", "Rua da Estação, 160"),
    ("Aurora Lins", 2009, "99871-5566", "Rua do Sol, 48"),
    ("Laura Pimentel", 1998, "99439-2087", "Rua Nova, 51"),
    ("Mauro Quintela", 1959, "3344-8864", "Rua do Sol, 73"),
    ("Noemi Falcão", 1976, "99725-1903", "Rua das Palmeiras, 145"),
    ("Olga Bittencourt", 1951, "3344-3479", "Travessa do Poço, 3"),
    ("Pedro Sales", 2004, "99566-9018", "Rua da Estação, 12"),
    ("Renata Coelho", 1988, "99810-5537", "Rua Nova, 87"),
    ("Samuel Dutra", 1973, "3344-9206", "Rua do Sol, 191"),
]
AVO, NETA = 3, 13

LIVROS = [
    "A Janela do Quarto Andar", "O Relógio que Andava para Trás", "Receitas para Dias de Chuva",
    "A Ilha dos Guarda-Chuvas", "Cartas a um Pinguim", "O Último Bonde da Noite",
    "Breve História dos Botões", "A Menina e o Farol", "Doze Maneiras de Perder um Trem",
    "O Jardineiro de Vento", "Contos do Fundo da Gaveta", "O Mapa das Ruas sem Nome",
    "A Vizinha do 302", "Como Conversar com Gatos", "O Silêncio das Bicicletas",
    "Memórias de uma Chaleira", "O Clube das Terças-Feiras", "Areia nos Sapatos",
    "O Ladrão de Pontos Finais", "Uma Orquestra no Quintal", "O Inverno de Dona Clara",
    "Guia Prático de Nuvens", "A Biblioteca Submersa", "O Homem que Colecionava Ecos",
    "Tardes de Goiabada", "O Mistério da Luva Esquerda", "Navios de Papel",
    "A Costureira de Estrelas", "O Trem das Onze e Quinze", "Pequeno Tratado da Preguiça",
    "A Casa das Sete Goteiras", "O Dicionário de Palavras Perdidas", "Sopa de Letrinhas",
    "O Caso do Bolo Desaparecido", "Lanternas de Agosto", "A Coruja que Usava Óculos",
    "Quase Todas as Manhãs", "O Baú do Tio Anselmo", "Fantasmas para Principiantes",
    "A Última Página",
]

# As quatro grafias "fantasmas" e o nome como está no cadastro
MAIUSCULO, ESPACO_ANTES, INVERTIDO, ESPACO_DUPLO, CERTO = (
    "AURORA LINS", " Aurora Lins", "Lins, Aurora", "Aurora  Lins", "Aurora Lins")

# livro, leitora, (onde, grafia, dia) da retirada e da devolução
GRAFIA_DIFERENTE = [
    (31, AVO, ("caderno", MAIUSCULO, date(2026, 4, 14)), ("sistema", CERTO, date(2026, 4, 27))),
    (6, AVO, ("caderno", INVERTIDO, date(2026, 4, 16)), ("sistema", CERTO, date(2026, 4, 29))),
    (16, AVO, ("caderno", MAIUSCULO, date(2026, 2, 19)), ("caderno", INVERTIDO, date(2026, 3, 3))),
    (21, AVO, ("caderno", INVERTIDO, date(2026, 2, 23)), ("caderno", CERTO, date(2026, 3, 6))),
    (14, NETA, ("caderno", ESPACO_DUPLO, date(2026, 3, 17)),
     ("caderno", MAIUSCULO, date(2026, 3, 30))),
    (26, AVO, ("caderno", ESPACO_ANTES, date(2026, 3, 24)), ("caderno", CERTO, date(2026, 4, 7))),
    (17, AVO, ("sistema", INVERTIDO, date(2026, 5, 5)), ("sistema", CERTO, date(2026, 5, 18))),
    (36, NETA, ("sistema", ESPACO_DUPLO, date(2026, 5, 11)),
     ("sistema", MAIUSCULO, date(2026, 5, 22))),
]
DATA_TROCADA = [
    (3, AVO, ("caderno", MAIUSCULO, date(2026, 3, 4)), ("caderno", MAIUSCULO, date(2026, 3, 16))),
    (25, AVO, ("caderno", INVERTIDO, date(2026, 3, 5)), ("caderno", INVERTIDO, date(2026, 3, 18))),
    (34, AVO, ("caderno", ESPACO_ANTES, date(2026, 3, 9)),
     ("caderno", ESPACO_ANTES, date(2026, 3, 20))),
]
PENDENTE_DE_VERDADE = [(39, NETA, ("sistema", MAIUSCULO, date(2026, 5, 22)), None)]
# Retiradas da semana da troca anotadas também no sistema
EM_DOBRO = [
    (31, AVO, ("sistema", ESPACO_ANTES, date(2026, 4, 14))),
    (6, AVO, ("sistema", ESPACO_DUPLO, date(2026, 4, 16))),
]
TOTAL_DE_PENDENCIAS = 14

DEPOIMENTOS = [
    ("Lúcia Amaral", "Coordenadora",
     "Trocamos o caderno pelo sistema entre 13 e 17 de abril. Naquela semana foi confuso: "
     "algumas retiradas podem ter sido anotadas nos dois."),
    ("Otávio Reis", "Voluntário",
     "Digitei o caderno inteiro em duas noites, copiando cada nome do jeito que estava. "
     "Coleciono livros antigos, sim, mas compro todos em sebo e guardo as notas."),
    ("Tereza Pinto", "Atendente",
     "Cada pessoa no balcão escrevia do seu jeito: letra maiúscula, sobrenome primeiro... "
     "Mas o telefone a gente sempre conferia, porque é por ele que cobramos."),
    ("Benício Rocha", "Suporte do sistema",
     "O programa leu as datas do caderno sozinho. É estrangeiro, mas não deu nenhum aviso."),
    ("Aurora Lins", "Leitora",
     "Devolvi todos os livros que peguei! Fantasma, eu? Só se for de tanto ler mistério."),
    ("Zoé Martins", "Voluntária",
     "A estante da casa de Otávio é enorme. Só digo isso."),
]


def data_importada(onde, dia):
    """Imita o programa: no caderno, lê o mês antes do dia sempre que for possível."""
    if onde == "caderno" and dia.day <= 12:
        return date(dia.year, dia.day, dia.month)
    return dia


def dia_util(dia):
    return dia.weekday() < 5


def escolher_registro(sorteio, dia):
    if dia < TROCA_INICIO:
        return "caderno"
    if dia > TROCA_FIM:
        return "sistema"
    return sorteio.choice(["caderno", "sistema"])


def gerar_movimentos(sorteio):
    """Devolve (onde, dia, tipo, livro, nome escrito, telefone)."""
    movimentos = []
    ocupado = {livro: [] for livro in range(1, len(LIVROS) + 1)}
    ja_leu = set()

    def anotar(tipo, livro, leitor, registro):
        onde, nome, dia = registro
        movimentos.append((onde, dia, tipo, livro, nome, LEITORES[leitor - 1][2]))

    for livro, leitor, retirada, devolucao in (
            GRAFIA_DIFERENTE + DATA_TROCADA + PENDENTE_DE_VERDADE):
        anotar("retirada", livro, leitor, retirada)
        if devolucao:
            anotar("devolução", livro, leitor, devolucao)
        ocupado[livro].append((retirada[2], devolucao[2] if devolucao else FIM))
        ja_leu.add((livro, LEITORES[leitor - 1][0]))
    for livro, leitor, retirada in EM_DOBRO:
        anotar("retirada", livro, leitor, retirada)

    feitos = 0
    while feitos < EMPRESTIMOS_COMUNS:
        livro = sorteio.randint(1, len(LIVROS))
        leitor = sorteio.randint(1, len(LEITORES))
        nome = LEITORES[leitor - 1][0]
        saida = INICIO + timedelta(days=sorteio.randint(0, (FIM - INICIO).days - 5))
        volta = saida + timedelta(days=sorteio.randint(4, 14))
        if volta > FIM or not dia_util(saida) or not dia_util(volta) or (livro, nome) in ja_leu:
            continue
        if any(saida <= fim and volta >= inicio for inicio, fim in ocupado[livro]):
            continue  # só existe um exemplar de cada livro
        onde_saiu, onde_voltou = (escolher_registro(sorteio, d) for d in (saida, volta))
        if data_importada(onde_voltou, volta) < data_importada(onde_saiu, saida):
            continue  # viraria uma pendência que não faz parte da história
        anotar("retirada", livro, leitor, (onde_saiu, nome, saida))
        anotar("devolução", livro, leitor, (onde_voltou, nome, volta))
        ocupado[livro].append((saida, volta))
        ja_leu.add((livro, nome))
        feitos += 1
    return sorted(movimentos, key=lambda m: (m[1], m[3], m[2]))


def gerar_pendencias(movimentos):
    """Aplica a regra do relatório: mesmo livro, nome idêntico e devolução na data ou depois."""
    devolucoes = [(livro, nome, data_importada(onde, dia))
                  for onde, dia, tipo, livro, nome, _ in movimentos if tipo == "devolução"]
    pendencias = []
    for onde, dia, tipo, livro, nome, _ in movimentos:
        lida = data_importada(onde, dia)
        if tipo == "retirada" and not any(
                d[0] == livro and d[1] == nome and d[2] >= lida for d in devolucoes):
            pendencias.append((livro, nome, lida.isoformat()))
    cadastrados = {leitor[0] for leitor in LEITORES}
    if len(pendencias) != TOTAL_DE_PENDENCIAS or any(p[1] in cadastrados for p in pendencias):
        raise ValueError(f"O relatório não bate com a história: {pendencias}")
    return sorted(pendencias, key=lambda p: p[2])


def inserir(conexao, tabela, linhas):
    """Insere as linhas numerando os ids a partir de 1."""
    marcas = ", ".join("?" * (len(linhas[0]) + 1))
    conexao.executemany(f"INSERT INTO {tabela} VALUES ({marcas})",
                        [(i, *linha) for i, linha in enumerate(linhas, 1)])


def main():
    movimentos = gerar_movimentos(random.Random(14))
    BANCO.unlink(missing_ok=True)
    conexao = sqlite3.connect(BANCO)
    try:
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.executescript(ESQUEMA)
        inserir(conexao, "leitores", LEITORES)
        inserir(conexao, "livros", [(titulo,) for titulo in LIVROS])
        inserir(conexao, "caderno", [(m[1].strftime("%d/%m/%Y"), *m[2:])
                                     for m in movimentos if m[0] == "caderno"])
        inserir(conexao, "sistema", [(m[1].isoformat(), *m[2:])
                                     for m in movimentos if m[0] == "sistema"])
        inserir(conexao, "pendencias", gerar_pendencias(movimentos))
        inserir(conexao, "depoimentos", DEPOIMENTOS)
        conexao.commit()
    finally:
        conexao.close()
    print(f"Banco criado: {BANCO}")


if __name__ == "__main__":
    main()
