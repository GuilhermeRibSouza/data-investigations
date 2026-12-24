# Gabarito do Caso 07

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os códigos abaixo são um caminho possível. Se o seu chega às mesmas respostas, também está certo. Rode-os na ordem, porque cada missão usa o que veio antes.

## Missão 1: conheça os arquivos

```python
import pandas as pd

contas = pd.read_csv("contas.csv")
mesas = pd.read_csv("mesas.csv")
relatorio = pd.read_csv("relatorio.csv")
depoimentos = pd.read_csv("depoimentos.csv")

print(contas.shape)
print(relatorio)
```

```text
(1172, 10)
   garcom  agosto  setembro
0   Carol    18.3      16.2
1    Dana    19.0      17.3
2   Lívia    19.5       9.5
3  Marcus    17.6      16.9
4    Pete    17.9      17.4
```

São 1.172 contas. Os depoimentos trazem três explicações para testar:

| Quem | Explicação |
|---|---|
| Lívia | Os clientes não gostam mais dela |
| Carol | Os clientes dela passaram a pagar em dinheiro |
| Marcus | O salão dos fundos ficou escuro depois da pintura |

E três fatos que parecem não ter relação: grupos grandes pedem por Lívia (Dana), o sistema do caixa mudou em 1º de setembro (Pete) e a conta de uma festa de família já veio "com tudo incluído" (Joan).

## Missão 2: refaça uma conta

```python
contas["total"] = (contas["consumo"] + contas["imposto"]
                   + contas["servico"] + contas["gorjeta"]).round(2)
contas["porcentagem"] = (100 * contas["gorjeta"] / contas["consumo"]).round(1)

print(contas[["conta", "consumo", "imposto", "servico", "gorjeta", "total", "porcentagem"]].head(4))
```

```text
   conta  consumo  imposto  servico  gorjeta   total  porcentagem
0      1    37.60     2.63      0.0     7.24   47.47         19.3
1      2   165.95    11.62      0.0    32.01  209.58         19.3
2      3    63.75     4.46      0.0     8.70   76.91         13.6
3      4    44.75     3.13      0.0      NaN     NaN          NaN
```

Na primeira conta, 37,60 + 2,63 + 0,00 + 7,24 = 47,47 dólares, e a gorjeta é 19,3% do consumo.

O total da quarta conta está em branco porque a gorjeta também está. O pandas não inventa: sem um dos valores, não há soma.

## Missão 3: reproduza o relatório

```python
cartao = contas[contas["pagamento"] == "cartão"]
setembro = cartao[cartao["data"] >= "2026-09-01"]

resumo = setembro.groupby("garcom")[["consumo", "gorjeta"]].sum()
resumo["porcentagem"] = (100 * resumo["gorjeta"] / resumo["consumo"]).round(1)

print(resumo.sort_values("porcentagem"))
```

```text
        consumo  gorjeta  porcentagem
garcom                               
Lívia   7784.12   736.15          9.5
Carol   4519.19   733.37         16.2
Marcus  5054.02   853.53         16.9
Dana    4628.40   800.11         17.3
Pete    4835.08   839.54         17.4
```

Os números são iguais aos do relatório. **A conta de Walt está certa**, e a queda existe. Resta saber o que ela mede.

**As armadilhas:**

| Erro | Porcentagem de Lívia em setembro |
|---|---|
| Tirar a média da coluna `porcentagem` | 13,8% |
| Usar todas as contas, até as pagas em dinheiro | 7,8% |
| Dividir pelo consumo **com** imposto | 8,8% |
| O cálculo do relatório | **9,5%** |

A diferença entre 13,8% e 9,5% já é uma pista: as gorjetas baixas estão nas contas **maiores**.

## Missão 4: as gorjetas em branco

```python
print(contas["gorjeta"].isna().sum())

em_branco = contas[contas["gorjeta"].isna()]
print(em_branco["pagamento"].value_counts())
```

```text
224
pagamento
dinheiro    224
Name: count, dtype: int64
```

Todas as 224 contas sem gorjeta foram pagas em dinheiro. Se houve gorjeta, ela ficou na mesa e não passou pelo caixa. O vazio quer dizer "não sabemos", e não "zero".

Os clientes de Lívia passaram a pagar mais em dinheiro?

