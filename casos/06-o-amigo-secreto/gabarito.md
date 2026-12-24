# Gabarito do Caso 06

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os códigos abaixo são um caminho possível. Se o seu chega às mesmas respostas, também está certo. Rode-os na ordem, porque cada missão usa o que veio antes.

## Missão 1: leia a conversa

```python
with open("conversa.txt", encoding="utf-8") as arquivo:
    linhas = arquivo.read().splitlines()

print(len(linhas))
```

```text
58
```

Para ler tudo:

```python
for linha in linhas:
    print(linha)
```

O que é fato: Nilo saiu às 20:25 com um pacote verde listrado. O que é acusação: que o pacote era de Caetano. Ninguém disse ter visto isso.

## Missão 2: conte o que chegou

```python
import csv

with open("sorteio.csv", encoding="utf-8") as arquivo:
    sorteio = list(csv.DictReader(arquivo))

with open("presentes.csv", encoding="utf-8") as arquivo:
    presentes = list(csv.DictReader(arquivo))

print(len(sorteio), len(presentes))
```

```text
16 16
```

São 16 participantes e 16 presentes. Isso **sugere** que ninguém esqueceu de comprar e que o problema está no destino de um dos presentes. Sozinha, a contagem não prova: alguém poderia ter levado dois, e outra pessoa, nenhum. Também não mostra para quem cada presente era. Isso vem na próxima missão.

## Missão 3: quem ganhou quantos?

```python
ganhou = {}
for linha in sorteio:
    ganhou[linha["pessoa"]] = 0

for presente in presentes:
    ganhou[presente["para"]] += 1

for pessoa, total in ganhou.items():
    if total != 1:
        print(pessoa, total)
```

```text
Caetano 0
Dorinha 2
```

**A armadilha:** quem conta só a partir de `presentes` nunca vê Caetano, porque o nome dele não aparece lá.

E o pacote de Nilo?

```python
for presente in presentes:
    if presente["embrulho"] == "verde listrado":
        print(presente["para"], "-", presente["descricao"])
```

```text
Nilo - Garrafa térmica
```

Só um embrulho combina com a descrição de Feliciano, e o presente era **para o próprio Nilo**. A lista confirma o que ele disse no dia seguinte.

A lista também mostra que **nenhum presente chegou com o nome de Caetano**. Nilo não poderia ter levado da mesa um presente que nunca esteve lá, a não ser que Amália tenha deixado de anotá-lo.

## Missão 4: o sorteio estava certo?

```python
participantes = set()
sorteados = []
for linha in sorteio:
    participantes.add(linha["pessoa"])
    sorteados.append(linha["tirou"])
    if linha["pessoa"] == linha["tirou"]:
        print("Tirou a si mesmo:", linha["pessoa"])

print(participantes == set(sorteados))
print(len(sorteados) == len(set(sorteados)))
```

```text
True
True
```

Todos foram sorteados, ninguém saiu duas vezes e ninguém tirou a si mesmo. **O sorteio estava certo.** O problema veio depois. O `add` faz em um conjunto o que o `append` faz em uma lista.

## Missão 5: organize a conversa

```python
mensagens = []
for linha in linhas:
    if linha[16:19] == " - ":
        quando, resto = linha.split(" - ", 1)
        if ": " in resto:
            autor, texto = resto.split(": ", 1)
        else:
            autor, texto = "sistema", resto
        mensagens.append({"quando": quando, "autor": autor, "texto": texto})
    else:
        mensagens[-1]["texto"] += "\n" + linha

print(len(mensagens))
```

```text
52
```

As 58 linhas do arquivo formam 52 mensagens. As outras seis são continuações.

## Missão 6: refaça as trocas

```python
tirou = {}
for linha in sorteio:
    tirou[linha["pessoa"]] = linha["tirou"]

def trocar(situacao, a, b):
    situacao[a], situacao[b] = situacao[b], situacao[a]

situacao = tirou.copy()
for mensagem in mensagens:
    for parte in mensagem["texto"].split("\n"):
        if parte.startswith("FECHADO com "):
            a = mensagem["autor"]
            b = parte.split(" com ", 1)[1]
            trocar(situacao, a, b)
            print(f"{mensagem['quando']}  {a} fica com {situacao[a]}, e {b}, com {situacao[b]}")
```

```text
05/12/2026 15:47  Lúcia fica com Sílvio, e Jonas, com Elza
06/12/2026 12:03  Sílvio fica com Dorinha, e Heitor, com Iara
07/12/2026 14:05  Graça fica com Feliciano, e Teca, com Caetano
08/12/2026 10:55  Teca fica com Dorinha, e Sílvio, com Caetano
14/12/2026 12:48  Iara fica com Davi, e Elza, com Benício
```

