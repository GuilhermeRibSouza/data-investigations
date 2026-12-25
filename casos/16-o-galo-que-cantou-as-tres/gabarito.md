# Gabarito do Caso 16

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os códigos seguem a ordem das missões e cada um usa o que veio antes.

**Resumo:** ninguém cobriu o sensor. Naquela tarde, um **eclipse total do Sol** passou por Bloomington. A porta fechou porque, para ela, anoiteceu.

## Missão 1: a ordem dos fatos

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

banco = sqlite3.connect("caso16.db")

eventos = pd.read_sql("SELECT hora, aparelho, evento FROM eventos WHERE dia = '2024-04-08' ORDER BY hora", banco)
print(eventos)
```

```text
    hora    aparelho       evento
0  07:19       porta        abriu
1  07:20   microfone  galo cantou
2  15:06  aplicativo       alerta
3  15:06       porta       fechou
4  15:11       porta        abriu
5  15:14   microfone  galo cantou
6  20:20       porta       fechou
```

A porta fechou às **15h06** e abriu às **15h11**. Ficou cinco minutos fechada. O alerta saiu no mesmo minuto em que ela fechou, e o galo cantou às 15h14.

Nos outros dias, ela abre perto das 7h20 e fecha perto das 20h20. A única outra exceção é o dia 6, às 10h11. O galo canta **uma vez por dia**, de manhã. No dia 8, cantou duas.

## Missão 2: onde estava Wes?

```python
print(pd.read_sql("SELECT dia, COUNT(*) AS vendas FROM vendas GROUP BY dia", banco))
print(pd.read_sql("""
    SELECT hora, produto FROM vendas
    WHERE dia = '2024-04-08' AND hora BETWEEN '14:45' AND '15:30'
""", banco))
```

```text
          dia  vendas
0  2024-04-05       7
1  2024-04-06      19
2  2024-04-07      16
3  2024-04-08      74
    hora       produto
0  14:53      limonada
1  14:55      limonada
2  14:57      limonada
3  15:19  ovos (dúzia)
4  15:21      limonada
5  15:25      limonada
6  15:27      limonada
```

A última venda antes de a porta fechar foi às 14h57, e a seguinte, às 15h19. São **22 minutos sem registro**, bem na hora que importa. As vendas não provam que ele ficou no portão. Também não provam que ele saiu.

E cuidado para não dar peso demais a esse buraco: no mesmo dia, há outro **maior**, de 33 minutos, das 16h13 às 16h46, e nada de estranho aconteceu nele. Pausas assim são normais na barraca.

Mas há algo curioso: foi o dia mais movimentado, com 74 vendas, contra 19 no sábado. Por que uma segunda-feira teria tanta gente? Guarde essa pergunta.

## Missão 3: um sensor ou todos?

```python
minuto = pd.read_sql("""
    SELECT luz.dia, sensores.lugar, luz.lux
    FROM luz
    JOIN sensores ON sensores.sensor = luz.sensor
    WHERE luz.hora = '15:06'
""", banco)
print(minuto.pivot_table(index="lugar", columns="dia", values="lux"))
```

```text
dia         2024-04-05  2024-04-06  2024-04-07  2024-04-08
lugar                                                     
estufa         12097.0     49496.0     26051.0         6.0
galinheiro      6834.0     27928.0     15946.0         3.0
portão         17600.0     70956.0     39097.0         9.0
varanda         3922.0     16556.0      8696.0         2.0
```

Às 15h06 do dia 8, **os quatro** sensores estavam quase no escuro, com menos de 10 lux. Eles ficam em lugares diferentes. Para enganar todos, alguém precisaria cobrir o galinheiro, o portão, a estufa e a varanda no mesmo minuto.

O aplicativo só olha para o sensor do galinheiro. Por isso, não percebeu.

## Missão 4: de repente ou aos poucos?

```python
galinheiro = pd.read_sql("SELECT dia, hora, lux FROM luz WHERE sensor = 'S1'", banco)
dias = galinheiro.pivot_table(index="hora", columns="dia", values="lux")
tarde = dias.loc["13:00":"17:00", ["2024-04-06", "2024-04-08"]]

