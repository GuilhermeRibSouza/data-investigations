"""Gera o banco SQLite do Caso 01.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Leia só depois de concluir!

Uso: python gerar_banco.py
Não precisa instalar nada além do Python. O resultado é sempre o mesmo.
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BANCO = Path(__file__).with_name("caso01.db")
DIAS = ["2026-03-09", "2026-03-10", "2026-03-11", "2026-03-12", "2026-03-13"]
NOITE_DO_CASO = "2026-03-12"
DIA_SEGUINTE = "2026-03-13"
EXTRACAO = "2026-03-13 09:00"  # nada no banco é posterior a este momento

ESQUEMA = """
CREATE TABLE funcionarios (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    cargo TEXT NOT NULL
);
CREATE TABLE turnos (
    id INTEGER PRIMARY KEY,
    funcionario_id INTEGER NOT NULL REFERENCES funcionarios(id),
    inicio TEXT NOT NULL,
    fim TEXT NOT NULL
);
CREATE TABLE acessos (
    id INTEGER PRIMARY KEY,
    funcionario_id INTEGER NOT NULL REFERENCES funcionarios(id),
    local TEXT NOT NULL,
    direcao TEXT NOT NULL CHECK (direcao IN ('entrada', 'saida')),
    horario TEXT NOT NULL
);
CREATE TABLE entregas (
    id INTEGER PRIMARY KEY,
    descricao TEXT NOT NULL,
    destinatario_id INTEGER REFERENCES funcionarios(id),
    peso_kg REAL NOT NULL,
    prateleira TEXT NOT NULL,
    recebido_em TEXT NOT NULL,
    retirado_em TEXT
);
CREATE TABLE chamados (
    id INTEGER PRIMARY KEY,
    aberto_por INTEGER NOT NULL REFERENCES funcionarios(id),
    local TEXT NOT NULL,
    descricao TEXT NOT NULL,
    aberto_em TEXT NOT NULL,
    fechado_em TEXT
);
CREATE TABLE depoimentos (
    id INTEGER PRIMARY KEY,
    funcionario_id INTEGER NOT NULL REFERENCES funcionarios(id),
    texto TEXT NOT NULL
);
"""

# id, nome, cargo, início e fim do turno (fim menor que início = dia seguinte)
FUNCIONARIOS = [
    (1, "Marta Figueiredo", "Coordenadora", "07:00", "16:00"),
    (2, "Bruno Tavares", "Operador de empilhadeira", "07:00", "16:00"),
    (3, "Caio Menezes", "Conferente", "14:30", "23:20"),
    (4, "Davi Rocha", "Separador", "07:00", "16:00"),
    (5, "Helena Prado", "Compradora", "08:00", "17:00"),
    (6, "Jorge Antunes", "Porteiro", "06:00", "18:00"),
    (7, "Lívia Sampaio", "Conferente", "09:00", "18:30"),
    (8, "Neide Barbosa", "Auxiliar de limpeza", "17:00", "23:30"),
    (9, "Osvaldo Pires", "Porteiro", "18:00", "06:00"),
    (10, "Rita Camargo", "Separadora", "13:00", "22:00"),
    (11, "Sônia Leal", "Analista de RH", "08:00", "17:00"),
    (12, "Tiago Nunes", "Técnico de TI", "09:00", "18:00"),
]
MARTA, CAIO, LIVIA, NEIDE, OSVALDO, RITA, TIAGO = 1, 3, 7, 8, 9, 10, 12

# Locais visitados em horários sorteados durante o dia
LOCAIS_DIURNOS = {
    1: ["Escritório", "Depósito", "Refeitório"],
    2: ["Doca", "Depósito", "Refeitório"],
    3: ["Doca", "Depósito"],
    4: ["Depósito", "Doca", "Refeitório"],
    5: ["Escritório", "Refeitório"],
    7: ["Doca", "Depósito", "Refeitório"],
    10: ["Depósito", "Doca", "Refeitório"],
    11: ["Escritório", "Refeitório"],
    12: ["Escritório", "Refeitório"],
}

# Rotina fixa após as 17h em uma noite comum: funcionário, local, entrada, saída
NOITE_COMUM = [
    (NEIDE, "Sala de Manutenção", "17:06", "17:14"),
    (RITA, "Depósito", "19:05", "19:22"),
    (NEIDE, "Refeitório", "20:00", "20:25"),
    (CAIO, "Depósito", "20:10", "20:26"),
    (CAIO, "Refeitório", "21:00", "21:40"),
    (RITA, "Depósito", "21:14", "21:30"),
    (NEIDE, "Depósito", "22:15", "22:38"),
    (CAIO, "Depósito", "22:45", "22:54"),
    (NEIDE, "Sala de Manutenção", "23:15", "23:22"),
]

# Na noite do caso, o leitor do Depósito fica sem registrar das 22:10 às 22:50
NOITE_CASO = [
    (NEIDE, "Sala de Manutenção", "17:07", "17:15"),
    (LIVIA, "Depósito", "17:52", "18:08"),
    (RITA, "Depósito", "19:02", "19:20"),
    (NEIDE, "Refeitório", "20:01", "20:24"),
    (CAIO, "Depósito", "20:10", "20:25"),
    (RITA, "Depósito", "21:15", "21:30"),
    (CAIO, "Refeitório", "22:05", "22:52"),
    (TIAGO, "Escritório", "22:12", "22:48"),
    (NEIDE, "Sala de Manutenção", "22:33", "22:41"),
    (CAIO, "Depósito", "23:05", "23:12"),
    (NEIDE, "Sala de Manutenção", "23:16", "23:23"),
]

PRODUTOS = [
    ("Caixa de papel A4", 12.5), ("Fita adesiva (fardo)", 4.2),
    ("Etiquetas térmicas", 3.1), ("Luvas de proteção", 2.4),
    ("Filme stretch", 9.0), ("Copos descartáveis", 3.6),
    ("Lâmpadas LED", 5.0), ("Detergente (galão)", 5.3),
    ("Canetas e pranchetas", 2.0), ("Pilhas recarregáveis", 1.5),
]

DEPOIMENTOS = [
    (MARTA, "A cafeteira foi comprada com a vaquinha da equipe e era surpresa: pouca gente "
            "sabia. Cheguei às 7h30 no Depósito para buscá-la e a prateleira estava vazia."),
    (LIVIA, "Passei no Depósito no fim da tarde e a caixa estava lá na P-07. Saí por volta "
            "das 18h08. Era uma caixa de papelão comum, sem nada escrito."),
    (OSVALDO, "Movimento normal na portaria. O Caio saiu às 23h20 com uma caixa debaixo do "
              "braço, meio apressado. Não perguntei o que era."),
    (CAIO, "Jantei, passei no Depósito para pegar uma coisa minha e fui embora. O que tinha "
           "na caixa é assunto meu, prefiro não comentar."),
    (RITA, "Separei meus pedidos e saí às 22h. Não reparei na P-07, estava com pressa."),
    (TIAGO, "Fiquei até mais tarde por causa de uma atualização. Passei boa parte da noite "
            "no Escritório resolvendo um problema de sistema."),
    (NEIDE, "Noite corrida, choveu muito e fiquei correndo com balde e rodo. De cafeteira eu "
            "não sei, nem sabia que tinham comprado uma! Só vi caixa de papelão."),
]


def somar(horario, minutos):
    momento = datetime.strptime(horario, "%Y-%m-%d %H:%M") + timedelta(minutes=minutos)
    return momento.strftime("%Y-%m-%d %H:%M")


def dia_seguinte(dia):
    return somar(f"{dia} 00:00", 24 * 60)[:10]


def gerar_turnos():
    turnos = []
    for dia in DIAS:
        for pessoa, _, _, inicio, fim in FUNCIONARIOS:
            if pessoa == TIAGO and dia == NOITE_DO_CASO:
                inicio, fim = "14:00", "23:00"
            dia_fim = dia if fim > inicio else dia_seguinte(dia)
            turnos.append((pessoa, f"{dia} {inicio}", f"{dia_fim} {fim}"))
    return turnos


def gerar_acessos(sorteio, turnos):
    acessos = []

    def visita(pessoa, local, entrada, saida):
        acessos.append((pessoa, local, "entrada", entrada))
        acessos.append((pessoa, local, "saida", saida))

    # O porteiro que fecha a madrugada de domingo para segunda
    acessos.append((OSVALDO, "Portaria", "saida", "2026-03-09 06:03"))

    for pessoa, inicio, fim in turnos:
        dia = inicio[:10]
        saida = somar(fim, sorteio.randint(0, 4))
        if dia == NOITE_DO_CASO:
            saida = {CAIO: f"{dia} 23:20", RITA: f"{dia} 22:02",
                     TIAGO: f"{dia} 23:04"}.get(pessoa, saida)
        visita(pessoa, "Portaria", somar(inicio, -sorteio.randint(0, 6)), saida)

        for hora in range(int(inicio[11:13]) + 1, min(int(fim[11:13]), 17)):
            if pessoa in LOCAIS_DIURNOS and sorteio.random() < 0.6:
                entrada = f"{dia} {hora:02d}:{sorteio.randint(0, 35):02d}"
                local = sorteio.choice(LOCAIS_DIURNOS[pessoa])
                visita(pessoa, local, entrada, somar(entrada, sorteio.randint(5, 20)))

    for dia in DIAS[:4]:
        if dia == NOITE_DO_CASO:
            for pessoa, local, entrada, saida in NOITE_CASO:
                visita(pessoa, local, f"{dia} {entrada}", f"{dia} {saida}")
        else:
            for pessoa, local, entrada, saida in NOITE_COMUM:
                ajuste = sorteio.randint(-3, 3)
                visita(pessoa, local, somar(f"{dia} {entrada}", ajuste),
                       somar(f"{dia} {saida}", ajuste))

    visita(MARTA, "Depósito", f"{DIA_SEGUINTE} 07:30", f"{DIA_SEGUINTE} 07:38")
    return sorted((a for a in acessos if a[3] <= EXTRACAO), key=lambda a: a[3])


def gerar_entregas(sorteio):
    entregas = [
        ("Cafeteira espresso", MARTA, 9.4, "P-07", "2026-03-12 15:40", None),
        ("Kit de crochê para iniciantes", CAIO, 0.8, "P-02", "2026-03-12 11:25",
         "2026-03-12 23:09"),
    ]
    for dia in DIAS[:4]:
        for _ in range(9):
            produto, peso = sorteio.choice(PRODUTOS)
            # P-06 a P-08 ficam de fora: só a cafeteira estava sob a goteira
            prateleira = sorteio.choice(["P-01", "P-02", "P-03", "P-04", "P-05", "P-09", "P-10"])
            recebido = f"{dia} {sorteio.randint(8, 15):02d}:{sorteio.randint(0, 59):02d}"
            retirado = None
            if dia != NOITE_DO_CASO and sorteio.random() < 0.8:
                retirado = (f"{dia_seguinte(dia)} "
                            f"{sorteio.randint(9, 15):02d}:{sorteio.randint(0, 59):02d}")
            entregas.append((produto, None, peso, prateleira, recebido, retirado))
    return sorted(entregas, key=lambda e: e[4])


CHAMADOS = [
    (5, "Escritório", "Impressora puxando duas folhas por vez.",
     "2026-03-09 10:12", "2026-03-09 11:05"),
    (2, "Doca", "Lâmpada queimada na vaga 2.", "2026-03-10 08:40", "2026-03-10 14:20"),
    (11, "Refeitório", "Micro-ondas não gira o prato.", "2026-03-11 12:31", None),
    (TIAGO, "Depósito", "Leitor de crachá fora do ar. Porta em modo livre: abre sem crachá e "
     "sem registrar.", "2026-03-12 22:10", "2026-03-12 22:50"),
    (NEIDE, "Depósito", "Goteira forte sobre as prateleiras P-06 a P-08. Balde no lugar, "
     "precisa trocar a telha.", "2026-03-12 22:18", None),
]


def inserir(conexao, tabela, linhas):
    """Insere as linhas numerando os ids a partir de 1."""
    marcas = ", ".join("?" * (len(linhas[0]) + 1))
    conexao.executemany(f"INSERT INTO {tabela} VALUES ({marcas})",
                        [(i, *linha) for i, linha in enumerate(linhas, 1)])


def main():
    sorteio = random.Random(417)
    turnos = gerar_turnos()
    BANCO.unlink(missing_ok=True)
    conexao = sqlite3.connect(BANCO)
    try:
        conexao.execute("PRAGMA foreign_keys = ON")
        conexao.executescript(ESQUEMA)
        inserir(conexao, "funcionarios", [f[1:3] for f in FUNCIONARIOS])
        inserir(conexao, "turnos", turnos)
        inserir(conexao, "acessos", gerar_acessos(sorteio, turnos))
        inserir(conexao, "entregas", gerar_entregas(sorteio))
        inserir(conexao, "chamados", CHAMADOS)
        inserir(conexao, "depoimentos", DEPOIMENTOS)
        conexao.commit()
    finally:
        conexao.close()
    print(f"Banco criado: {BANCO}")


if __name__ == "__main__":
    main()
