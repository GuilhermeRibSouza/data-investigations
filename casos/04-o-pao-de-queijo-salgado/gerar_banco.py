"""Gera o banco SQLite do Caso 04.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Leia só depois de concluir!

Uso: python gerar_banco.py
Não precisa instalar nada além do Python. O resultado é sempre o mesmo.
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BANCO = Path(__file__).with_name("caso04.db")
SEG, TER, QUA, QUI, SEX, SAB = (f"2026-08-0{dia}" for dia in range(3, 9))

ESQUEMA = """
CREATE TABLE funcionarios (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    cargo TEXT NOT NULL
);
CREATE TABLE aparelhos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL
);
CREATE TABLE alteracoes (
    id INTEGER PRIMARY KEY,
    aparelho_id INTEGER NOT NULL REFERENCES aparelhos(id),
    sequencia INTEGER NOT NULL,
    horario TEXT NOT NULL,
    funcionario_id INTEGER NOT NULL REFERENCES funcionarios(id),
    ingrediente TEXT NOT NULL,
    quantidade INTEGER NOT NULL
);
CREATE TABLE alarmes (
    id INTEGER PRIMARY KEY,
    toque INTEGER NOT NULL,
    aparelho_id INTEGER NOT NULL REFERENCES aparelhos(id),
    sequencia INTEGER NOT NULL,
    horario TEXT NOT NULL
);
CREATE TABLE estoque (
    id INTEGER PRIMARY KEY,
    horario TEXT NOT NULL,
    ingrediente TEXT NOT NULL,
    quantidade INTEGER NOT NULL,
    uso TEXT NOT NULL
);
CREATE TABLE depoimentos (
    id INTEGER PRIMARY KEY,
    funcionario_id INTEGER NOT NULL REFERENCES funcionarios(id),
    texto TEXT NOT NULL
);
"""

FUNCIONARIOS = [
    ("Lia Monteiro", "Proprietária"),
    ("Mirtes Azevedo", "Padeira"),
    ("Jonas Prado", "Aprendiz"),
    ("Nilo Barreto", "Forneiro"),
    ("Cida Ramos", "Atendente"),
]
LIA, MIRTES, JONAS, NILO, CIDA = range(1, 6)

APARELHOS = [("Computador do balcão",), ("Tablet da cozinha",), ("Forno",),
             ("Balança da despensa",)]
COMPUTADOR, TABLET, FORNO, BALANCA = range(1, 5)

# O tablet passou a noite de sexta e o começo do sábado com o relógio adiantado
ADIANTADO = timedelta(minutes=47)
ERRO_INICIO, ERRO_FIM = f"{SAB} 00:00", f"{SAB} 07:00"

# Horários reais: aparelho, momento, funcionário, ingrediente, nova quantidade
ALTERACOES = [
    (COMPUTADOR, f"{SEG} 09:10", MIRTES, "polvilho", 1000),
    (COMPUTADOR, f"{SEG} 09:11", MIRTES, "leite", 500),
    (COMPUTADOR, f"{SEG} 09:12", MIRTES, "queijo", 350),
    (COMPUTADOR, f"{SEG} 09:13", MIRTES, "óleo", 120),
    (COMPUTADOR, f"{SEG} 09:14", MIRTES, "sal", 25),
    (COMPUTADOR, f"{TER} 10:05", MIRTES, "queijo", 400),
    (COMPUTADOR, f"{QUA} 11:20", LIA, "sal", 22),
    (TABLET, f"{QUI} 10:40", JONAS, "leite", 480),
    (COMPUTADOR, f"{QUI} 14:15", MIRTES, "leite", 500),
    (TABLET, f"{SEX} 15:20", JONAS, "óleo", 110),
    (COMPUTADOR, f"{SEX} 16:05", MIRTES, "sal", 20),
    (COMPUTADOR, f"{SEX} 16:20", MIRTES, "óleo", 120),
    (TABLET, f"{SAB} 05:52", JONAS, "polvilho", 2000),
    (TABLET, f"{SAB} 05:53", JONAS, "leite", 1000),
    (TABLET, f"{SAB} 05:54", JONAS, "queijo", 800),
    (TABLET, f"{SAB} 05:56", JONAS, "óleo", 240),
    (TABLET, f"{SAB} 05:58", JONAS, "sal", 40),
    (COMPUTADOR, f"{SAB} 06:18", MIRTES, "sal", 80),
    (TABLET, f"{SAB} 07:48", LIA, "sal", 40),
]

ALARMES = [f"{SEX} 13:30", f"{SEX} 16:30", f"{SAB} 05:30", f"{SAB} 06:10", f"{SAB} 06:50",
           f"{SAB} 07:30", f"{SAB} 08:10"]

# Massas de pão de queijo: momento, polvilho, queijo e sal usados
MASSAS = [
    (f"{SEG} 13:00", 1000, 350, 25),
    (f"{TER} 13:00", 1000, 400, 25),
    (f"{QUA} 13:00", 1000, 400, 22),
    (f"{QUI} 13:00", 1000, 400, 22),
    (f"{SEX} 13:00", 1000, 400, 22),
    (f"{SEX} 17:00", 1000, 400, 20),
    (f"{SAB} 07:05", 2000, 800, 80),
    (f"{SAB} 08:02", 2000, 800, 40),
]
SAL_CONTADO = 384

DEPOIMENTOS = [
    (LIA, "Provei às 7h42 e quase chorei, de tão salgado. Corrigi o sal no tablet e refizemos "
          "a massa a tempo da prova. Às 8h30, pesei o que restava no pote de sal: "
          f"{SAL_CONTADO} g."),
    (MIRTES, "Dobrei o sal pouco depois do segundo alarme do dia, como sempre faço, porque "
             "costumam esquecer. Ninguém me avisou que já estava dobrado."),
    (JONAS, "Dobrei a receita inteira pouco antes das 6h, inclusive o sal. E avisei Mirtes, sim. "
            "A proposta da outra padaria não tem nada a ver com isso."),
    (NILO, "Quem pesa os ingredientes sou eu, e ponho o que a tela mandar. Faltou luz na sexta à "
           "noite, mas o forno e a balança têm bateria."),
    (CIDA, "Jonas recebeu proposta da padaria da esquina, que também está no concurso. Não estou "
           "dizendo nada, só achei curioso."),
]


def horario_no_aparelho(aparelho, momento):
    if aparelho == TABLET and ERRO_INICIO <= momento <= ERRO_FIM:
        adiantado = datetime.strptime(momento, "%Y-%m-%d %H:%M") + ADIANTADO
        return adiantado.strftime("%Y-%m-%d %H:%M")
    return momento


def numerar_eventos():
    """Conta os eventos de cada aparelho na ordem real, sem depender do relógio."""
    eventos = [(a[0], a[1]) for a in ALTERACOES]
    eventos += [(aparelho, momento) for momento in ALARMES
                for aparelho in range(1, len(APARELHOS) + 1)]
    contagem, sequencia = {}, {}
    for aparelho, momento in sorted(eventos, key=lambda e: e[1]):
        contagem[aparelho] = contagem.get(aparelho, 0) + 1
        sequencia[aparelho, momento] = contagem[aparelho]
    return sequencia


def gerar_estoque():
    movimentos = [(f"{SEG} 08:00", "polvilho", 15000, "reposição"),
                  (f"{SEG} 08:01", "queijo", 6000, "reposição"),
                  (f"{SEG} 08:02", "sal", 1000, "reposição")]
    movimentos += [(f"{dia} {'08:30' if dia == SEG else '05:40'}", "sal", -60, "pão francês")
                   for dia in (SEG, TER, QUA, QUI, SEX, SAB)]
    for momento, polvilho, queijo, sal in MASSAS:
        for ingrediente, quantidade in (("polvilho", polvilho), ("queijo", queijo), ("sal", sal)):
            movimentos.append((momento, ingrediente, -quantidade, "pão de queijo"))
    return sorted(movimentos)


def massas_que_nao_batem(alteracoes_do_sal):
    """Conta as massas em que o sal usado difere do valor em vigor na receita."""
    erros = 0
    for momento, _, _, usado in MASSAS:
        em_vigor = max(a for a in alteracoes_do_sal if a[0] <= momento)[1]
        erros += em_vigor != usado
    return erros


def conferir():
    """Garante que só a correção certa concorda com o estoque."""
    real, registrada, descontada = [], [], []
    for aparelho, momento, _, ingrediente, quantidade in ALTERACOES:
        if ingrediente == "sal":
            no_aparelho = horario_no_aparelho(aparelho, momento)
            sem_47 = no_aparelho
            if aparelho == TABLET:
                sem_47 = (datetime.strptime(no_aparelho, "%Y-%m-%d %H:%M")
                          - ADIANTADO).strftime("%Y-%m-%d %H:%M")
            real.append((momento, quantidade))
            registrada.append((no_aparelho, quantidade))
            descontada.append((sem_47, quantidade))
    erros = [massas_que_nao_batem(ordem) for ordem in (registrada, descontada, real)]
    if erros != [1, 1, 0]:
        raise ValueError(f"As ordens não se comportam como na história: {erros}")
    saldo = sum(m[2] for m in gerar_estoque() if m[1] == "sal")
    if saldo != SAL_CONTADO:
        raise ValueError(f"O saldo de sal deu {saldo}, e não {SAL_CONTADO}.")


def inserir(conexao, tabela, linhas):
    """Insere as linhas numerando os ids a partir de 1."""
    marcas = ", ".join("?" * (len(linhas[0]) + 1))
    conexao.executemany(f"INSERT INTO {tabela} VALUES ({marcas})",
                        [(i, *linha) for i, linha in enumerate(linhas, 1)])


def main():
    conferir()
    sequencia = numerar_eventos()
    alteracoes = [(aparelho, sequencia[aparelho, momento],
                   horario_no_aparelho(aparelho, momento), *resto)
                  for aparelho, momento, *resto in ALTERACOES]
    alarmes = [(toque, aparelho, sequencia[aparelho, momento],
                horario_no_aparelho(aparelho, momento))
               for toque, momento in enumerate(ALARMES, 1)
               for aparelho in range(1, len(APARELHOS) + 1)]
    BANCO.unlink(missing_ok=True)
    conexao = sqlite3.connect(BANCO)
    try:
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.executescript(ESQUEMA)
        inserir(conexao, "funcionarios", FUNCIONARIOS)
        inserir(conexao, "aparelhos", APARELHOS)
        inserir(conexao, "alteracoes", sorted(alteracoes, key=lambda a: a[2]))
        inserir(conexao, "alarmes", alarmes)
        inserir(conexao, "estoque", gerar_estoque())
        inserir(conexao, "depoimentos", DEPOIMENTOS)
        conexao.commit()
    finally:
        conexao.close()
    print(f"Banco criado: {BANCO}")


if __name__ == "__main__":
    main()
