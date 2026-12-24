"""Gera os arquivos do Caso 06.

ATENÇÃO, ALUNO: este arquivo contém a solução do caso. Só leia depois de terminar!

Uso: python gerar_dados.py
Basta ter o Python, sem instalar mais nada. O resultado é sempre o mesmo.
"""

import csv
from collections import Counter
from itertools import product
from pathlib import Path

PASTA = Path(__file__).parent

# Quem cada pessoa tirou no sorteio.
SORTEIO = {
    "Amália": "Jonas",
    "Benício": "Célia",
    "Caetano": "Heitor",
    "Célia": "Amália",
    "Davi": "Graça",
    "Dorinha": "Nilo",
    "Elza": "Davi",
    "Feliciano": "Teca",
    "Graça": "Caetano",
    "Heitor": "Dorinha",
    "Iara": "Benício",
    "Jonas": "Sílvio",
    "Lúcia": "Elza",
    "Nilo": "Lúcia",
    "Sílvio": "Iara",
    "Teca": "Feliciano",
}

# (para quem, descrição, embrulho), na ordem em que chegaram à mesa.
PRESENTES = [
    ("Jonas", "Caneca com notas musicais", "azul liso"),
    ("Graça", "Vaso de violetas", "papel pardo"),
    ("Dorinha", "Manta de tricô", "vermelho com laço"),
    ("Benício", "Jogo de dominó", "amarelo liso"),
    ("Nilo", "Garrafa térmica", "verde listrado"),
    ("Heitor", "Livro de receitas", "azul com estrelas"),
    ("Lúcia", "Caixa de bombons", "dourado"),
    ("Teca", "Estojo de aquarela", "branco com bolinhas"),
    ("Amália", "Agenda de 2027", "vermelho liso"),
    ("Iara", "Par de brincos", "prateado"),
    ("Dorinha", "Caixinha de música", "azul com estrelas"),
    ("Célia", "Guarda-chuva", "papel pardo"),
    ("Sílvio", "Carteira de couro", "preto liso"),
    ("Davi", "Lanterna de cabeça", "amarelo liso"),
    ("Elza", "Chapéu de praia", "branco com bolinhas"),
    ("Feliciano", "Kit de temperos", "dourado"),
]

SISTEMA = None