tarde.plot()
plt.title("Luz no galinheiro: 6 e 8 de abril")
plt.xlabel("Hora")
plt.ylabel("Luz (lux)")
plt.show()

print(tarde.loc[["13:45", "14:00", "14:30", "15:00", "15:06", "15:30", "16:00", "16:25"]])
```

```text
dia    2024-04-06  2024-04-08
hora                         
13:45     29520.0     30243.0
14:00     30975.0     28763.0
14:30     29318.0     16691.0
15:00     28464.0      1952.0
15:06     27928.0         3.0
15:30     27982.0      9849.0
16:00     25077.0     20043.0
16:25     22705.0     23854.0
```

![Luz no galinheiro em 6 e 8 de abril: no dia 8, a linha desce aos poucos, chega a zero perto das 15h06 e volta a subir](imagens/tarde.png)

A luz começa a cair **pouco antes das 14h**, chega a quase zero perto das 15h05 e só volta ao normal **depois das 16h20**. A porta percebeu cinco minutos. O fenômeno durou duas horas e meia. Como a linha treme, qualquer começo entre 13h50 e 14h05 é uma boa resposta.

> **Por que a luz não volta aos 30 mil lux?** Porque a tarde avançou, e o sol já estava mais baixo. O jeito de saber se ela voltou ao normal é comparar com o dia 6: a partir das 16h20, as duas linhas andam juntas.

## Missão 5: como é um sensor coberto?

**Parte A, o pano.** A limpeza foi registrada às 10h09 do dia 6. O código abaixo desenha os dois momentos. A última linha já responde à Parte B.

```python
def lugares(dia, comeco, fim):
    tabela = pd.read_sql("""
        SELECT luz.hora, sensores.lugar, luz.lux
        FROM luz
        JOIN sensores ON sensores.sensor = luz.sensor
        WHERE luz.dia = ? AND luz.hora BETWEEN ? AND ?
    """, banco, params=(dia, comeco, fim))
    tabela = tabela.pivot_table(index="hora", columns="lugar", values="lux")
    return tabela / tabela.max() * 100

lugares("2024-04-06", "09:55", "10:30").plot()
plt.title("6 de abril: Ellen cobre o sensor do galinheiro")
plt.xlabel("Hora")
plt.ylabel("Luz (% do maior valor)")
plt.show()

lugares("2024-04-08", "13:00", "17:00").plot()
plt.title("8 de abril: os quatro sensores")
plt.xlabel("Hora")
plt.ylabel("Luz (% do maior valor)")
plt.show()

