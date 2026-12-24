"""Gera o banco SQLite do Caso 02.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Leia só depois de concluir!

Uso: python gerar_banco.py
Não precisa instalar nada além do Python. O resultado é sempre o mesmo.
"""

import random
import sqlite3
from pathlib import Path

BANCO = Path(__file__).with_name("caso02.db")
DIA = "2026-06-20"
DIFERENCA_DO_RELATORIO = 486

ESQUEMA = """
CREATE TABLE voluntarios (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    funcao TEXT NOT NULL
);
CREATE TABLE barracas (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    responsavel_id INTEGER NOT NULL REFERENCES voluntarios(id)
);
CREATE TABLE vendas (
    id INTEGER PRIMARY KEY,
    barraca_id INTEGER NOT NULL REFERENCES barracas(id),
    horario TEXT NOT NULL,
    valor INTEGER NOT NULL,
    situacao TEXT NOT NULL CHECK (situacao IN ('concluída', 'cancelada'))
);
CREATE TABLE pagamentos (
    id INTEGER PRIMARY KEY,
    venda_id INTEGER NOT NULL REFERENCES vendas(id),
    forma TEXT NOT NULL CHECK (forma IN ('dinheiro', 'pix')),
    valor INTEGER NOT NULL
);
CREATE TABLE fechamentos (
    id INTEGER PRIMARY KEY,
    barraca_id INTEGER NOT NULL UNIQUE REFERENCES barracas(id),
    dinheiro_contado INTEGER NOT NULL,
    pix_recebido INTEGER NOT NULL
);
CREATE TABLE depoimentos (
    id INTEGER PRIMARY KEY,
    voluntario_id INTEGER NOT NULL REFERENCES voluntarios(id),
    texto TEXT NOT NULL
);
"""

VOLUNTARIOS = [
    ("Célia Duarte", "Tesouraria"),
    ("Duda Martins", "Barraca"),
    ("Nando Alves", "Barraca"),
    ("Ivone Reis", "Barraca"),
    ("Paulo Siqueira", "Barraca"),
    ("Tainá Lopes", "Barraca"),
    ("Rafa Moura", "Relatórios"),
    ("Zeca Brandão", "Som e iluminação"),
    ("Lurdes Pinho", "Decoração"),
    ("Igor Vale", "Apoio geral"),
]

# nome, responsável, vendas comuns (quantidade, menor e maior valor),
# vendas pagas em duas partes, vendas canceladas, falta no dinheiro contado
BARRACAS = [
    ("Pastel", 2, (58, 10, 40), [24, 30, 36, 40, 28, 32, 38, 34, 38], [10, 14], 6),
    ("Bebidas", 3, (82, 6, 24), [18, 22], [14], 12),
    ("Milho", 4, (49, 8, 20), [14, 16], [], 2),
    ("Doces", 5, (55, 4, 18), [], [10], -2),
    ("Pescaria", 6, (38, 6, 26), [24, 26], [], 0),
]

DEPOIMENTOS = [
    (1, "Pelo relatório, vendemos R$ 486 a mais do que recebemos. Contei o dinheiro duas "
        "vezes e conferi o extrato do Pix: os valores do fechamento estão certos."),
    (2, "Saí às 20h e Igor ficou no meu lugar. Vendi muito pedido de família, e teve gente "
        "juntando Pix com trocado do bolso. A bicicleta é usada, comprei com o meu dinheiro."),
    (3, "Foi uma correria. Faltou nota pequena a noite toda, posso ter errado algum troco."),
    (4, "Quando alguém desistia, a gente marcava a venda como cancelada e não cobrava nada. "
        "Era o combinado em todas as barracas."),
    (7, "Fiz o relatório no sábado mesmo, morrendo de sono. Juntei as vendas com os "
        "pagamentos para depois separar Pix de dinheiro. Rodou sem erro, então mandei."),
    (8, "Duda apareceu de bicicleta nova no domingo. Só estou comentando."),
    (10, "Fiquei na barraca de pastel das 20h até o fim e entreguei a gaveta para Célia."),
]


def gerar_vendas(sorteio):
    """Devolve (barraca, horário, valor, situação, pagamentos), em ordem de horário."""
    vendas = []

    def vender(barraca, valor, situacao, pagamentos):
        horario = f"{DIA} {sorteio.randint(16, 21):02d}:{sorteio.randint(0, 59):02d}"
        vendas.append((barraca, horario, valor, situacao, pagamentos))

    for barraca, (_, _, comuns, divididas, canceladas, _) in enumerate(BARRACAS, 1):
        quantidade, menor, maior = comuns
        for _ in range(quantidade):
            valor = sorteio.randrange(menor, maior + 1, 2)
            forma = "pix" if sorteio.random() < 0.55 else "dinheiro"
            vender(barraca, valor, "concluída", [(forma, valor)])
        for valor in divididas:
            dinheiro = sorteio.randrange(4, valor - 5, 2)
            vender(barraca, valor, "concluída",
                   [("pix", valor - dinheiro), ("dinheiro", dinheiro)])
        for valor in canceladas:
            vender(barraca, valor, "cancelada", [])
    return sorted(vendas, key=lambda v: v[1])


def gerar_fechamentos(vendas):
    fechamentos = []
    for barraca, dados in enumerate(BARRACAS, 1):
        total = {"dinheiro": 0, "pix": 0}
        for venda in vendas:
            if venda[0] == barraca:
                for forma, valor in venda[4]:
                    total[forma] += valor
        fechamentos.append((barraca, total["dinheiro"] - dados[5], total["pix"]))
    return fechamentos


def inserir(conexao, tabela, linhas):
    """Insere as linhas numerando os ids a partir de 1."""
    marcas = ", ".join("?" * (len(linhas[0]) + 1))
    conexao.executemany(f"INSERT INTO {tabela} VALUES ({marcas})",
                        [(i, *linha) for i, linha in enumerate(linhas, 1)])


def conferir(conexao):
    """Garante que o caso fecha: a diferença do relatório precisa ser a da história."""
    relatorio, = conexao.execute(
        "SELECT SUM(v.valor) FROM vendas v LEFT JOIN pagamentos p ON p.venda_id = v.id"
    ).fetchone()
    recebido, = conexao.execute(
        "SELECT SUM(dinheiro_contado + pix_recebido) FROM fechamentos").fetchone()
    if relatorio - recebido != DIFERENCA_DO_RELATORIO:
        raise ValueError(f"A diferença deu {relatorio - recebido}, "
                         f"e não {DIFERENCA_DO_RELATORIO}.")


def main():
    vendas = gerar_vendas(random.Random(486))
    pagamentos = [(venda_id, forma, valor)
                  for venda_id, venda in enumerate(vendas, 1)
                  for forma, valor in venda[4]]
    BANCO.unlink(missing_ok=True)
    conexao = sqlite3.connect(BANCO)
    try:
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.executescript(ESQUEMA)
        inserir(conexao, "voluntarios", VOLUNTARIOS)
        inserir(conexao, "barracas", [b[:2] for b in BARRACAS])
        inserir(conexao, "vendas", [v[:4] for v in vendas])
        inserir(conexao, "pagamentos", pagamentos)
        inserir(conexao, "fechamentos", gerar_fechamentos(vendas))
        inserir(conexao, "depoimentos", DEPOIMENTOS)
        conferir(conexao)
        conexao.commit()
    finally:
        conexao.close()
    print(f"Banco criado: {BANCO}")


if __name__ == "__main__":
    main()