# (data, hora, autor, texto). O autor SISTEMA indica um aviso do aplicativo.
CONVERSA = [
    ("05/12", "10:00", SISTEMA, 'Amália criou o grupo "Amigo Secreto do Coral"'),
    ("05/12", "10:01", SISTEMA, "Amália adicionou os outros 15 participantes"),
    ("05/12", "10:04", "Amália", "Bom dia, coral! O sorteio está feito, e cada um já recebeu o "
     "seu nome no privado. A festa é no dia 19, às 19h, na sede."),
    ("05/12", "10:06", "Amália", "Quer trocar de papelzinho? Faça assim:\n"
     '1. Quem quer trocar escreve "TROCA com" e o nome da pessoa.\n'
     '2. A troca só vale quando a outra pessoa responder "FECHADO com" e o nome de quem pediu.\n'
     '3. Quem mudar de ideia escreve "CANCELA com" e o nome.\n'
     "Contem um ao outro, no privado, quem cada um tinha. Aqui no grupo, segredo!"),
    ("05/12", "10:09", "Feliciano", "E se eu tirar eu mesmo?"),
    ("05/12", "10:10", "Amália", "O site não deixa, Feliciano."),
    ("05/12", "10:11", "Feliciano", "Pena. Eu sei exatamente do que eu gosto."),
    ("05/12", "15:32", "Jonas", "TROCA com Lúcia"),
    ("05/12", "15:47", "Lúcia", "FECHADO com Jonas"),
    ("06/12", "08:20", SISTEMA, "Davi saiu do grupo"),
    ("06/12", "08:41", SISTEMA, "Amália adicionou Davi"),
    ("06/12", "08:42", "Davi", "Desculpem, foi meu neto que apertou o botão."),
    ("06/12", "11:15", "Heitor", "TROCA com Sílvio"),
    ("06/12", "11:15", "Heitor", "Tirei a mesma pessoa pelo terceiro ano seguido!"),
    ("06/12", "12:03", "Sílvio", "FECHADO com Heitor"),
    ("07/12", "09:30", "Teca", "TROCA com Graça"),
    ("07/12", "13:12", "Graça", "Deixa eu pensar no almoço."),
    ("07/12", "14:05", "Graça", "Pensei e almocei.\nFECHADO com Teca"),
    ("07/12", "18:22", "Benício", "TROCA com Teca"),
    ("07/12", "21:40", "Benício", "Teca, pode esquecer o meu pedido. Já tive uma ideia de presente."),
    ("08/12", "10:18", "Sílvio", "TROCA com Teca"),
    ("08/12", "10:55", "Teca", "FECHADO com Sílvio"),
    ("08/12", "19:02", "Célia", "Gente, o ensaio de quinta continua de pé?"),
    ("08/12", "19:10", "Amália", "Continua! Às 20h, com ou sem chuva."),
    ("10/12", "08:05", "Teca", "Meu celular está sem espaço, e este grupo não para. Vou sair e "
     "volto no domingo. Já sei o que vou dar!"),
    ("10/12", "08:06", SISTEMA, "Teca saiu do grupo"),
    ("10/12", "22:15", "Iara", "Ensaio lindo hoje. Só faltou o tenor acertar a entrada."),
    ("10/12", "22:17", "Heitor", "O tenor pede desculpas."),
    ("11/12", "21:14", "Sílvio", "CANCELA com Teca\n"
     "Achei o presente perfeito para a pessoa que eu tinha antes desta troca."),
    ("11/12", "21:16", "Iara", "Assunto sério: o pavê da festa leva passas?"),
    ("11/12", "21:17", "Feliciano", "Leva."),
    ("11/12", "21:17", "Lúcia", "Não leva!"),
    ("11/12", "21:25", "Jonas", "Se levar passas, eu canto desafinado de propósito."),
    ("12/12", "09:00", "Amália", "Votação encerrada: um pavê com passas e outro sem."),
    ("13/12", "18:02", SISTEMA, "Amália adicionou Teca"),
    ("13/12", "18:05", "Teca", "Voltei! Perdi alguma coisa?"),
    ("13/12", "18:07", "Feliciano", "Só a guerra do pavê."),
    ("14/12", "12:30", "Elza", "TROCA com Iara"),
    ("14/12", "12:48", "Iara", "FECHADO com Elza"),
    ("15/12", "20:10", "Teca", "Terminei o meu presente! Tricô dá trabalho, mas esquenta."),
    ("15/12", "20:31", "Nilo", "O meu é de comer. Só espero que chegue inteiro até sábado."),
    ("16/12", "07:50", "Sílvio", "O meu toca uma valsa quando a gente abre a tampa."),
    ("16/12", "08:15", "Davi", "O meu precisa de água duas vezes por semana."),
    ("18/12", "17:00", "Amália", "É amanhã! Deixem os presentes na mesa da entrada. Vou anotar "
     "tudo o que chegar, com o nome de quem vai receber."),
    ("19/12", "20:25", "Feliciano", "Mal distribuíram os presentes, e o Nilo já saiu com um "
     "pacote verde listrado debaixo do braço. Alguém sabe o que é?"),
    ("19/12", "20:52", "Caetano", "Pessoal, acho que esqueceram de mim. Não tem nada com o meu nome."),
    ("19/12", "20:54", "Dorinha", "Que estranho! Eu ganhei dois."),
    ("19/12", "20:58", "Heitor", "E o pacote do Nilo?"),
    ("20/12", "08:12", "Nilo", "Acordei com fama de ladrão. O pacote era meu! "
     "Saí cedo porque eu acordo às 5h."),
    ("20/12", "08:30", "Sílvio", "Eu comprei para a pessoa certa."),
    ("20/12", "08:33", "Teca", "Eu também!"),
    ("20/12", "08:40", "Amália", "Ninguém acusa mais ninguém. Vou pedir ajuda a quem entende "
     "de dados."),
]


def mensagens_do_grupo():
    """Devolve só as mensagens de pessoas, na ordem."""
    return [(autor, texto) for _, _, autor, texto in CONVERSA if autor is not SISTEMA]


def aplicar(palavra="FECHADO", so_primeira_linha=False, ordem=1):
    """Aplica as trocas ao sorteio. Os argumentos imitam os erros de quem investiga."""
    situacao = dict(SORTEIO)
    trocas = []
    for autor, texto in mensagens_do_grupo():
        linhas = texto.split("\n")
        for linha in linhas[:1] if so_primeira_linha else linhas:
            if linha.startswith(palavra + " com "):
                trocas.append((autor, linha.removeprefix(palavra + " com ")))
    for a, b in trocas[::ordem]:
        situacao[a], situacao[b] = situacao[b], situacao[a]
    return situacao


def ausentes(situacao):
    return set(SORTEIO) - set(situacao.values())