print(dias.loc["10:00":"17:00", ["2024-04-05", "2024-04-07"]].min())
```

```text
dia
2024-04-05     4982.0
2024-04-07    11155.0
dtype: float64
```

![Limpeza do dia 6: só a linha do galinheiro despenca, de uma vez, por cinco minutos](imagens/limpeza.png)

![Tarde do dia 8: as quatro linhas descem juntas, aos poucos, até zero, e sobem juntas](imagens/quatro-sensores.png)

| | Sensor coberto (dia 6) | Tarde do dia 8 |
|---|---|---|
| Quantos sensores | Só o do galinheiro | Os quatro |
| Como a luz caiu | De um minuto para o outro | Aos poucos, por mais de uma hora |
| Quanto durou | 5 minutos | Cerca de 2 horas e meia |

São coisas diferentes. O galo também percebeu: no dia 6, a porta reabriu às 10h16 e ele ficou quieto. No dia 8, cantou de novo. O pano escureceu só o **sensor**. No dia 8, escureceu o **galinheiro**.

**Parte B, a nuvem.** Também não serve: nos dias nublados, o galinheiro nunca teve menos de 4.982 lux entre 10h e 17h. No dia 8, teve 3. Além disso, a linha do dia 8 é lisa como a do dia 6, de céu limpo.

Ou seja: com o céu limpo, a luz da granja inteira se apagou e acendeu, bem devagar. Os dados vão até aqui.

## Missão 6: o que os dados não contam

> **Os dados mostram que** a luz de toda a granja caiu aos poucos, com o céu limpo, entre 13h50 e 16h20.
>
> **Os dados não explicam por que** o Sol "se apagou".

Quem pesquisa `Bloomington Indiana April 8 2024` encontra logo na primeira página: naquele dia, um **eclipse total do Sol** cruzou a América do Norte, e Bloomington ficou quase no centro do caminho. No Brasil, [ele não foi visível](https://www.itatiaia.com.br/brasil/eclipse-solar-de-8-de-abril-sera-visivel-no-brasil-entenda-motivo/). Visto de Curitiba, foi uma segunda-feira comum.

Duas fontes oficiais, com os horários de Bloomington:

| | [Observatório Naval dos EUA](https://aa.usno.navy.mil/data/SolarEclipses) | [Serviço de Meteorologia dos EUA](https://www.weather.gov/ind/2024INeclipsetimingtables) |
|---|---|---|
| O eclipse começa | 13:49:07 | 1:49 da tarde |
| O Sol some por completo | 15:04:46 | 3:04 |
| O Sol reaparece | 15:08:51 | 3:08 |
| O eclipse termina | 16:22:24 | 4:22 |

> **Atenção à hora.** O Observatório Naval costuma responder em hora universal (UT), que estava quatro horas à frente de Bloomington: 19:04 UT são 15h04 lá. Os horários da tabela já estão convertidos.

As duas concordam. Um jornal da cidade também serve como segunda fonte, porque conta o que as pessoas viram. Muitas outras páginas dão um ou dois minutos de diferença, porque a hora exata muda de um bairro para outro.

## Missão 7: volte e teste

Se foi o eclipse, a luz deve começar a cair às 13h49, sumir das 15h04 às 15h08 e voltar ao normal às 16h22.

```python
tarde_8 = dias.loc["13:00":"17:00", "2024-04-08"]

tarde_8.plot(label="luz no galinheiro")
for hora in ["13:49", "15:05", "15:09", "16:22"]:
    plt.axvline(tarde_8.index.get_loc(hora), color="orange", linestyle="--")
plt.title("A luz e os horários oficiais do eclipse")
plt.xlabel("Hora")
plt.ylabel("Luz (lux)")
plt.show()