Pelas trocas, quem deveria comprar para os dois?

```python
for pessoa, destino in situacao.items():
    if destino in ["Dorinha", "Caetano"]:
        print(pessoa, "->", destino)

print(set(situacao.values()) == participantes)
```

```text
Sílvio -> Caetano
Teca -> Dorinha
True
```

**Teca** compraria para Dorinha, e **Sílvio**, para Caetano. Cada pessoa ainda ganharia um presente: uma troca nunca deixa ninguém de fora, desde que **os dois lados** concordem sobre ela.

**As armadilhas:**

| Erro | O que acontece |
|---|---|
| Olhar só o sorteio original | Heitor e Graça parecem responsáveis, mas os dois já tinham passado o papelzinho |
| Aplicar as mensagens com `TROCA` | Entra o pedido de Benício a Teca, que nunca foi aceito |
| Olhar só a primeira linha de cada mensagem | Some a troca de Graça com Teca, porque o `FECHADO` está na segunda linha |
| Aplicar as trocas fora de ordem | Várias pessoas acabam com o nome errado |

## Missão 7: a história de um cancelamento

```python
for posicao, mensagem in enumerate(mensagens):
    texto = mensagem["texto"]
    if "CANCELA com " in texto:
        print(posicao, mensagem["quando"], mensagem["autor"], "-", texto)
    if mensagem["autor"] == "sistema":
        print(posicao, mensagem["quando"], texto)
```

```text
0 05/12/2026 10:00 Amália criou o grupo "Amigo Secreto do Coral"
1 05/12/2026 10:01 Amália adicionou os outros 15 participantes
9 06/12/2026 08:20 Davi saiu do grupo
10 06/12/2026 08:41 Amália adicionou Davi
25 10/12/2026 08:06 Teca saiu do grupo
28 11/12/2026 21:14 Sílvio - CANCELA com Teca
Achei o presente perfeito para a pessoa que eu tinha antes desta troca.
34 13/12/2026 18:02 Amália adicionou Teca
```

Sílvio cancelou a troca com Teca na sexta-feira, 11/12, às 21:14. Teca tinha saído do grupo no dia 10 e só voltou no dia 13. **Ela não recebeu o aviso.** Davi também saiu, mas voltou cinco dias antes do cancelamento.

Quando voltou, Teca perguntou se tinha perdido alguma coisa:

```python
for mensagem in mensagens[35:37]:
    print(mensagem["autor"], "-", mensagem["texto"])
```

```text
Teca - Voltei! Perdi alguma coisa?
Feliciano - Só a guerra do pavê.
```

Ninguém mencionou o cancelamento.

## Missão 8: teste a sua explicação

Antes da troca entre os dois, Sílvio tinha Dorinha e Teca tinha Caetano. Quem considera a troca desfeita volta a comprar para quem tinha antes.

```python
def contar(simulacao):
    total = {}
    for pessoa in simulacao:
        total[pessoa] = 0
    for destino in simulacao.values():
        total[destino] += 1
    return total

for silvio in ["Caetano", "Dorinha"]:
    for teca in ["Dorinha", "Caetano"]:
        simulacao = situacao.copy()
        simulacao["Sílvio"] = silvio
        simulacao["Teca"] = teca
        resultado = contar(simulacao)
        print(f"Sílvio compra para {silvio}, e Teca, para {teca}:",
              "Dorinha", resultado["Dorinha"], "| Caetano", resultado["Caetano"],
              "| igual à festa?", resultado == ganhou)
```

```text
Sílvio compra para Caetano, e Teca, para Dorinha: Dorinha 1 | Caetano 1 | igual à festa? False
Sílvio compra para Caetano, e Teca, para Caetano: Dorinha 0 | Caetano 2 | igual à festa? False
Sílvio compra para Dorinha, e Teca, para Dorinha: Dorinha 2 | Caetano 0 | igual à festa? True
Sílvio compra para Dorinha, e Teca, para Caetano: Dorinha 1 | Caetano 1 | igual à festa? False
```

| Sílvio achou que a troca... | Teca achou que a troca... | Resultado |
|---|---|---|
| valia | valia | um presente para cada um |
| valia | foi desfeita | dois para Caetano, nenhum para Dorinha |
| foi desfeita | valia | **dois para Dorinha, nenhum para Caetano** |
| foi desfeita | foi desfeita | um presente para cada um |

Dos quatro cenários, só um reproduz a festa: **Sílvio voltou atrás e Teca não soube.** É o mesmo cenário que a Missão 7 indicava, por outro caminho.

### Desafio extra: e se outra troca também falhou?

