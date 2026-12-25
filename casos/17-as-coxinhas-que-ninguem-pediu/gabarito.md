# Gabarito do Caso 17

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os códigos seguem a ordem das missões e cada um usa o que veio antes.

**Resumo:** Nina não largou o celular. Em 4 de outubro de 2021, o **WhatsApp saiu do ar no mundo inteiro**. Quem mediu a falha dá 12h39 ou 12h40, na hora de Brasília, um ou dois minutos depois do último pedido.

## Missão 1: o tamanho do estrago

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

banco = sqlite3.connect("caso17.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

print(pd.read_sql("SELECT * FROM producao WHERE strftime('%w', dia) = '1'", banco))
```

```text
          dia  feitas  vendidas  sobraram
0  2021-09-13     646       637         9
1  2021-09-20     674       662        12
2  2021-09-27     643       632        11
3  2021-10-04     647       487       160
```

A loja fez a quantidade de sempre: 647 coxinhas. O que mudou foi a **venda**: 487, contra 632 a 662 nas outras segundas.

## Missão 2: qual canal parou?

```python
segundas = pd.read_sql("SELECT * FROM pedidos WHERE strftime('%w', dia) = '1'", banco)

print(segundas.pivot_table(index="dia", columns="canal", values="pedido", aggfunc="count"))
print(segundas.pivot_table(index="dia", columns="canal", values="coxinhas", aggfunc="sum"))
```

```text
canal       balcão  mensagem  telefone
dia                                   
2021-09-13      70       120        12
2021-09-20      68       120        12
2021-09-27      69       118        12
2021-10-04      72        34        53
canal       balcão  mensagem  telefone
dia                                   
2021-09-13     120       466        51
2021-09-20     111       494        57
2021-09-27     121       454        57
2021-10-04     138       134       215
```

Só as mensagens caíram: de uns 120 pedidos para 34. O balcão ficou praticamente igual, e o telefone **saltou de 12 para 53**. Não faltou cliente. Os clientes procuraram a loja por outro caminho.

## Missão 3: a que horas parou, e a que horas voltou?

```python
mensagens = segundas[segundas["canal"] == "mensagem"].copy()
mensagens["horario"] = pd.to_datetime(mensagens["dia"] + " " + mensagens["hora"])
mensagens = mensagens.sort_values("horario")
mensagens["faixa"] = mensagens["horario"].dt.floor("20min").dt.strftime("%H:%M")

mensagens.pivot_table(index="faixa", columns="dia", values="pedido", aggfunc="count", fill_value=0).plot()
plt.title("Pedidos por mensagem, a cada 20 minutos")
plt.xlabel("Hora")
plt.ylabel("Pedidos")
plt.show()

mensagens["espera"] = mensagens.groupby("dia")["horario"].diff()
print(mensagens.groupby("dia")["espera"].max())

dia_4 = mensagens[mensagens["dia"] == "2021-10-04"]
print(dia_4.loc[dia_4["hora"].between("12:20", "19:59"), ["hora", "coxinhas", "espera"]])
```

```text
dia
2021-09-13   0 days 00:29:00
2021-09-20   0 days 00:33:00
2021-09-27   0 days 00:30:00
2021-10-04   0 days 06:26:00
Name: espera, dtype: timedelta64[us]
      hora  coxinhas          espera
646  12:21         2 0 days 00:02:00
648  12:23         5 0 days 00:02:00
649  12:26         5 0 days 00:03:00
651  12:31         4 0 days 00:05:00
652  12:31         4 0 days 00:00:00
654  12:35         6 0 days 00:04:00
655  12:36         5 0 days 00:01:00
657  12:38         2 0 days 00:02:00
658  12:38         5 0 days 00:00:00
749  19:04         4 0 days 06:26:00
758  19:54         4 0 days 00:50:00
```

![Pedidos por mensagem nas quatro segundas: em 4 de outubro, a linha acompanha as outras até o meio-dia e meia e cai a zero até as 19h](imagens/mensagens.png)

O último pedido foi confirmado às **12h38**, e o seguinte, às **19h04**. São quase seis horas e meia, em um canal cujo maior silêncio, nas outras segundas, foi de no máximo 33 minutos.

## Missão 4: os suspeitos da casa

```python
print(pd.read_sql("SELECT hora, origem, registro FROM registros WHERE dia = '2021-10-04' ORDER BY hora", banco))
print(pd.read_sql("""
    SELECT atendente, COUNT(*) AS pedidos, MIN(hora) AS primeiro, MAX(hora) AS ultimo
    FROM pedidos
    WHERE dia = '2021-10-04' AND canal = 'telefone' AND hora BETWEEN '12:39' AND '19:03'
    GROUP BY atendente
""", banco))
```

```text
    hora                 origem                                            registro
0  09:40        celular da loja                     ligado na tomada, como todo dia
1  13:30   maquininha de cartão              conferência do meio do dia: tudo certo
2  14:10                 agenda  Nina saiu para o dentista; Rui ficou no lugar dela
3  15:00  salgaderia da esquina                  começou a promoção leve 3, pague 2
4  15:05                 agenda                                         Nina voltou
  atendente  pedidos primeiro ultimo
0      Nina       42    12:59  18:53
1       Rui        5    14:18  14:56
```

| Suspeito | Hora | Pode ser a causa? |
|---|---|---|
| Nina no dentista | 14h10 às 15h05 | Não. As mensagens já tinham parado havia uma hora e meia, e não voltaram com ela |
| Promoção do concorrente | 15h | Não. Começou depois. E o balcão e o telefone não perderam clientes |
| Celular descarregado | - | Pouco provável. Ele estava na tomada, como todo dia |

Nina atendeu 42 dos 47 pedidos por telefone naquele período. Rui cuidou dos outros cinco, enquanto ela estava no dentista. Isso mostra que ela **estava trabalhando**. Ainda não mostra por que o celular se calou.

## Missão 5: o que os dados não contam

> **Os dados mostram que** as mensagens pararam às 12h38 e voltaram às 19h04, enquanto os outros canais funcionavam.
>
> **Os dados não explicam por que** o celular da loja ficou mudo.

Quem pesquisa `4 de outubro de 2021` com `mensagens` ou `celular` encontra o apagão de **WhatsApp, Instagram e Facebook**, que durou horas e atingiu o mundo todo. Algumas fontes:

| Fonte | Começo | Fim |
|---|---|---|
| [CNN Brasil](https://www.cnnbrasil.com.br/tecnologia/whatsapp-volta-a-funcionar-apos-7-horas-fora-do-ar/) | "Por volta de 12h30" | Fala em 7 horas fora do ar |
| [Tecnoblog](https://tecnoblog.net/especiais/o-dia-em-que-o-facebook-caiu-e-todo-o-mundo-foi-afetado/) | "Por volta das 12h50" | - |
| [Diário do Nordeste](https://diariodonordeste.verdesmares.com.br/ultima-hora/tecnologia/confira-o-que-se-sabe-sobre-a-queda-do-whatsapp-e-outros-aplicativos-nesta-segunda-4-1.3143951) | "Por volta das 12h50" | - |
| [Itatiaia](https://www.itatiaia.com.br/ciencia-e-tecnologia/whtaapp-fora-do-ar-relembre-queda-das-redes-sociais-que-assustou-o-mundo-ha-dois-anos/) | - | Mais de 8 horas, com os primeiros acessos "por volta das 19h" |

Nenhuma está mentindo. Elas arredondam, e não falam todas da mesma coisa: uma conta até os primeiros acessos, outra, talvez, até tudo voltar ao normal.

## Missão 6: a resposta de Dona Cotinha

O argumento dela é bom: se a queda foi às 12h50, os pedidos pararam doze minutos **antes**. Ele tem dois pontos fracos.

**1. "Por volta das 12h50" não é uma medida.** Outra reportagem, tão séria quanto, diz 12h30. Com ela, os pedidos teriam parado oito minutos **depois**. Uma hora arredondada não serve para discutir doze minutos.

**2. Há quem tenha medido.** Duas empresas que acompanham o tráfego da internet publicaram o que os aparelhos delas registraram:

| Fonte | O que mediu | UTC | Brasília |
|---|---|---|---|
| [Cloudflare](https://blog.cloudflare.com/october-2021-facebook-outage/) | O pico de mudanças nas rotas do Facebook, "por volta das 15:40" | 15:40 | 12h40 |
| [Kentik](https://www.kentik.com/blog/facebooks-historic-outage-explained/) | A queda no volume de tráfego e as mudanças nas rotas | 15:39 | 12h39 |

```python
for hora in ["15:39", "15:40"]:
    print(pd.Timestamp("2021-10-04 " + hora, tz="UTC").tz_convert("America/Sao_Paulo"))
```

```text
2021-10-04 12:39:00-03:00
2021-10-04 12:40:00-03:00
```

O último pedido entrou às 12h38. A queda começou às 12h39 ou 12h40. **Os pedidos não pararam antes. Pararam junto.**

E o minuto ou os dois que sobram? É a espera normal entre um pedido e outro. No almoço das outras segundas, mais da metade das esperas foi de dois minutos ou mais:

```python
almoco = mensagens[(mensagens["dia"] != "2021-10-04") & mensagens["hora"].between("12:00", "13:59")]
print(round((almoco["espera"] >= pd.Timedelta(minutes=2)).mean() * 100), "% das esperas")
```

```text
59 % das esperas
```

> **Cuidado com o outro número da Cloudflare.** A mesma página cita 15:50 UTC, que vira 12h50 e parece dar razão a Dona Cotinha. Mas ele marca outra coisa: quando o **endereço** do Facebook parou de responder nos servidores da Cloudflare. As rotas já tinham caído dez minutos antes. O primeiro horário é o começo do problema. O segundo é uma consequência.

> A Cloudflare também arredonda. Mas ela mostra o gráfico de onde tirou o número, e a Kentik chega quase ao mesmo minuto por conta própria. É isso que dá confiança, e não o tamanho da empresa.

E por que 12h50? O jornal não explica. Uma hipótese é que esse seja o momento em que as reclamações dispararam: primeiro o serviço cai, depois as pessoas percebem, e só então alguém escreve. É uma **interpretação**, mas combina com o que você aprendeu na Etapa 6.

A volta também combina: a Itatiaia fala em primeiros acessos por volta das 19h, e a loja recebeu o primeiro pedido às 19h04.

## Missão 7: quanto custou?

```python
tabela = segundas.pivot_table(index="dia", columns="canal", values="coxinhas", aggfunc="sum")
comuns = tabela.drop("2021-10-04")
print((tabela.loc["2021-10-04"] - comuns.mean()).round())

total = tabela.sum(axis=1)
perdas = total.drop("2021-10-04") - total["2021-10-04"]
print("Provável:", round(perdas.mean()), "| Menor:", perdas.min(), "| Maior:", perdas.max())
```

```text
canal
balcão       21.0
mensagem   -337.0
telefone    160.0
dtype: float64
Provável: 157 | Menor: 145 | Maior: 175
```

Olhando só para as mensagens, o prejuízo parece ser de **337** coxinhas. Mas o telefone vendeu 160 a mais, e o balcão, 21 a mais. No total, a conta dá umas **157** coxinhas, entre 145 e 175.

Só que 175 é **impossível**: sobraram 160, e ninguém vende uma coxinha que não foi feita. Então, a resposta é: umas **157**, entre **145 e 160**. A 5 reais cada uma, são cerca de 785 reais.

(A soma dos três canais dá 156, e não 157, por causa dos arredondamentos.)

Para a meta, faltaram 100. Mesmo no **menor** valor, 145, a loja teria passado. Então, é muito provável que ela tivesse batido a meta sem a queda. Não é certeza: ninguém sabe como o resto do mês teria sido.

Repare em quem atendeu aqueles telefonemas. Sem o trabalho de Nina, o prejuízo teria sido bem maior.

## Missão 8: conte para Dona Cotinha

![Modelo de painel: título com a resposta, a linha das mensagens com a queda marcada às 12h40, as barras por canal, uma frase sobre Nina e a fonte do horário](imagens/painel-modelo.png)

O primeiro gráfico marca a hora **medida** da queda, com a fonte. É isso que responde ao "doze minutos antes". O segundo mostra que os clientes foram para o telefone, onde Nina estava.

## Conclusão modelo

> **O que os dados mostram:** em 4 de outubro, os pedidos por mensagem pararam às 12h38 e voltaram às 19h04. O balcão ficou igual, e o telefone recebeu mais de quatro vezes o número normal de pedidos.
>
> **O que eles não explicam:** por que o celular se calou.
>
> **O que aconteceu:** o WhatsApp, o Instagram e o Facebook saíram do ar no mundo inteiro.
>
> **As fontes e os horários:** CNN Brasil, por volta de 12h30. Tecnoblog e Diário do Nordeste, por volta das 12h50. Cloudflare, 12h40. Kentik, 12h39.
>
> **Em quais confiei:** na Cloudflare e na Kentik, porque mediram o tráfego e mostram os gráficos. As duas concordam, com um minuto de diferença.
>
> **Minha resposta a Dona Cotinha:** 12h50 é uma hora arredondada. Pela hora medida, os pedidos pararam junto com a queda, e não doze minutos antes.
>
> **O que descartei:** o dentista e a promoção, porque começaram depois. E a falta de clientes, porque eles telefonaram.
>
> **Quantas coxinhas se perderam:** umas 157, entre 145 e 160.
>
> **Nina merece o bônus?** Sim. O silêncio não foi culpa dela, e a loja muito provavelmente teria batido a meta.
>
> **Confiança:** alta para a queda e para a hora. Média para alta quanto à meta, porque é uma estimativa.

## O que é real e o que foi inventado

| Real | Inventado |
|---|---|
| Belo Horizonte | A salgaderia, as pessoas e os pedidos |
| A queda de 4 de outubro de 2021 e os horários de cada fonte | As 12h38 e as 19h04, escolhidas para combinar com esses horários |
| A causa: um comando errado durante uma [manutenção de rotina](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/) desligou a rede da empresa | A mensagem de Dona Cotinha |
| Pequenos negócios que [perderam vendas](https://istoedinheiro.com.br/sem-aplicativo-de-mensagens-negocios-tem-dia-perdido) naquele dia | O tamanho do prejuízo desta loja |

As fontes foram conferidas em dezembro de 2026. Se algum endereço mudar, pesquise pelo nome da instituição e pela data.

## Epílogo

Dona Cotinha leu a página duas vezes. Depois, pediu para ver de novo a linha das 12h40.

"Um minuto", disse ela. "Eu ia tirar o bônus da menina por causa de um minuto."

Nina recebeu o bônus, com um pedido de desculpas e uma caixa de coxinhas. Contou, então, o que ninguém tinha perguntado: naquela tarde, com o telefone tocando sem parar, tinha anotado os pedidos no verso de um calendário. Ele ainda estava na gaveta, com 42 rabiscos.

A loja imprimiu o número do telefone fixo na embalagem, para o caso de acontecer de novo. E as 160 coxinhas? Rui confessou que levou uma bandeja para o time de futsal do bairro. Eles jogaram muito mal naquela noite.

## O que levar deste caso

- **Achar o acontecimento é metade do trabalho.** A outra metade é mostrar que ele encaixa.
- **"Por volta de" é um aviso.** Não discuta minutos com uma hora arredondada.
- **Prefira quem mediu.** E veja se outra pessoa, medindo por conta própria, chegou perto.
- **Converta o fuso antes de comparar.** E leia o que cada horário marca.
- **Pergunte se o número é possível.** A média não sabe quantas coxinhas havia na estufa.
- **Um bom argumento merece uma boa resposta.** Dona Cotinha estava errada, mas fez você provar.
- **Veja para onde os clientes foram.** O canal que caiu exagera o prejuízo.