```python
contas["mes"] = contas["data"].str[:7]
contas["em_dinheiro"] = contas["pagamento"] == "dinheiro"

livia = contas[contas["garcom"] == "Lívia"]
print((100 * livia.groupby("mes")[["em_dinheiro"]].mean()).round(1))
```

```text
         em_dinheiro
mes                 
2026-08         15.0
2026-09         17.7
```

Quase nada: de 15,0% para 17,7%. Além disso, o relatório **só usa contas do cartão**, então pagar em dinheiro nem entra na porcentagem. A explicação de Carol não serve.

Compare também com os colegas:

```python
contas["da_livia"] = contas["garcom"] == "Lívia"
print((100 * contas.groupby(["da_livia", "mes"])[["em_dinheiro"]].mean()).round(1))
```

```text
                  em_dinheiro
da_livia mes                 
False    2026-08         16.3
         2026-09         23.2
True     2026-08         15.0
         2026-09         17.7
```

O dinheiro aumentou **mais** com os colegas, de 16,3% para 23,2%, e a porcentagem deles caiu bem menos.

## Missão 5: o que mudou para Lívia?

```python
print(livia.groupby("mes").agg(
    contas=("conta", "count"),
    pessoas=("pessoas", "mean"),
    consumo=("consumo", "mean"),
).round(1))
```

```text
         contas  pessoas  consumo
mes                              
2026-08     120      4.3     75.0
2026-09     124      4.3     75.6
```

Quase nada mudou: 120 contas em agosto e 124 em setembro, com grupos do mesmo tamanho e consumo parecido. **Os clientes não se afastaram.**

## Missão 6: grupos grandes e pequenos

```python
com_servico = contas[contas["servico"] > 0]
print(len(com_servico), com_servico["data"].min(), com_servico["pessoas"].min())
print((com_servico["servico"] / com_servico["consumo"]).round(3).unique())

setembro = contas[contas["mes"] == "2026-09"]
print(setembro.groupby("pessoas").agg(
    contas=("conta", "count"),
    menor_servico=("servico", "min"),
    maior_servico=("servico", "max"),
))
```

```text
50 2026-09-01 6
[0.18]
         contas  menor_servico  maior_servico
pessoas                                      
1            54           0.00           0.00
2           190           0.00           0.00
3           134           0.00           0.00
4           108           0.00           0.00
5            63           0.00           0.00
6            18          15.84          22.34
7             4          20.21          23.46
8            16          20.26          26.93
9             8          27.58          31.81
10            4          29.70          37.35
```

O serviço começa em **1º de setembro**, o dia do sistema novo, e é sempre 18% do consumo. O `unique` mostra os valores diferentes de uma coluna.

A tabela mostra o limite. Até **cinco** pessoas, o maior serviço é zero: ninguém pagou. A partir de **seis**, o menor já é maior que zero: todos pagaram. A regra vale para os 50 grupos com seis pessoas ou mais, sem exceção.

Agora use esse limite para separar os grupos, só nas contas do cartão:

```python
contas["grupo_grande"] = contas["pessoas"] >= 6
cartao = contas[contas["pagamento"] == "cartão"]

def calcular(tabela, colunas):
    resumo = tabela.groupby(colunas)[["consumo", "gorjeta"]].sum()
    resumo["porcentagem"] = (100 * resumo["gorjeta"] / resumo["consumo"]).round(1)
    return resumo

print(calcular(cartao, ["mes", "grupo_grande"]))
```

```text
                       consumo  gorjeta  porcentagem
mes     grupo_grande                                
2026-08 False         23017.22  4246.78         18.5
        True           5662.31  1072.44         18.9
2026-09 False         21132.61  3904.47         18.5
        True           5688.20    58.23          1.0
```

Nos grupos pequenos, nada mudou: 18,5% nos dois meses. Nos grandes, a gorjeta quase desapareceu: de 18,9% para **1,0%**.

Isso explica a conta de Joan: "já veio com tudo incluído". O cliente viu os 18% e não deixou mais uma gorjeta. Ele continuou pagando pelo atendimento, só que **em outra coluna**.

> **Se os seus grupos pequenos deram 15,7% e 14,1%:** você usou todas as contas. Nas pagas em dinheiro, o consumo entra na divisão, mas a gorjeta não aparece.