def conferir():
    """Garante que o caso tem uma solução só e que as armadilhas funcionam."""
    nomes = set(SORTEIO)
    festa = Counter(para for para, _, _ in PRESENTES)
    assert len(nomes) == len(PRESENTES) == 16
    assert set(SORTEIO.values()) == nomes
    assert all(quem != tirou for quem, tirou in SORTEIO.items())
    assert festa["Dorinha"] == 2 and nomes - set(festa) == {"Caetano"}

    trocado = aplicar()
    assert set(trocado.values()) == nomes
    assert all(quem != tirou for quem, tirou in trocado.items())
    assert trocado["Sílvio"] == "Caetano" and trocado["Teca"] == "Dorinha"

    # Só um dos quatro cenários para o cancelamento reproduz a festa.
    reproduzem = []
    for desfizeram in [(), ("Sílvio",), ("Teca",), ("Sílvio", "Teca")]:
        cenario = dict(trocado)
        for pessoa in desfizeram:
            cenario[pessoa] = {"Sílvio": "Dorinha", "Teca": "Caetano"}[pessoa]
        if Counter(cenario.values()) == festa:
            reproduzem.append(desfizeram)
    assert reproduzem == [("Sílvio",)]

    # Se cada pessoa pudesse ter ignorado qualquer troca, sobrariam duas versões:
    # Teca com Sílvio ou Teca com Heitor. A caixinha de música descarta a segunda.
    nomes_que_teve = {pessoa: [tirou] for pessoa, tirou in SORTEIO.items()}
    situacao = dict(SORTEIO)
    for autor, texto in mensagens_do_grupo():
        for linha in texto.split("\n"):
            if linha.startswith("FECHADO com "):
                outra = linha.removeprefix("FECHADO com ")
                situacao[autor], situacao[outra] = situacao[outra], situacao[autor]
                nomes_que_teve[autor].append(situacao[autor])
                nomes_que_teve[outra].append(situacao[outra])
    versoes = set()
    for destinos in product(*nomes_que_teve.values()):
        if Counter(destinos) == festa:
            compras = dict(zip(nomes_que_teve, destinos))
            versoes.add((tuple(sorted(p for p in compras if compras[p] == "Dorinha")),
                         compras["Sílvio"]))
    assert versoes == {(("Sílvio", "Teca"), "Dorinha"), (("Heitor", "Teca"), "Iara")}
    assert [p[0] for p in PRESENTES if "música" in p[1]] == ["Dorinha"]
    assert [p[0] for p in PRESENTES if "tricô" in p[1]] == ["Dorinha"]

    # Cada erro comum leva a um resultado que não combina com a festa.
    for erro in [{"palavra": "TROCA"}, {"so_primeira_linha": True}, {"ordem": -1}]:
        errado = aplicar(**erro)
        errado["Sílvio"] = "Dorinha"
        assert Counter(errado.values()) != festa, erro

    # Teca estava fora quando Sílvio cancelou; Davi já tinha voltado.
    textos = [texto for *_, texto in CONVERSA]
    cancelou = next(i for i, t in enumerate(textos) if t.startswith("CANCELA com Teca"))
    assert textos.index("Teca saiu do grupo") < cancelou < textos.index("Amália adicionou Teca")
    assert textos.index("Amália adicionou Davi") < cancelou

    # As datas estão em ordem, e o texto não confunde quem separa as partes.
    momentos = [(dia[3:], dia[:2], hora) for dia, hora, *_ in CONVERSA]
    assert momentos == sorted(momentos)
    assert all(": " not in texto for _, _, autor, texto in CONVERSA if autor is SISTEMA)
    assert [p[0] for p in PRESENTES if p[2] == "verde listrado"] == ["Nilo"]


def gravar_csv(nome, cabecalho, linhas):
    with open(PASTA / nome, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo, lineterminator="\n")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)


def main():
    conferir()
    gravar_csv("sorteio.csv", ["pessoa", "tirou"], SORTEIO.items())
    gravar_csv("presentes.csv", ["numero", "para", "descricao", "embrulho"],
               [(i, *presente) for i, presente in enumerate(PRESENTES, 1)])
    with open(PASTA / "conversa.txt", "w", encoding="utf-8", newline="\n") as arquivo:
        for dia, hora, autor, texto in CONVERSA:
            inicio = f"{dia}/2026 {hora} - "
            arquivo.write(inicio + (texto if autor is SISTEMA else f"{autor}: {texto}") + "\n")
    print("Arquivos criados: sorteio.csv, presentes.csv e conversa.txt")


if __name__ == "__main__":
    main()
