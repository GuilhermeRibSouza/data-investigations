# Gabarito do Caso 18

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os códigos seguem a ordem das missões e cada um usa o que veio antes.

**Resumo:** não houve um culpado, e sim **três causas**. A fumaça dos incêndios no Canadá veio duas vezes, de 6 a 8 de junho e de 29 de junho a 1º de julho. Em 4 de julho, foram muito provavelmente os fogos de artifício. O churrasco de Otis explica **um dia só**, 24 de junho. Ele deve **282 dólares**, de um total de 3.195.

## Missão 1: o tamanho do problema

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

banco = sqlite3.connect("caso18.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

print(pd.read_sql("""
    SELECT motivo, COUNT(*) AS reclamacoes, SUM(reembolso) AS dolares
    FROM reclamacoes
    GROUP BY motivo
    ORDER BY dolares DESC
""", banco))

print(pd.read_sql("""
    SELECT AVG(julianday(r.dia) - julianday(p.dia)) AS media,
           MIN(julianday(r.dia) - julianday(p.dia)) AS menor,
           MAX(julianday(r.dia) - julianday(p.dia)) AS maior
    FROM reclamacoes AS r
    JOIN pedidos AS p ON p.pedido = r.pedido
    WHERE r.motivo = 'cheiro de fumaça'
""", banco))
```

```text
             motivo  reclamacoes  dolares
0  cheiro de fumaça          160     3195
1            mancha           42      852
2          amassado           35      765
3            atraso           16      321
   media  menor  maior
0  2.825    1.0    6.0
```

Foram 160 reclamações de fumaça, que custaram 3.195 dólares. Elas chegaram de um a seis dias **depois** da secagem, quando o cliente abriu o pacote. Por isso, o dia da reclamação espalha o problema e aponta para dias inocentes. Para achar a causa, use o dia em que a roupa secou.

## Missão 2: que dias foram ruins?

```python
dias = pd.read_sql("""
    SELECT p.dia,
           COUNT(*) AS pedidos,
           COUNT(r.pedido) AS reclamacoes,
           ROUND(100.0 * COUNT(r.pedido) / COUNT(*), 1) AS porcento
    FROM pedidos AS p
    LEFT JOIN reclamacoes AS r ON r.pedido = p.pedido AND r.motivo = 'cheiro de fumaça'
    GROUP BY p.dia
""", banco)

print(len(dias), "dias")
print(dias.sort_values("porcento", ascending=False).head(10))
```

```text
38 dias
           dia  pedidos  reclamacoes  porcento
6   2023-06-07       37           27      73.0
7   2023-06-08       36           18      50.0
5   2023-06-06       62           28      45.2
29  2023-06-30       59           21      35.6
33  2023-07-04       58           16      27.6
23  2023-06-24       65           14      21.5
28  2023-06-29       58           10      17.2
30  2023-07-01       76           11      14.5
8   2023-06-09       61            2       3.3
22  2023-06-23       63            2       3.2
```

Em 7 e 8 de junho, metade da roupa foi para as secadoras, e só 37 e 36 pedidos secaram no varal. Pela contagem, o dia 7 (27 reclamações) parece um pouco **melhor** do que o dia 6 (28). Pela porcentagem, ele foi muito pior: 73%, contra 45%.

## Missão 3: os grupos

```python
dias["data"] = pd.to_datetime(dias["dia"])

plt.bar(dias["data"], dias["porcento"])
plt.title("Pedidos com cheiro de fumaça")
plt.xlabel("Dia em que a roupa secou")
plt.ylabel("% dos pedidos")
plt.ylim(0, 100)
plt.xticks(rotation=45)
plt.show()

ruins = dias[dias["porcento"] > 10]
print(ruins[["dia", "pedidos", "reclamacoes", "porcento"]])
print("Maior valor nos outros dias:", dias.loc[dias["porcento"] <= 10, "porcento"].max())
```

```text
           dia  pedidos  reclamacoes  porcento
5   2023-06-06       62           28      45.2
6   2023-06-07       37           27      73.0
7   2023-06-08       36           18      50.0
23  2023-06-24       65           14      21.5
28  2023-06-29       58           10      17.2
29  2023-06-30       59           21      35.6
30  2023-07-01       76           11      14.5
33  2023-07-04       58           16      27.6
Maior valor nos outros dias: 3.3
```

![Porcentagem de pedidos com cheiro de fumaça por dia: barras altas de 6 a 8 de junho, em 24 de junho, de 29 de junho a 1º de julho e em 4 de julho, e quase nada no resto](imagens/dias.png)

O normal vai de zero a pouco mais de 3%. Oito dias fogem disso, em **quatro grupos**: 6 a 8 de junho, 24 de junho, 29 de junho a 1º de julho, e 4 de julho.

## Missão 4: norte e sul

```python
lados = pd.read_sql("""
    SELECT p.dia, p.varal, 100.0 * COUNT(r.pedido) / COUNT(*) AS porcento
    FROM pedidos AS p
    LEFT JOIN reclamacoes AS r ON r.pedido = p.pedido AND r.motivo = 'cheiro de fumaça'
    GROUP BY p.dia, p.varal
""", banco)
lados = lados[lados["dia"].isin(ruins["dia"])]

print(lados.pivot_table(index="dia", columns="varal", values="porcento").round())
print(pd.read_sql("SELECT * FROM registros", banco))
```

```text
varal       norte   sul
dia                    
2023-06-06   42.0  48.0
2023-06-07   73.0  73.0
2023-06-08   52.0  47.0
2023-06-24   44.0   0.0
2023-06-29   14.0  20.0
2023-06-30   39.0  32.0
2023-07-01   18.0  12.0
2023-07-04   24.0  31.0
          dia                                               registro
0  2023-06-07                  metade da roupa foi para as secadoras
1  2023-06-08                  metade da roupa foi para as secadoras
2  2023-06-10     Otis usou a churrasqueira elétrica no terraço dele
3  2023-06-14                              trocamos a marca do sabão
4  2023-06-20                                  conserto da máquina 2
5  2023-06-24  Otis acendeu a churrasqueira a carvão, das 15h às 23h
6  2023-07-01     Otis usou a churrasqueira elétrica no terraço dele
7  2023-07-04                           feriado; abrimos normalmente
```

Em 24 de junho, o cheiro pegou **só o varal norte**, encostado no terraço de Otis: 14 dos 32 pedidos, e nenhum dos 33 do sul. O caderno registra a churrasqueira a carvão naquele dia, das 15h às 23h, e Otis admite que a acendeu. Tudo combina.

Nos outros dias, os dois lados sofreram. A causa era maior do que um terraço. As diferenças pequenas entre norte e sul, de poucos pedidos, são obra do acaso.

**E a churrasqueira elétrica?** Ela foi usada em 10 de junho e em 1º de julho. O segundo dia teve cheiro, e isso parece incriminar Otis. Mas o sul sofreu quase tanto quanto o norte, e em 10 de junho, com a mesma churrasqueira, não houve **nenhuma** reclamação.

## Missão 5: o grupo maior

Quem pesquisa `New York June 7 2023` encontra o céu laranja. A fumaça de incêndios florestais no Canadá desceu até Nova York e cobriu a cidade inteira. Isso combina com os dois varais sofrendo igual. Duas fontes, entre muitas (em inglês):

| Fonte | O que diz |
|---|---|
| [MLB](https://www.mlb.com/news/yankees-white-sox-game-postponed-on-june-7-2023), a liga de beisebol | O jogo dos Yankees de 7 de junho foi adiado por causa da qualidade do ar |
| [Defensoria pública da cidade](https://advocate.nyc.gov/reports/orange-sky-red-alert-review-air-quality-emergencies-nyc) (*Public Advocate*) | Um relatório sobre a resposta da cidade à fumaça de junho |

Esse grupo explica 73 reclamações. Os outros três continuam em aberto.

## Missão 6: a resposta de Marge

**O erro na conta.** Marge tirou o que **reclamaram** de 6 a 8 de junho, e não o que **secou** nesses dias:

```python
fumaca = pd.read_sql("""
    SELECT p.dia AS secou, r.dia AS reclamou, r.reembolso
    FROM reclamacoes AS r
    JOIN pedidos AS p ON p.pedido = r.pedido
    WHERE r.motivo = 'cheiro de fumaça'
""", banco)

for data in ["reclamou", "secou"]:
    parte = fumaca[fumaca[data].between("2023-06-06", "2023-06-08")]
    print(data, "de 6 a 8 de junho:", len(parte), "reclamações,", parte["reembolso"].sum(), "dólares")
```

```text
reclamou de 6 a 8 de junho: 25 reclamações, 510 dólares
secou de 6 a 8 de junho: 73 reclamações, 1392 dólares
```

Ela descontou 510 dólares. O certo eram 1.392.

**A medição.** Agora, o argumento dela: a fumaça durou só três dias?

```python
ar = pd.read_csv("https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_2023.zip")

queens = ar[(ar["State Name"] == "New York") & (ar["county Name"] == "Queens")]
queens = queens[["Date", "AQI", "Defining Parameter"]]
queens.columns = ["dia", "indice", "parametro"]
queens.to_sql("ar_queens", banco, if_exists="replace", index=False)

juntos = pd.read_sql("""
    SELECT p.dia, a.indice, a.parametro,
           ROUND(100.0 * COUNT(r.pedido) / COUNT(*), 1) AS porcento
    FROM pedidos AS p
    LEFT JOIN reclamacoes AS r ON r.pedido = p.pedido AND r.motivo = 'cheiro de fumaça'
    LEFT JOIN ar_queens AS a ON a.dia = p.dia
    GROUP BY p.dia
""", banco)
print(juntos[(juntos["porcento"] > 10) | (juntos["indice"] > 100)])

plt.scatter(juntos["indice"], juntos["porcento"])
ponto = juntos[juntos["dia"] == "2023-06-24"].iloc[0]
plt.annotate("24 de junho", (ponto["indice"], ponto["porcento"]), xytext=(6, 6), textcoords="offset points")
plt.title("Cada ponto é um dia")
plt.xlabel("Índice oficial do ar no Queens")
plt.ylabel("% dos pedidos com cheiro")
plt.show()
```

```text
           dia  indice parametro  porcento
5   2023-06-06     183     PM2.5      45.2
6   2023-06-07     278     PM2.5      73.0
7   2023-06-08     187     PM2.5      50.0
23  2023-06-24      53     PM2.5      21.5
28  2023-06-29     111     PM2.5      17.2
29  2023-06-30     159     PM2.5      35.6
30  2023-07-01     112     Ozone      14.5
33  2023-07-04     165     PM2.5      27.6
```

![Cada ponto é um dia: quanto maior o índice, mais cheiro, com um ponto fora do padrão, 24 de junho](imagens/indice.png)

O ar piorou de novo de 29 de junho a 1º de julho e em 4 de julho. O cheiro subiu junto. Marge estava errada: a fumaça não durou só três dias.

**O vento.** Se ele levasse a fumaça do carvão até o varal sul, isso teria aparecido em 24 de junho, o único dia em que sabemos que Otis acendeu o carvão. Naquele dia, o sul não teve **nenhuma** reclamação. O argumento era bom, mas os dados não o apoiam.

Um dia não combina: **24 de junho**. O índice era comum, 53, e houve muito cheiro, só no norte. A causa estava ao lado, e não no ar da cidade.

O contrário também acontece: em 11 de junho, o índice chegou a 100 e ninguém reclamou. O índice ajuda a explicar, mas não adivinha cada dia. Nestes dados, o ar da cidade só deixou cheiro forte a partir de 111.

Repare também em 1º de julho: o índice subiu, mas o parâmetro é `Ozone`. A próxima missão trata disso.

## Missão 7: uma causa para cada grupo

| Dias | Índice | Causa | Prova | Confiança |
|---|---|---|---|---|
| 6 a 8 de junho | 183, 278 e 187 | Fumaça do Canadá | Notícias, medição e os dois varais | Alta |
| 24 de junho | 53 | Churrasco de Otis | Só o varal norte, o caderno e o próprio Otis | Alta |
| 29 e 30 de junho | 111 e 159 | A fumaça do Canadá, de novo | [Gizmodo](https://gizmodo.com/canadian-wildfire-smoke-wrecked-nyc-air-quality-again-1850595179), [amNY](https://www.amny.com/new-york/air-quality-alert-nyc-june-28-29-2023/), medição e os dois varais | Alta |
| 1º de julho | 112 | A mesma fumaça, no fim | [Aviso do estado](https://www.governor.ny.gov/news/governor-hochul-announces-regional-air-quality-health-advisories-saturday-july-1-three-day) e os dois varais | Média para alta |
| 4 de julho | 165 | Fogos da Independência | [NYU Langone](https://nyulangone.org/news/new-york-citys-fireworks-display-prompts-temporary-surge-air-pollution), medição e os dois varais | Média para alta |

Há menos notícias sobre 29 de junho do que sobre o dia 30. A do amNY, da véspera, é uma previsão. Se você escreveu "confiança média" para ele, está certo também.

**Por que os fogos?** O índice de 4 de julho parece com o de 30 de junho, e seria fácil culpar o Canadá outra vez. Mas a data é um feriado nacional, com um grande show sobre o rio que separa Manhattan do Queens. Pesquisadores da NYU mediram o ar de perto naquela noite: as partículas dispararam e levaram horas para baixar. E a roupa ficava no varal até perto da meia-noite.

O índice diário sozinho **não separa** os fogos do Canadá. Quem quiser mais certeza pode olhar os dados de hora em hora, no [AirNow](https://files.airnowtech.org/): no Queens, a subida daquele dia começou por volta das 22h. O canal [News 12](https://bronx.news12.com/2023/07/05/nyc-air-quality-hits-unhealthy-levels-after-july-4-fireworks/5VB3QRFpdHlQVQFLTvAcbT) também ligou o ar ruim aos fogos.

**E o ozônio de 1º de julho?** O ozônio é um [gás que se forma com sol e poluição](https://www.epa.gov/ground-level-ozone-pollution/ground-level-ozone-basics), e não fumaça. Seria fácil concluir que o Canadá não teve nada com aquele dia. Mas a tabela só mostra o **pior** poluente. O aviso do estado para 1º de julho fala em partículas da fumaça dos incêndios na região da cidade.

A EPA também publica um [arquivo só de partículas](https://aqs.epa.gov/aqsweb/airdata/download_files.html). Nele, o Queens marca **111** em 1º de julho, o mesmo de 29 de junho. O ozônio ficou em primeiro por **um ponto**. A fumaça continuava lá. Você não precisava abrir esse arquivo: o aviso e os dois varais bastam para uma boa conclusão.

**A conta:**

```python
causas = {
    "2023-06-06": "fumaça do Canadá",
    "2023-06-07": "fumaça do Canadá",
    "2023-06-08": "fumaça do Canadá",
    "2023-06-24": "churrasco de Otis",
    "2023-06-29": "fumaça do Canadá",
    "2023-06-30": "fumaça do Canadá",
    "2023-07-01": "fumaça do Canadá",
    "2023-07-04": "fogos de 4 de julho",
}
fumaca["causa"] = fumaca["secou"].map(causas).fillna("sem causa clara")
conta = fumaca.groupby("causa")["reembolso"].agg(["count", "sum"])
print(conta)
print("Total:", conta["sum"].sum())
```

```text
                     count   sum
causa                           
churrasco de Otis       14   282
fogos de 4 de julho     16   366
fumaça do Canadá       115  2304
sem causa clara         15   243
Total: 3195
```

Otis deve **282 dólares**. Marge cobrava 2.685, mais de nove vezes isso.

Sobram 15 reclamações, espalhadas por 11 dias, uma ou duas por vez. Elas somam 243 dólares. Pode ser um vizinho que fumava, o próprio cliente ou o ar um pouco pior. Não há prova, e **sem prova não se cobra**.

## Missão 8: conte para os dois

![Modelo de painel: título com a resposta, barras do cheiro com a linha do índice por dia, a conta por causa com Otis em destaque, uma frase para Marge, uma para Otis e as fontes](imagens/painel-modelo.png)

O primeiro gráfico mostra que os dias de mais cheiro foram os de pior ar, menos 24 de junho. O segundo dá a cada causa o seu tamanho. As duas frases são o que torna a página justa: ninguém sai com toda a razão.

## Conclusão modelo

> **Quantas reclamações, e quanto custaram:** 160, ou 3.195 dólares.
>
> **O que é normal:** de zero a pouco mais de 3% dos pedidos por dia.
>
> **Os grupos fora do normal:** 6 a 8 de junho, 24 de junho, 29 de junho a 1º de julho, e 4 de julho.
>
> **As causas:** a fumaça do Canadá, duas vezes (MLB, Gizmodo, o aviso do estado e a medição da EPA). O churrasco de Otis (varal norte e caderno). Os fogos (NYU Langone e a medição).
>
> **O que combina com a medição, e o que não combina:** em sete dos oito dias ruins, o ar da cidade também estava ruim. Em 24 de junho, não: a fumaça vinha do terraço ao lado. Em 1º de julho, o ozônio foi o pior poluente, mas ainda havia fumaça.
>
> **Minha resposta a Marge:** ela contou pelo dia da reclamação, que vem até seis dias depois da secagem. A fumaça do Canadá voltou no fim do mês. E o vento não levou a fumaça do carvão até o varal sul.
>
> **Quanto Otis deve:** 282 dólares.
>
> **O que fica sem explicação:** 15 reclamações, 243 dólares.
>
> **O que a medição prova:** que o ar do Queens piorou naqueles dias. **O que ela não prova:** de onde veio a fumaça, nem que ela entrou naqueles lençóis.
>
> **Confiança:** alta para o Canadá e para Otis. Média para alta para os fogos.

## O que é real e o que foi inventado

| Real | Inventado |
|---|---|
| O Queens, a fumaça de junho e os fogos de 2023 | A lavanderia, as pessoas e os pedidos |
| O índice de cada dia, do [arquivo da EPA](https://aqs.epa.gov/aqsweb/airdata/download_files.html) | As reclamações, criadas para acompanhar esse índice |
| O jogo adiado e o estudo da NYU | O churrasco de 24 de junho |

Na vida real, a relação entre o índice e o cheiro nas roupas não seria tão limpa. O índice mede o ar da rua, em alguns pontos, e não o de um terraço.

As fontes foram conferidas em dezembro de 2026. Se algum endereço mudar, pesquise pelo nome da instituição e pela data. A escala do índice está no [AirNow](https://www.airnow.gov/aqi/aqi-basics/).

## Epílogo

Os dois leram a página lado a lado, no balcão, sem se olhar.

Otis falou primeiro. Tirou a carteira e contou 282 dólares, em notas pequenas. "Eu disse que pagava aquele dia."

Marge pegou o dinheiro, separou uma nota de vinte e devolveu. "Isso é pelo bolo. Você me mandou um pedaço naquele dia, e eu joguei fora de raiva."

Em setembro, apareceu um cartaz novo na porta: "Seco ao sol desde 2001. Em dia de ar ruim, seco na máquina." Marge consulta o índice toda manhã. Otis leva a churrasqueira para o outro lado do terraço e avisa um dia antes.

Ele avisa por bilhete, preso com pregador. Mas agora os bilhetes terminam com um convite.

## O que levar deste caso

- **Uma explicação certa pode não explicar tudo.** O Canadá era real, e ainda assim faltavam dois grupos.
- **Escolha a data mais perto da causa.** O dia da reclamação quase custou uma amizade.
- **Traga números, e não só notícias.** A manchete lembra os três dias laranja. A medição lembra todos.
- **Olhe para os dias que não combinam.** Foi um deles que mostrou o churrasco.
- **Pergunte o que o número mede.** O índice diz quanto, e não de onde veio. E só mostra o pior poluente.
- **Compare os lados.** O que é local pega um varal. O que cobre a cidade pega os dois.
- **Deixe um espaço para o que você não sabe.** "Sem causa clara" também é resultado.