E por que isso atinge mais Lívia?

```python
print(contas.groupby(["mes", "garcom"])[["grupo_grande"]].sum())
```

```text
                grupo_grande
mes     garcom              
2026-08 Carol              4
        Dana               1
        Lívia             38
        Marcus             2
        Pete               5
2026-09 Carol              5
        Dana               3
        Lívia             38
        Marcus             3
        Pete               1
```

Dana tinha razão: os grupos grandes pedem por Lívia. Em setembro, ela atendeu 38 dos 50, mais que todos os colegas juntos. Em agosto, também foram 38: os grupos continuaram vindo.

> **Serviço não é gorjeta.** Nos Estados Unidos, a gorjeta é escolhida pelo cliente e pertence a quem atende. O serviço obrigatório, comum para grupos grandes, é outra coisa: em geral, o dinheiro é do restaurante, que decide se o repassa. As regras variam conforme o lugar. Por isso a regra da casa, citada por Walt, importa tanto. No Brasil, os 10% também vêm na conta, mas são opcionais para o cliente e, por lei, destinados aos trabalhadores.

## Missão 7: o salão ou o tamanho?

```python
completa = cartao.merge(mesas, on="mesa")
print(len(cartao), len(completa))
print(calcular(completa, ["mes", "salao"]))
```

```text
948 948
                 consumo  gorjeta  porcentagem
mes     salao                                 
2026-08 frente  21738.75  4004.97         18.4
        fundos   6940.78  1314.25         18.9
2026-09 frente  20063.83  3144.73         15.7
        fundos   6756.98   817.97         12.1
```

Marcus parece ter razão: nos fundos, a gorjeta cai de 18,9% para 12,1%. Mas o salão da frente também caiu, e ninguém o pintou. Separe pelo tamanho do grupo:

```python
print(calcular(completa, ["mes", "salao", "grupo_grande"]))
```

```text
                              consumo  gorjeta  porcentagem
mes     salao  grupo_grande                                
2026-08 frente False         18438.60  3379.62         18.3
               True           3300.15   625.35         18.9
        fundos False          4578.62   867.16         18.9
               True           2362.16   447.09         18.9
2026-09 frente False         16971.87  3109.46         18.3
               True           3091.96    35.27          1.1
        fundos False          4160.74   795.01         19.1
               True           2596.24    22.96          0.9
```

Em setembro, os **grupos pequenos dos fundos** deram 19,1%, um pouco mais que os da frente. E os **grupos grandes da frente** também quase não deixaram gorjeta. **O que muda tudo é o tamanho do grupo, e não o salão.** Os fundos só pareciam piores porque têm mais grupos grandes.

A prova mais direta está nas contas de Lívia:

```python
print(calcular(completa[completa["garcom"] == "Lívia"], ["salao", "mes"]))
```

```text
                consumo  gorjeta  porcentagem
salao  mes                                   
frente 2026-08  3821.28   751.77         19.7
       2026-09  3080.14   275.61          8.9
fundos 2026-08  3985.69   770.18         19.3
       2026-09  4703.98   460.54          9.8
```

Na frente, onde ninguém pintou nada, a gorjeta dela caiu até um pouco mais do que nos fundos.

## Missão 8: refaça as contas de setembro

```python
def calcular_tudo(tabela, colunas):
    resumo = tabela.groupby(colunas)[["consumo", "gorjeta", "servico"]].sum()
    resumo["so_gorjeta"] = (100 * resumo["gorjeta"] / resumo["consumo"]).round(1)
    resumo["com_servico"] = (100 * (resumo["gorjeta"] + resumo["servico"]) / resumo["consumo"]).round(1)
    return resumo

print(calcular_tudo(cartao, ["garcom", "mes"])[["so_gorjeta", "com_servico"]])
```

```text
                so_gorjeta  com_servico
garcom mes                             
Carol  2026-08        18.3         18.3
       2026-09        16.2         18.7
Dana   2026-08        19.0         19.0
       2026-09        17.3         18.4
Lívia  2026-08        19.5         19.5
       2026-09         9.5         19.3
Marcus 2026-08        17.6         17.6
       2026-09        16.9         18.3
Pete   2026-08        17.9         17.9
       2026-09        17.4         17.8
```