A simulação supõe que todas as outras trocas foram cumpridas. Sem essa suposição, sobra outra versão que também reproduz a festa: **Heitor e Sílvio ignoraram a troca entre eles.**

```python
simulacao = situacao.copy()
simulacao["Heitor"] = "Dorinha"
simulacao["Sílvio"] = "Iara"
print(contar(simulacao) == ganhou)
```

```text
True
```

Nessa versão, os presentes de Dorinha viriam de Heitor e Teca, e Sílvio teria comprado para Iara. Se outros pares também tiverem ignorado juntos a própria troca, a contagem não muda, mas quem deu os presentes de Dorinha continua sendo Teca com Sílvio ou Teca com Heitor. As contagens não separam as duas histórias. Por isso, a segunda evidência é **indispensável**.

### A segunda evidência

A lista não diz quem deu cada presente, mas quatro pessoas comentaram o seu no grupo:

| Quem | O que disse | Presente que combina | Para quem era |
|---|---|---|---|
| Teca | "Tricô dá trabalho, mas esquenta" | Manta de tricô | **Dorinha** |
| Sílvio | "Toca uma valsa quando a gente abre a tampa" | Caixinha de música | **Dorinha** |
| Nilo | "É de comer" | Caixa de bombons | Lúcia |
| Davi | "Precisa de água duas vezes por semana" | Vaso de violetas | Graça |

**A caixinha de música descarta a versão de Heitor.** O presente que toca uma valsa é o de Sílvio, e foi para Dorinha. Iara ganhou um par de brincos.

Os dois presentes de Dorinha combinam com Teca e Sílvio. As pistas de Nilo e Davi servem de teste: os dois não trocaram com ninguém, e os presentes foram mesmo para quem eles tiraram no sorteio. Isso mostra que as pistas do grupo são confiáveis.

O presente de Nilo poderia ser também o Kit de temperos, de Feliciano. Mas "é de comer" combina melhor com os bombons, e o sorteio diz que ele tirou Lúcia.

## Conclusão modelo

> **O que provavelmente aconteceu:** no dia 8, Sílvio passou Dorinha para Teca e ficou com Caetano. No dia 11, voltou atrás e avisou no grupo, mas Teca estava fora. Sílvio e Teca compraram para Dorinha, e ninguém comprou para Caetano.
>
> **Evidências:** as trocas aceitas, a saída de Teca antes do cancelamento, a simulação e as pistas dos dois sobre os próprios presentes. A simulação sozinha ainda permitiria que o segundo presente fosse de Heitor; a caixinha de música mostra que foi de Sílvio.
>
> **Sobre Nilo:** ele não levou nada de ninguém. Nenhum presente da lista era para Caetano, e o pacote verde listrado era dele.
>
> **Outras explicações possíveis:** alguém pode ter trocado as etiquetas, ou Amália pode ter anotado um nome errado. As pistas de Teca e Sílvio tornam isso menos provável.
>
> **O que os dados não mostram:** conversas particulares, quem pôs cada presente na mesa e se alguém contou a Teca sobre o cancelamento.
>
> **Confiança:** alta em que os dois compraram para Dorinha e em que Nilo não tem culpa. Média a alta no motivo, porque ninguém confirmou que Teca não soube.
>
> **O que mudar:** um cancelamento também só deveria valer depois da resposta da outra pessoa.

## Epílogo

Na reunião de segunda-feira, Amália leu a conversa em voz alta. Sílvio e Teca se olharam, fizeram as contas e ficaram vermelhos ao mesmo tempo.

Os dois tinham dito a verdade: cada um comprou mesmo para a pessoa que achava certa.

Caetano saiu da reunião com um presente de Sílvio, outro de Teca e a garrafa térmica de Nilo, que fez questão de emprestá-la "para o café das 5h". Caetano agradeceu e disse que, às 5h, prefere dormir.

O pavê sem passas acabou primeiro. O outro, Feliciano levou para casa.

## O que levar deste caso

- **Conte antes de acusar.** A lista já mostrava que nenhum presente tinha chegado para Caetano.
- **Quem falta não aparece sozinho.** Comece a contagem pela lista de quem deveria estar lá.
- **A ordem importa.** Quando um fato depende do anterior, repita os acontecimentos na sequência.
- **Enviado não é o mesmo que recebido.** Um aviso só funciona quando chega a quem precisa dele.
- **Simule a sua explicação.** Se ela não reproduz o que aconteceu, falta alguma coisa. Se outra também reproduz, procure uma evidência que separe as duas.
- **Duas pessoas podem dizer a verdade e, mesmo assim, discordar.** Cada uma conta o que sabia.