print(tarde_8.loc["15:02":"15:12"])
```

```text
hora
15:02    1022.0
15:03     557.0
15:04     185.0
15:05       3.0
15:06       3.0
15:07       4.0
15:08       3.0
15:09      19.0
15:10     329.0
15:11     764.0
15:12    1219.0
Name: 2024-04-08, dtype: float64
```

![A curva da luz com quatro linhas em pé: ela começa a cair na primeira, fica em zero entre as duas do meio e se recupera na última](imagens/teste.png)

A previsão se confirma nos quatro pontos. No primeiro, a queda só fica visível **uns sete minutos depois** das 13h49. É o esperado: no começo, a Lua cobre um pedacinho do Sol, e a diferença some na oscilação normal do sensor.

O Sol sumiu às 15:04:46. As leituras das 15h05 e das 15h06 foram as duas primeiras abaixo de 50 lux, e a porta fechou na segunda, exatamente como manda a regra dela. O Sol reapareceu às 15:08:51, e às 15h11 ela já tinha duas leituras claras e abriu.

O eclipse também explica o que tinha ficado solto:

- **O movimento da segunda-feira:** muita gente viaja para ver um eclipse total.
- **Os 22 minutos sem vendas:** talvez todos estivessem olhando para o céu. É a mais fraca das três, porque houve uma pausa maior mais tarde.
- **O galo:** ele canta quando o dia clareia, e não quando a porta abre. Naquele dia, clareou duas vezes.

Essas três são **interpretações**. Combinam com o eclipse, mas não foram testadas como a luz. Diga isso quando contar a história.

## Missão 8: conte para Ellen

![Modelo de painel: título com a resposta, o gráfico dos quatro sensores, uma frase sobre Wes e a fonte](imagens/painel-modelo.png)

O título dá a resposta. O gráfico mostra os quatro sensores juntos, o que elimina a ideia do pano. A frase sobre Wes é curta e direta. E a fonte está ali, para Ellen conferir.

## Conclusão modelo

> **O que os dados mostram:** em 8 de abril, a luz dos quatro sensores caiu aos poucos desde pouco antes das 14h, ficou perto de zero das 15h05 às 15h09 e voltou ao normal perto das 16h20. A porta fechou às 15h06 e abriu às 15h11.
>
> **O que eles não explicam:** por que a luz do Sol sumiu com o céu limpo.
>
> **O que pesquisei:** o lugar, o dia e a hora, em inglês.
>
> **O que aconteceu em Bloomington:** um eclipse total do Sol. Fontes: Observatório Naval e Serviço de Meteorologia dos Estados Unidos.
>
> **Como testei:** marquei os quatro horários oficiais na curva da luz. O escuro combina minuto a minuto. O começo e o fim combinam com poucos minutos de diferença, porque a Lua ainda cobre muito pouco do Sol.
>
> **O que descartei:** um pano, porque atingiria um sensor só e de repente. E uma nuvem, porque nunca escureceu tanto e deixaria a linha tremida.
>
> **O que eu diria a Ellen sobre Wes:** nada indica que ele mexeu no sensor, e o eclipse explica tudo sozinho. A porta funcionou como foi programada.
>
> **O que a empresa deveria mudar:** o alerta não pode acusar uma pessoa com base em um sensor só. Se os outros também escureceram, o problema não é um pano.
>
> **Confiança:** alta para o eclipse. Alta também para Wes, mesmo sem saber onde ele estava em cada minuto: a explicação não precisa dele.

## O que é real e o que foi inventado

| Real | Inventado |
|---|---|
| Bloomington, em Indiana | A granja, as pessoas e a Porta do Poleiro |
| O eclipse de 8 de abril de 2024 e os seus horários | As leituras dos sensores, calculadas a partir desses horários |
| O tempo de cada dia, de modo aproximado: [nublado no dia 5 e na tarde do dia 7, limpo no dia 6 e na tarde do dia 8](https://mesonet.agron.iastate.edu/request/download.phtml?network=IN_ASOS) | As vendas, os depoimentos e as nove galinhas |
| Pássaros que [cantaram depois do eclipse](https://www.ctvnews.ca/climate-and-environment/article/why-birds-sang-after-a-total-solar-eclipse-according-to-new-research/), como se fosse um novo dia | O galo desta granja |

As fontes foram conferidas em dezembro de 2026. Se algum endereço mudar, pesquise pelo nome da instituição e pela data.

## Epílogo

Você ligou para Bloomington na quarta-feira. Quem atendeu foi Wes.

"Era o eclipse, né?", disse ele. "Achei que vocês soubessem. A cidade inteira estava na rua."

Você explicou que, em Curitiba, tinha sido uma segunda-feira como outra qualquer. Do outro lado, um silêncio, e depois uma risada.

Ellen pegou o telefone. Tinha dormido o voo inteiro e só soube do eclipse no táxi, mas nunca o ligou à porta. Naquela mesma tarde, pediu desculpas a Wes, e os dois viram juntos o vídeo que ele tinha gravado do céu. No canto da tela, sem que ninguém tivesse notado, havia nove galinhas em fila, na frente de uma porta fechada, esperando para dormir às três da tarde.

A Porta do Poleiro mudou o alerta. Agora, ele diz: "Luz baixa durante o dia. Confira os outros sensores e olhe pela janela."

E alguém colou um aviso na parede do suporte, com uma data: agosto de 2045, quando [um eclipse total vai passar pelo Brasil](https://jornaldebrasilia.com.br/noticias/mundo/eclipse-solar-total-como-o-desta-segunda-8-so-sera-visto-no-brasil-em-2045/). Desta vez, ninguém vai culpar o ajudante.

## O que levar deste caso

- **Os dados têm uma borda.** Saber onde eles terminam é parte da investigação.
- **Um sensor estranho pede uma pergunta aos outros.** Se todos viram, não é defeito nem pano.
- **Pesquise com lugar, dia e hora.** E comece sem a sua teoria.
- **O que é óbvio lá pode ser invisível daqui.** Ninguém contou porque todos achavam que você sabia.
- **Achar não é provar.** Volte aos dados com uma previsão e veja se ela se cumpre.
- **Separe o testado do que só combina.** A curva da luz foi testada. O galo, não.