Com o serviço, Lívia passa de 19,5% em agosto para **19,3%** em setembro. É a maior porcentagem da equipe nos dois meses.

Quanto ficou de fora, em dólares? Aqui entram **todas** as contas, porque quem pagou em dinheiro também pagou o serviço:

```python
falta = contas.groupby("garcom")[["servico"]].sum().round(2)
print(falta.sort_values("servico", ascending=False))
print(contas["servico"].sum().round(2))
print(cartao.groupby("garcom")[["servico"]].sum().round(2))
```

```text
        servico
garcom         
Lívia    906.24
Carol    130.11
Dana      73.48
Marcus    72.68
Pete      22.34
1204.85
        servico
garcom         
Carol    109.64
Dana      51.76
Lívia    767.48
Marcus    72.68
Pete      22.34
```

**As armadilhas:**

- **Usar só o cartão.** É a segunda tabela: Lívia ficaria com 767,48 dólares, 138,76 a menos.
- **Somar `gorjeta + servico` linha a linha.** Nas oito contas em dinheiro com serviço, a gorjeta está em branco, e a soma também fica. Isso esconderia 180,95 dólares. Some cada coluna primeiro.

## Conclusão modelo

> **O que mudou:** em 1º de setembro, o sistema novo passou a cobrar 18% de serviço dos grupos com seis pessoas ou mais. O valor vai para a coluna `servico`, e o relatório só soma `gorjeta`.
>
> **Evidências:** o serviço aparece em todos os 50 grupos grandes de setembro, e só neles. Nenhum dos 63 grupos de cinco pessoas pagou. Nos grandes, a gorjeta caiu de 18,9% para 1,0%; nos pequenos, não mudou. A conta de Joan confirma, por outro caminho.
>
> **Por que Lívia:** os grupos grandes pedem por ela. Em setembro, ela atendeu 38 dos 50.
>
> **Explicações descartadas:** os clientes não se afastaram, porque o movimento é o mesmo. O dinheiro não explica, porque o relatório só usa cartão. A pintura não explica, porque os grupos pequenos dos fundos deram gorjeta normal.
>
> **O que fazer agora:** repassar à equipe 1.204,85 dólares: 906,24 para Lívia, 130,11 para Carol, 73,48 para Dana, 72,68 para Marcus e 22,34 para Pete. As tabelas mostram quanto foi cobrado. Que esse dinheiro é da equipe vem da regra da casa, contada por Walt. Depois, somar gorjeta e serviço no relatório e avisar a equipe quando o sistema mudar uma regra.
>
> **O que os dados não mostram:** as gorjetas deixadas em dinheiro, o que cada cliente achou do atendimento e quem configurou o sistema. Que o serviço não foi repassado, sabemos por Walt, e não pelas tabelas.
>
> **Confiança:** alta na causa da queda, porque o valor que sumiu de uma coluna aparece na outra. Alta também no valor a pagar, desde que a informação de Walt esteja certa.
>
> **O que eu diria a Lívia:** seus clientes continuam gostando de você. Foi a planilha que olhou para o lugar errado.

## Epílogo

Na terça-feira, Walt reuniu a equipe antes de abrir as portas. Explicou o erro, pediu desculpas por não ter conferido o sistema novo e entregou um envelope a cada garçom. O de Lívia era o mais grosso.

Ela conferiu a tabela linha por linha, como tinha prometido. Só então sorriu e perguntou se a mesa 13 estava reservada para sábado. Estava: um aniversário de dez pessoas, com um pedido no campo de observações: "com a Lívia, por favor".

O avental voltou para o gancho. Na sexta, o pão de queijo acabou antes das sete.

## O que levar deste caso

- **Um número certo pode responder à pergunta errada.** O relatório somava bem, mas só uma parte do que o cliente pagava.
- **Quando algo cai de repente, pergunte o que mudou no registro.** Nem toda queda aconteceu no mundo.
- **Vazio não é zero.** Descubra por que falta antes de preencher.
- **Compare coisas do mesmo tipo.** O salão parecia culpado até os grupos serem separados por tamanho.
- **A média das porcentagens não é a porcentagem do total.** Quando as duas são muito diferentes, há algo nas contas maiores.
- **Por trás de um indicador há uma pessoa.** Confira antes de concluir, principalmente quando a conclusão pesa sobre alguém.
