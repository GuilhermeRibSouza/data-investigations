"""Gera o banco do Caso 20.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Só precisa do Python, sem instalar nada. O resultado é sempre o mesmo.
O arquivo medicao-reserva.csv não vem daqui: ele tem linhas de um arquivo oficial de verdade.
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BANCO = Path(__file__).parent / "caso20.db"
SEMENTE = 1859
FUSO = timedelta(hours=5)  # em maio, Kearney está cinco horas atrás do UTC
TURNOS = {"manhã": 7, "tarde": 13, "noite": 19}
FAIXAS, PONTOS = 12, range(0, 401, 50)

ANTENA = datetime(2024, 5, 3)  # a revisão do trator 2
DESLOCAMENTO = 18  # em cm
TEMPESTADE = datetime(2024, 5, 10, 15, 10), datetime(2024, 5, 11, 19, 0)  # quando o GPS dali falhou
# Depois da revisão, o trator 2 saiu pouco: (turno, operador).
TRATOR_2 = {"05-03": ("tarde", "Marcus"), "05-04": ("tarde", "Lena"), "05-06": ("tarde", "Cody"),
            "05-13": ("tarde", "Lena"), "05-15": ("tarde", "Marcus"), "05-17": ("manhã", "Cody")}
CHUVA = {"04-26": 21, "04-27": 14, "05-07": 18, "05-08": 6}  # dias sem plantio, em mm

# De 10 a 11 de maio, a escala foi escrita à mão: (dia, turno, trator, operador).
FIM_DE_SEMANA = [
    ("05-10", "manhã", 1, "Marcus"), ("05-10", "manhã", 3, "Lena"),
    ("05-10", "tarde", 1, "Cody"), ("05-10", "tarde", 2, "Lena"), ("05-10", "tarde", 3, "Marcus"), ("05-10", "tarde", 4, "Earl"),
    ("05-10", "noite", 3, "Cody"),
    ("05-11", "manhã", 1, "Cody"), ("05-11", "manhã", 2, "Marcus"), ("05-11", "manhã", 3, "Lena"),
    ("05-11", "tarde", 1, "Marcus"), ("05-11", "tarde", 3, "Cody"), ("05-11", "tarde", 4, "Earl"),
]
MILLER = "05-16"  # o dia em que Cody plantou o campo dos ninhos
NINHOS = {4: (3, -190), 5: (6, -170), 9: (4, 200)}  # faixa: (ponto, desvio em cm)

DONOS = ["Abbott", "Barlow", "Carver", "Dalton", "Emery", "Foster", "Garrison", "Hobbs", "Ingram", "Jensen", "Keller",
         "Lowry", "Nolan", "Osborne", "Porter", "Quinn", "Ramsey", "Sutton", "Tucker", "Vance"]

DEPOIMENTOS = [
    ("Ruth Hadley", "gerente", "Peguei a hora em que cada campo ficou pronto, no registro dos tratores, e vi na escala quem trabalhava naquele turno. Em alguns, não havia ninguém, vai entender. Mas o nome do Cody aparece mais do que o de qualquer outro. E olhe que, em toda a temporada, ninguém me avisou de mudança nenhuma."),
    ("Cody Barnes", "operador", "Na sexta à noite, parei uns 35 minutos para fotografar o céu. Estava cor-de-rosa, nunca vi nada igual. Mas plantei com cuidado antes e depois: a tela dizia que estava tudo certo. Do campo dos Miller, prefiro não falar."),
    ("Lena Fischer", "operadora", "Naquela sexta, no meio da tarde, o trator ficou possuído. Puxava para um lado, puxava para o outro. Achei que o problema era eu."),
    ("Marcus Webb", "operador", "No sábado, cansei de brigar com a tela. Desliguei o piloto e terminei no volante, como o meu avô fazia."),
    ("Earl Dobbs", "operador", "O meu trator é de 1978 e não tem tela nenhuma. Plantei no mesmo fim de semana e não vi nada de estranho. No chão, pelo menos."),
    ("Hank Novak", "mecânico da oficina", "Mexi em três tratores nesta temporada. O 2 estava imundo, e lavei tudo: o que fica em cima da cabine saiu e voltou para o lugar. Todos saíram do pátio andando em linha reta."),
    ("Judy Keller", "dona de campo", "As minhas fileiras são retinhas. Só que, entre uma volta e outra do trator, sobra um vão largo, depois um estreito, depois um largo. O campo inteiro assim."),
    ("Nora Miller", "filha de donos de campo, 10 anos", "Em maio, tinha um killdeer se arrastando no nosso campo, com a asa quebrada. Só que não estava quebrada! Agora tem onze filhotes correndo por lá."),
]


def montar_escala(rng):
    """Um campo por turno e trator: (começo do turno, turno, trator, operador)."""
    escala = [(datetime.strptime(f"2024-{d}", "%Y-%m-%d"), t, n, o) for d, t, n, o in FIM_DE_SEMANA]
    dia = datetime(2024, 4, 22)
    while dia <= datetime(2024, 5, 18):
        texto = f"{dia:%m-%d}"
        if dia.weekday() != 6 and texto not in CHUVA and texto not in ("05-10", "05-11"):
            fixos = []
            if texto in TRATOR_2:
                turno, operador = TRATOR_2[texto]
                fixos = [(turno, 2, operador)]
                if operador != "Cody":
                    fixos.append(("noite", rng.choice([1, 3]), "Cody"))
            if texto == MILLER:
                fixos = [("manhã", 1, "Cody")]
            livres = [o for o in ("Marcus", "Lena", "Cody") if o not in [f[2] for f in fixos]]
            rng.shuffle(livres)
            tratores = (1, 2, 3) if dia < ANTENA else (1, 3)
            vagas = [(turno, n) for turno in TURNOS for n in tratores if (turno, n) not in [f[:2] for f in fixos]]
            for operador in livres:
                turno, trator = rng.choice([v for v in vagas if v[0] == "noite"] if operador == "Cody" else vagas)
                vagas.remove((turno, trator))
                fixos.append((turno, trator, operador))
            escala += [(dia, turno, trator, operador) for turno, trator, operador in fixos]
            if dia.weekday() in (1, 4):
                escala.append((dia, "tarde", 4, "Earl"))
        dia += timedelta(days=1)
    return sorted(escala, key=lambda e: (e[0], TURNOS[e[1]], e[2]))


def main():
    rng = random.Random(SEMENTE)
    escala = montar_escala(rng)
    codigos = [f"C{n:02d}" for n in range(1, len(escala) + 1)]
    rng.shuffle(codigos)

    miller = next(i for i, e in enumerate(escala) if f"{e[0]:%m-%d}" == MILLER and e[3] == "Cody")

    talhoes, faixas, medicoes = [], [], []
    keller = next(i for i, e in enumerate(escala) if e[2] == 2 and e[0] >= ANTENA and f"{e[0]:%m-%d}" != "05-10")
    for i, ((dia, turno, trator, operador), codigo) in enumerate(zip(escala, codigos)):
        agora = dia + timedelta(hours=TURNOS[turno], minutes=rng.randint(8, 20))
        desvios, erro = [], 0.0
        for faixa in range(1, FAIXAS + 1):
            if f"{dia:%m-%d}" == "05-10" and turno == "noite" and faixa == 7:
                agora += timedelta(minutes=35)  # a pausa para fotografar o céu
            dura = rng.randint(23, 25)
            manual = trator == 4
            if operador == "Marcus" and f"{dia:%m-%d}" == "05-11" and turno == "tarde" and faixa >= 8:
                manual = True
            ninho = NINHOS.get(faixa) if i == miller else None
            if ninho:
                dura += 6
            falha = TEMPESTADE[0] <= agora < TEMPESTADE[1] and not manual
            for k, ponto in enumerate(PONTOS):
                erro = 0.72 * erro + rng.gauss(0, 27) if falha else 0.0
                valor = erro + rng.gauss(0, 5.2 if manual else 1.6)
                if trator == 2 and dia >= ANTENA and not manual:
                    valor += DESLOCAMENTO
                if ninho:
                    valor += ninho[1] * {0: 1, 1: 0.55}.get(abs(k - ninho[0]), 0)
                desvios.append(abs(valor))
                medicoes.append((codigo, faixa, ponto, round(valor, 1)))
            fim = agora + timedelta(minutes=dura)
            faixas.append((trator, codigo, faixa, f"{agora + FUSO:%Y-%m-%d %H:%M}", f"{fim + FUSO:%Y-%m-%d %H:%M}", "manual" if manual or ninho else "automático"))
            agora = fim + timedelta(minutes=1)
        assert agora <= dia + timedelta(hours=TURNOS[turno] + 6)
        medio = sum(desvios) / len(desvios)
        assert medio > 11.5 or medio < 7, (codigo, medio)
        dono = "Miller" if i == miller else "Keller" if i == keller else rng.choice([d for d in DONOS if d != "Keller"])
        talhoes.append((codigo, dono, 40, rng.randrange(360, 721, 20) if medio > 10 else None))

    # Os tratores às vezes enviam a mesma linha de novo.
    faixas += rng.sample(faixas, 14)
    faixas.sort(key=lambda f: (f[3], f[0]))

    # A escala é escrita à mão, e cada um escreve de um jeito.
    formas = [str, str, str, str.upper, str.lower, lambda nome: nome + " "]
    livro = [(f"{d:%Y-%m-%d}", t, n, rng.choice(formas)(o)) for d, t, n, o in escala]

    oficina = [("2024-04-29", 3, "programa do GPS atualizado"),
               ("2024-05-03", 2, "revisão geral, das 8h às 11h: óleo, filtros e lavagem da cabine"),
               ("2024-05-09", 1, "pneu dianteiro trocado")]
    tempo, dia = [], datetime(2024, 4, 22)
    while dia <= datetime(2024, 5, 18):
        texto = f"{dia:%m-%d}"
        vento = {"04-30": 58, "05-06": 63, "05-10": 17, "05-11": 14, "05-15": 55}.get(texto, rng.randint(12, 40))
        tempo.append((f"{dia:%Y-%m-%d}", CHUVA.get(texto, 0), vento))
        dia += timedelta(days=1)

    BANCO.unlink(missing_ok=True)
    banco = sqlite3.connect(BANCO)
    banco.executescript("""
        CREATE TABLE campos (campo TEXT PRIMARY KEY, dono TEXT, acres INTEGER, desconto_pedido INTEGER);
        CREATE TABLE faixas (trator INTEGER, campo TEXT, faixa INTEGER, comeco_utc TEXT, fim_utc TEXT, piloto TEXT);
        CREATE TABLE medicoes (campo TEXT, faixa INTEGER, ponto_m INTEGER, desvio_cm REAL);
        CREATE TABLE escala (dia TEXT, turno TEXT, trator INTEGER, operador TEXT);
        CREATE TABLE oficina (dia TEXT, trator INTEGER, servico TEXT);
        CREATE TABLE tempo (dia TEXT, chuva_mm INTEGER, vento_kmh INTEGER);
        CREATE TABLE depoimentos (pessoa TEXT, papel TEXT, depoimento TEXT);
    """)
    tabelas = {"campos": sorted(talhoes), "faixas": faixas, "medicoes": sorted(medicoes), "escala": livro,
               "oficina": oficina, "tempo": tempo, "depoimentos": DEPOIMENTOS}
    for tabela, linhas in tabelas.items():
        banco.executemany(f"INSERT INTO {tabela} VALUES ({', '.join('?' * len(linhas[0]))})", linhas)
    banco.commit()
    banco.execute("VACUUM")
    banco.close()
    print("Banco criado: caso20.db.")


if __name__ == "__main__":
    main()
