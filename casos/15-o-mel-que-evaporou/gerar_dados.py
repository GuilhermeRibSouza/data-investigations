"""Gera os arquivos do Caso 15.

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
SAFRAS = {2026: (date(2026, 6, 1), date(2026, 10, 9)), 2027: (date(2027, 6, 1), date(2027, 10, 8))}
BALANCA_NOVA = date(2027, 8, 2)
BALDE_VAZIO = 2  # libras, que a balança nova soma ao mel
SEMENTE = 81  # uma sorte em que as comparações ficam claras

MESES = {6: "06_jun", 7: "07_jul", 8: "08_ago", 9: "09_set", 10: "10_out"}
JUNE, WALT = "A07", "A19"
# nome, marca na tampa, anos na cooperativa, colmeias em 2026, colmeias em 2027, libras por balde, libras por colmeia
APICULTORES = {f"A{n:02d}": (p[0], p[1], *map(int, p[2:])) for n, p in enumerate((x.split(",") for x in """Abigail Stone,estrela,12,14,15,44,40
Bernard Cole,âncora,8,10,10,22,38
Clara Whitman,folha,5,8,9,18,42
Dennis Boyd,ferradura,15,16,15,47,37
Edith Lang,lua,21,9,9,20,41
Frances Reed,trevo,3,6,8,30,39
June Hollis,sino,20,26,26,39,44
Gordon Pike,machado,17,18,17,50,36
Harold Finch,chave,25,12,12,33,41
Irene Walsh,pinha,9,11,12,26,43
Jacob Marsh,peixe,4,7,8,24,37
Kate Sutton,sol,6,13,13,41,42
Leonard Hayes,roda,14,15,14,48,38
Marina Duarte,flor,7,12,14,36,45
Norman Bell,pinheiro,18,10,10,19,40
Olive Grant,maçã,11,9,9,28,41
Peggy Shaw,pena,13,14,13,43,39
Quentin Moss,coruja,2,5,7,21,36
Walt Perkins,moinho,31,22,3,37,42
Ruth Abbott,coração,16,11,11,31,43
Samuel Dean,barco,10,16,16,49,37
Thelma York,xícara,22,8,8,17,42
Vernon Clark,montanha,19,13,12,45,38
Wendy Price,borboleta,1,4,6,25,35""".split("\n")), 1)}


def uteis(inicio, fim):
    """Os dias em que a cooperativa abre: de segunda a sábado."""
    return [d for d in (inicio + timedelta(days=n) for n in range((fim - inicio).days + 1)) if d.weekday() < 6]


def gerar(rng):
    """Devolve as entregas verdadeiras, com o dono, o peso real e o destino de cada balde."""
    entregas = []
    for safra, (inicio, fim) in SAFRAS.items():
        dias = uteis(inicio, fim)
        for codigo, (_, marca, _, c26, c27, balde, rende) in APICULTORES.items():
            total = (c26 if safra == 2026 else c27) * rende * rng.uniform(0.92, 1.08) * (1 if safra == 2026 else 0.97)
            for dia in rng.choices(dias, k=max(3, round(total / balde))):
                peso = min(56, max(12, round(balde * rng.uniform(0.78, 1.22))))
                entregas.append({"dono": codigo, "apicultor": codigo, "data": dia, "peso": peso, "marca": marca})
    entregas.sort(key=lambda e: (e["data"], rng.random()))
    for n, e in enumerate(entregas, 1):
        e["entrega"] = f"E{n:04d}"
        e["recebeu"] = rng.choices(["June", "Pete", "Rosa"], [50, 28, 22])[0]
        saida = e["data"] + timedelta(days=rng.randint(1, 8))
        e["saida"] = saida + timedelta(days=saida.weekday() == 6)
        e["potes"] = e["peso"] - (rng.random() < e["peso"] * 0.012)  # a cera que fica no filtro
        e["nova"] = e["data"] >= BALANCA_NOVA
        e["balanca"] = e["peso"] + BALDE_VAZIO * e["nova"]

    # June passa 14 entregas dela para Walt.
    dela = [e for e in entregas if e["dono"] == JUNE and date(2027, 6, 21) <= e["data"] <= date(2027, 10, 1)]
    for e in rng.sample(dela, 14):
        e["apicultor"] = WALT

    # Alguns baldes emprestados, com a marca de outra pessoa.
    comuns = [e for e in entregas if e["dono"] not in (JUNE, WALT)]
    for e in rng.sample(comuns, 9):
        e["marca"] = APICULTORES[rng.choice([c for c in APICULTORES if c not in (e["dono"], JUNE, WALT)])][1]

    # Em algumas noites, uma tempestade derruba a luz e a cerca apaga. Em quatro delas, o urso vem.
    noites = [SAFRAS[2027][0] + timedelta(days=n) for n in range(137)]
    apagada = set(rng.sample(noites[20:130], 14))
    visitas = sorted(rng.sample(sorted(n for n in apagada if n >= date(2027, 7, 1)), 4))
    for n, noite in enumerate(visitas):
        la = [e for e in entregas if e["data"] <= noite < e["saida"] and e["dono"] != JUNE and "urso" not in e]
        for e in rng.sample(la, 2 if n == 2 else 1):
            e["urso"] = noite
    return entregas, noites, apagada, visitas


def registrar(rng, entregas):
    """Escreve as entregas como cada balança exportou, com algumas linhas repetidas."""
    antiga, nova = [], []
    repetidas = set(id(e) for e in rng.sample([e for e in entregas if e["nova"] and "urso" not in e and e["dono"] != JUNE], 4))
    for e in entregas:
        for _ in range(1 + (id(e) in repetidas)):
            codigo = e["apicultor"]
            if e["nova"]:
                codigo = rng.choices([codigo, codigo.lower(), f" {codigo}", f"{codigo} "], [72, 14, 7, 7])[0]
            (nova if e["nova"] else antiga).append((e["entrega"], codigo, e["data"], e["recebeu"], e["balanca"]))
    linhas = [(f"R{n:04d}", *x) for n, x in enumerate(antiga + nova, 1)]
    return linhas[:len(antiga)], linhas[len(antiga):]


def alterar(rng, entregas):
    """O histórico de alterações: o sistema guarda quem mexeu e onde, mas não o que havia antes."""
    linhas = []
    for e in entregas:
        if e["apicultor"] != e["dono"]:
            linhas.append((e["entrega"], e["data"], f"17h{rng.randint(31, 58)}", "June", "apicultor"))
    outras = [e for e in entregas if e["data"].year == 2027 and e["apicultor"] == e["dono"] and "urso" not in e]
    for n, e in enumerate(rng.sample(outras, 7)):
        linhas.append((e["entrega"], e["data"], f"{rng.randint(9, 16):02d}h{rng.randint(0, 59):02d}", "Pete" if n < 4 else "Rosa", "data"))
    linhas.sort(key=lambda x: (x[1], x[2]))
    return [(f"M{n:02d}", *x) for n, x in enumerate(linhas, 1)]


def contar(entregas, noites, apagada):
    """A contagem de baldes do galpão, no fim do dia e na manhã seguinte."""
    linhas = []
    for noite in noites:
        la = [e for e in entregas if e["data"] <= noite < e["saida"] and e.get("urso", noite) >= noite]
        levados = sum(e.get("urso") == noite for e in la)
        linhas.append((noite, "desligada" if noite in apagada else "ligada", len(la), len(la) - levados))
    return linhas


def conferir(entregas, antiga, nova, alteracoes, galpao):
    """Garante que cada pista sustenta a solução e que as explicações erradas podem ser descartadas."""
    da_safra = [e for e in entregas if e["data"].year == 2027]
    envasadas = [e for e in da_safra if "urso" not in e]
    recebido = sum(x[5] for x in antiga + nova if x[3].year == 2027)
    falta = recebido - sum(e["potes"] for e in envasadas)
    tara = BALDE_VAZIO * sum(e["nova"] for e in envasadas)
    urso = sum(e["balanca"] for e in da_safra if "urso" in e)
    repetido = recebido - sum(e["balanca"] for e in da_safra)
    filtro = sum(e["peso"] - e["potes"] for e in envasadas)
    assert falta == tara + urso + repetido + filtro and 760 <= falta <= 860
    assert tara > 0.45 * falta and urso < 0.27 * falta and repetido < 0.2 * falta

    # As 14 entregas que June alterou foram todas para os potes, e parecem explicar boa parte da falta.
    dela = [e for e in entregas if e["apicultor"] != e["dono"]]
    assert len(dela) == 14 and all("urso" not in e for e in dela)
    assert 0.6 < sum(e["balanca"] for e in dela) / falta < 0.72

    # A diferença por balde salta em agosto e não depende do peso, de quem recebeu nem do tempo no galpão.
    def media(grupo):
        grupo = list(grupo)
        return sum(e["balanca"] - e["potes"] for e in grupo) / len(grupo)
    novas = [e for e in envasadas if e["nova"]]
    assert all(2 <= e["balanca"] - e["potes"] <= 3 for e in novas) and media(e for e in envasadas if not e["nova"]) < 0.6
    assert max(media(e for e in novas if e["recebeu"] == r) for r in ("June", "Pete", "Rosa")) - media(novas) < 0.12
    curtos, longos = ([e for e in novas if ((e["saida"] - e["data"]).days <= 4) == c] for c in (True, False))
    assert abs(media(curtos) - media(longos)) < 0.12

    # Por colmeia, só June e Walt fogem do normal em 2027. Em 2026, ninguém.
    for safra, coluna in ((2026, 3), (2027, 4)):
        mel = Counter()
        for e in entregas:
            if e["data"].year == safra:
                mel[e["apicultor"]] += e["balanca"]
        por_colmeia = {c: mel[c] / a[coluna] for c, a in APICULTORES.items()}
        ordem = sorted(por_colmeia, key=por_colmeia.get)
        if safra == 2027:
            assert ordem[0] == JUNE and ordem[-1] == WALT and por_colmeia[WALT] > 3 * por_colmeia[ordem[-2]]
            assert por_colmeia[JUNE] < 0.8 * por_colmeia[ordem[1]]
        else:
            assert por_colmeia[ordem[-1]] < 1.5 * por_colmeia[ordem[0]]

    # Os baldes só somem com a cerca desligada, e nem sempre que ela está desligada.
    sumiu = {g[0]: g[2] - g[3] for g in galpao if g[2] != g[3]}
    assert len(sumiu) == 4 and sum(sumiu.values()) == 5 and all(g[1] == "desligada" for g in galpao if g[0] in sumiu)
    assert min(g[2] for g in galpao if g[1] == "desligada") >= 4 and galpao[-1][3] == 0
    assert sum(x[4] == "June" for x in alteracoes) == 14 and len({x[1] for x in alteracoes}) == len(alteracoes)
    return falta


def main():
    rng = random.Random(SEMENTE)
    entregas, noites, apagada, visitas = gerar(rng)
    antiga, nova = registrar(rng, entregas)
    alteracoes = alterar(rng, entregas)
    galpao = contar(entregas, noites, apagada)
    conferir(entregas, antiga, nova, alteracoes, galpao)

    def gravar(nome, cabecalho, dados):
        with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, lineterminator="\n")
            escritor.writerow(cabecalho)
            escritor.writerows(dados)

    gravar("balanca_antiga.csv", ["registro", "entrega", "apicultor", "data", "recebeu", "libras"], antiga)
    gravar("balanca_nova.csv", ["registro", "entrega", "socio", "data", "recebeu", "peso"], nova)
    gravar("envase.csv", ["entrega", "data_envase", "dias_no_galpao", "marca", "libras_em_potes"],
           [(e["entrega"], e["saida"], (e["saida"] - e["data"]).days, e["marca"], e["potes"])
            for e in sorted(entregas, key=lambda e: (e["saida"], e["entrega"])) if "urso" not in e])
    gravar("apicultores.csv", ["apicultor", "nome", "marca_da_tampa", "anos_na_cooperativa", "colmeias_2026", "colmeias_2027"],
           [(c, *a[:5]) for c, a in APICULTORES.items()])
    gravar("dias.csv", ["dia", "safra", "mes"],
           [(d, f"safra {ano}", MESES[d.month]) for ano in SAFRAS for d in
            (date(ano, 6, 1) + timedelta(days=n) for n in range(153)) if d.month in MESES])
    gravar("galpao.csv", ["noite", "cerca", "baldes_a_noite", "baldes_de_manha"], galpao)
    gravar("alteracoes.csv", ["alteracao", "entrega", "data", "hora", "quem", "campo"], alteracoes)
    achados = [f"{v.day + 1} de {('', 'julho', 'agosto', 'setembro', 'outubro')[v.month - 6]}"
               if (v + timedelta(days=1)).month == v.month else f"1º de {('julho', 'agosto', 'setembro', 'outubro')[v.month - 6]}"
               for v in (visitas[0], visitas[2])]
    gravar("depoimentos.csv", ["pessoa", "papel", "depoimento"], [
        ("Harold Finch", "tesoureiro e apicultor", "Os números não têm sentimentos. Falta mel, e alguém mexeu nos registros. Ela mesma confirma."),
        ("June Hollis", "recepção e apicultora", "Mexi em 14, sim. Mel, não tirei uma colher. O resto eu explico depois de falar com uma pessoa."),
        ("Pete Novak", "recepção", "A balança nova é uma beleza: põe o balde, aperta um botão e pronto. Na velha, eram três passos. Pena que a internet daqui não acompanha."),
        ("Rosa Lind", "recepção", "Tempestade derruba a luz, e a cerca do galpão apaga junto. Já pedi uma bateria. Para mim, o mel evapora no calor, parado lá dentro."),
        ("Abe Turner", "lava os baldes", "São todos iguais, emprestados pela cooperativa. Lavo uns 40 por semana, e cada um pesa duas libras, vazio. As minhas costas que o digam. Às vezes as tampas se misturam, mas é raro."),
        ("Nell Brooks", "envase", "Eu peso o mel já nos potes. Um pouco de cera fica no filtro, menos de uma libra por balde. Sempre foi assim."),
        ("Walt Perkins", "apicultor", "O inverno foi duro com as minhas abelhas. Este ano, quase não tive o que levar à cooperativa."),
        ("Dale Whitcomb", "vizinho", f"Achei uma tampa toda mordida perto do riacho na manhã de {achados[0]}. E mais duas na manhã de {achados[1]}. Pegada de urso não falta."),
        ("Marina Duarte", "apicultora", "Conheço June há sete anos. Se ela diz que explica depois, eu espero."),
    ])
    print("Oito arquivos .csv criados.")


if __name__ == "__main__":
    main()
