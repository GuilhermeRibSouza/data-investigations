# Gabarito do Caso 08

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os códigos abaixo são um caminho possível. Se o seu chega às mesmas respostas, também está certo. Rode-os na ordem, porque cada missão usa o que veio antes.

## Missão 1: conheça os arquivos

```python
import matplotlib.pyplot as plt
import pandas as pd

contas = pd.read_csv("contas.csv")
hidrometro = pd.read_csv("hidrometro.csv")
chuva = pd.read_csv("chuva.csv")
temporizador = pd.read_csv("temporizador.csv")
diario = pd.read_csv("diario.csv")
depoimentos = pd.read_csv("depoimentos.csv")

print(hidrometro.shape)
print(contas)
print(temporizador)
```

```text
(1465, 2)
       mes  metros_cubicos
0  07/2026            23.4
1  08/2026            24.6
2  09/2026            24.1
3  10/2026            24.3
4  11/2026            48.9
   rega horario  minutos de_fabrica   na_horta
0     1   03:00       30     ligada  desligada
1     2   06:00       30     ligada     ligada
```

São 1.465 leituras. Há três explicações para testar:

| Quem | Explicação |
|---|---|
| Odete | Anselmo leva água da horta nos baldes |
| Bento | Choveu menos, e a mangueira foi mais usada |
| Ivo | O hidrômetro está com defeito |

E alguns detalhes do diário que podem ou não ter relação com a conta: a pilha do temporizador estava fraca em outubro, faltou luz em 5 de novembro, Bento plantou alfaces no dia 6 e apareceu uma poça no canteiro 4.

## Missão 2: do hidrômetro ao consumo

```python
hidrometro["data_hora"] = pd.to_datetime(hidrometro["data_hora"], format="%d/%m/%Y %H:%M")
hidrometro["consumo"] = hidrometro["leitura"].diff()
hidrometro["inicio"] = hidrometro["data_hora"] - pd.Timedelta(hours=1)
horas = hidrometro.dropna(subset=["consumo"]).copy()

print(len(hidrometro), len(horas))
print(horas.head(7))
```

```text
1465 1464
            data_hora  leitura  consumo              inicio
1 2026-10-01 01:00:00   183412      0.0 2026-10-01 00:00:00
2 2026-10-01 02:00:00   183412      0.0 2026-10-01 01:00:00
3 2026-10-01 03:00:00   183412      0.0 2026-10-01 02:00:00
4 2026-10-01 04:00:00   183412      0.0 2026-10-01 03:00:00
5 2026-10-01 05:00:00   183412      0.0 2026-10-01 04:00:00
6 2026-10-01 06:00:00   183412      0.0 2026-10-01 05:00:00
7 2026-10-01 07:00:00   184005    593.0 2026-10-01 06:00:00
```

Confira a última linha à mão: 184.005 − 183.412 = 593 litros, gastos entre 6h e 7h. É a rega automática.

A primeira leitura fica de fora porque não há outra antes dela. Sem as duas, não dá para saber o consumo.

## Missão 3: confira a conta

```python
horas["mes"] = horas["inicio"].dt.month
por_mes = horas.groupby("mes")["consumo"].sum() / 1000
print(por_mes.round(1))
```

```text
mes
10    24.3
11    48.9
Name: consumo, dtype: float64
```

Os números são iguais aos da conta: 24,3 e 48,9 metros cúbicos. **A empresa de água cobrou o que o hidrômetro marcou.**

```python
contas.plot(x="mes", y="metros_cubicos", kind="bar", legend=False)
plt.title("A conta de água da horta")
plt.xlabel("Mês")
plt.ylabel("Metros cúbicos")
plt.show()
```

![Gráfico de barras: quatro meses perto de 24 metros cúbicos e novembro com 48,9](imagens/missao-3.png)

De julho a outubro, a conta quase não varia. Novembro não é um mês um pouco mais alto: é outra coisa.

> **A armadilha:** quem tira o mês de `data_hora` joga a última hora de cada mês para o mês seguinte. Novembro fica com 48.855 litros, em vez de 48.880, e aparecem 25 litros em dezembro. Aqui a diferença é pequena, mas nas próximas missões a hora certa importa muito.

## Missão 4: em que dia mudou?

```python
horas["dia"] = horas["inicio"].dt.normalize()
por_dia = horas.groupby("dia")["consumo"].sum()

por_dia.plot()
plt.title("Consumo da horta por dia")
plt.xlabel("Dia")
plt.ylabel("Litros")
plt.show()
```

![Gráfico de linha: o consumo diário fica abaixo de 1.000 litros, salta em 6 de novembro e salta de novo em 14 de novembro](imagens/missao-4.png)

São **dois degraus**, e não uma subida aos poucos. Os números mostram as datas:

```python
print(por_dia.loc[:"2026-11-05"].max())
print(por_dia.loc["2026-11-04":"2026-11-16"])
```

```text
933.0
dia
2026-11-04     931.0
2026-11-05     826.0
2026-11-06    1475.0
2026-11-07    1317.0
2026-11-08    1444.0
2026-11-09    1394.0
2026-11-10    1229.0
2026-11-11    1189.0
2026-11-12    1518.0
2026-11-13    1453.0
2026-11-14    1752.0
2026-11-15    2096.0
2026-11-16    2096.0
Name: consumo, dtype: float64
```

Até 5 de novembro, nenhum dia passou de 933 litros. O primeiro salto é em **6 de novembro**. O segundo começa no dia **14** e aparece inteiro no dia 15.

Dois degraus sugerem **duas causas**. Quem procura uma só para de investigar na metade.

> **Leia o eixo:** neste gráfico, o eixo vertical não começa em zero. Ele mostra bem as datas, mas exagera o tamanho dos saltos. Para comparar tamanhos, use os números.

## Missão 5: em que horas?

```python
horas["hora"] = horas["inicio"].dt.hour
horas["fase"] = "1. normal"
horas.loc[horas["dia"] >= "2026-11-06", "fase"] = "2. primeiro salto"
horas.loc[horas["dia"] >= "2026-11-14", "fase"] = "3. segundo salto"

perfil = horas.pivot_table(index="hora", columns="fase", values="consumo", aggfunc="mean")
print(perfil.round(0))
```

```text
fase  1. normal  2. primeiro salto  3. segundo salto
hora                                                
0           0.0                0.0              24.0
1           0.0                0.0              25.0
2           0.0                0.0              24.0
3           0.0              597.0             623.0
4           0.0                0.0              25.0
5           0.0                0.0              25.0
6         600.0              598.0             619.0
7           0.0                0.0              25.0
8           5.0                5.0              38.0
9          13.0               12.0              33.0
10          9.0                0.0              38.0
11          0.0                0.0              26.0
12          0.0                0.0              26.0
13          0.0                0.0              26.0
14          0.0                0.0              26.0
15          8.0               12.0              38.0
16          9.0               15.0              33.0
17        141.0              138.0             162.0
18          0.0                0.0              26.0
19          0.0                0.0              26.0
20          0.0                0.0              26.0
21          0.0                0.0              26.0
22          0.0                0.0              26.0
23          0.0                0.0              26.0
```

```python
perfil.plot()
plt.title("Consumo médio em cada hora do dia")
plt.xlabel("Hora")
plt.ylabel("Litros")
plt.show()
```

![Gráfico de linha com três fases: um pico novo às 3h a partir da segunda fase e, na terceira, uma linha que nunca volta a zero](imagens/missao-5.png)

Cada fase tem a sua marca:

- **Primeiro salto:** surge um pico às **3h**, do mesmo tamanho do pico das 6h, perto de 600 litros. O resto do dia não muda.
- **Segundo salto:** o **chão** sobe. Nas horas em que a horta gastava zero, passam agora cerca de 25 litros, de dia e de noite.

Um pico tem hora marcada, como uma máquina. Um chão que sobe não para nunca, como um **vazamento**.

## Missão 6: o que aconteceu naquele momento?

```python
regas_das_3h = horas[(horas["hora"] == 3) & (horas["consumo"] > 0)]
print(regas_das_3h["inicio"].min())

horas_zeradas = horas[horas["consumo"] == 0]
print(horas_zeradas["inicio"].max())
```

```text
2026-11-06 03:00:00
2026-11-14 09:00:00
```

A primeira rega das 3h foi na madrugada de **6 de novembro**. A última hora sem consumo começou às 9h de **14 de novembro**: das 10h em diante, a água nunca mais parou.

```python
diario["dia"] = pd.to_datetime(diario["data"], format="%d/%m/%Y")

perto_da_rega = diario[(diario["dia"] >= "2026-11-04") & (diario["dia"] <= "2026-11-06")]
print(perto_da_rega[["data", "hora", "anotacao"]])

perto_do_vazamento = diario[(diario["dia"] >= "2026-11-13") & (diario["dia"] <= "2026-11-17")]
print(perto_do_vazamento[["data", "hora", "anotacao"]])
```

```text
          data   hora                                                                  anotacao
8   04/11/2026  05:15                                    O Anselmo de novo, com os dois baldes.
9   05/11/2026  16:20                      Faltou luz no bairro das 14h às 16h. Voltou sozinha.
10  06/11/2026  17:55  Plantei quarenta mudas de alface no canteiro 5. Vão beber bastante água.
          data   hora                                                                            anotacao
13  14/11/2026  10:15  Mutirão dos tomateiros: fincamos oito estacas de ferro no canteiro 4. Ficou lindo!
14  17/11/2026  16:40                              Tem uma poça ao lado do canteiro 4. Deve ser da chuva.
```

### A rega das 3h

As peças se encaixam:

1. O temporizador sai da fábrica com **duas** regas ligadas, às 3h e às 6h. Na instalação, Rui desligou a das 3h.
2. Quando falta luz, é a pilha que guarda esse ajuste. Em 13 de outubro, Ivo anotou que ela estava fraca.
3. Em 5 de novembro, faltou luz das 14h às 16h. Na madrugada seguinte, a horta foi regada às 3h.

O aparelho **voltou ao ajuste de fábrica**. Isso também explica os canteiros "encharcados logo cedo" que Bento viu no dia 9.

> **A pista falsa:** Bento plantou quarenta alfaces justamente em 6 de novembro. A data combina, mas a hora não: ele plantou no fim da tarde, e a primeira rega das 3h já tinha acontecido na madrugada daquele dia. Além disso, a água extra passa às 3h, e não às 17h, quando a mangueira é usada. A Missão 7 confirma isso.

### O vazamento

No dia 14, às 10h15, Célia anotou que o mutirão tinha fincado oito estacas de ferro no canteiro 4. Foi nessa hora que a água deixou de parar. No dia 17, apareceu uma poça ali ao lado. Seria da chuva?

```python
chuva["dia"] = pd.to_datetime(chuva["data"], format="%d/%m/%Y")
print(chuva[(chuva["dia"] >= "2026-11-10") & (chuva["dia"] <= "2026-11-17")][["data", "milimetros"]])
```

```text
          data  milimetros
40  10/11/2026          11
41  11/11/2026           6
42  12/11/2026           0
43  13/11/2026           0
44  14/11/2026           0
45  15/11/2026           0
46  16/11/2026           0
47  17/11/2026           0
```

Não chovia havia seis dias. O mais provável é que uma estaca tenha furado o cano.

## Missão 7: teste as outras explicações

### Anselmo e os baldes

```python
vistos = diario[diario["voluntario"] == "Odete"]
horas["anselmo"] = horas["dia"].isin(vistos["dia"])

cinco = horas[horas["hora"] == 5]
print(cinco.groupby(["fase", "anselmo"]).agg(
    dias=("consumo", "count"),
    menor=("consumo", "min"),
    media=("consumo", "mean"),
    maior=("consumo", "max"),
).round(1))
```

```text
                           dias  menor  media  maior
fase              anselmo                           
1. normal         False      34    0.0    0.0    0.0
                  True        2    0.0    0.0    0.0
2. primeiro salto False       7    0.0    0.0    0.0
                  True        1    0.0    0.0    0.0
3. segundo salto  False      15    0.0   24.5   28.0
                  True        2   26.0   27.0   28.0
```

Nos três primeiros encontros, o hidrômetro marcou **zero** entre 5h e 6h. Nos dois últimos, marcou de 26 a 28 litros, dentro do que o vazamento já gastava nos outros dias. Se dois baldes tivessem sido enchidos ali, haveria uns 20 litros **a mais**.

Há outras duas provas a favor dele:

- **A ordem:** Odete já via os baldes em 26 de outubro, e o consumo só subiu em 6 de novembro.
- **O tamanho:** dois baldes por dia, durante 30 dias, dariam 600 litros. O aumento passou de 24 mil.

> **A armadilha:** a média do último grupo é 27,0 com Anselmo e 24,5 sem ele. Parece uma pequena diferença, mas a segunda média inclui o dia 14, quando o vazamento ainda não tinha começado às 5h. Olhe também o menor e o maior valor.

### A chuva e a mangueira

```python
chuva["mes"] = chuva["dia"].dt.month
chuva["choveu"] = chuva["milimetros"] > 0
print(chuva.groupby("mes")[["milimetros", "choveu"]].sum())

mangueira = horas[horas["hora"] == 17].merge(chuva[["dia", "choveu"]], on="dia")
print(mangueira.groupby("mes")["consumo"].sum())
```

```text
     milimetros  choveu
mes                    
10           91       8
11          132      10
mes
10    4437.0
11    4513.0
Name: consumo, dtype: float64
```

Bento se enganou: choveu **mais** em novembro, 132 milímetros contra 91. O consumo das 17h subiu só 76 litros, e nem isso é da mangueira: desde o dia 14, essa hora também inclui o vazamento.

E as alfaces? Compare os dias secos antes e depois do plantio, sem os dias de vazamento:

```python
secos = mangueira[(mangueira["choveu"] == False) & (mangueira["dia"] < "2026-11-14")]
print(secos.groupby("fase")["consumo"].mean().round(0))
```

```text
fase
1. normal            196.0
2. primeiro salto    222.0
Name: consumo, dtype: float64
```

São 26 litros a mais por dia seco. O primeiro salto foi de uns 600 litros **por dia**.

### O hidrômetro

Em outubro, com a horta fechada, ele marcou zero em todas as horas da noite:

```python
noites = horas[(horas["hora"] >= 19) & (horas["mes"] == 10)]
print(len(noites), noites["consumo"].max())
```

```text
155 0.0
```

Um aparelho que inventa água não passaria 155 horas noturnas parado para só começar no dia 14, às 10h. Ivo **viu certo e explicou errado**: o ponteiro girava porque a água estava mesmo passando. O relato dele é uma das melhores provas do vazamento.

## Missão 8: meça cada causa

```python
novembro = horas[horas["mes"] == 11]
com_vazamento = novembro[novembro["inicio"] > horas_zeradas["inicio"].max()]

# Da meia-noite às 3h, ninguém usa a horta: o que passa é só o vazamento.
por_hora = com_vazamento[com_vazamento["hora"] < 3]["consumo"].mean()
vazamento = por_hora * len(com_vazamento)

# Às 3h, desconte o vazamento, para não contar a mesma água duas vezes.
madrugadas = len(com_vazamento[com_vazamento["hora"] == 3])
rega = novembro[novembro["hora"] == 3]["consumo"].sum() - por_hora * madrugadas

total = novembro["consumo"].sum()
normal = total - rega - vazamento

partes = pd.DataFrame({
    "parte": ["uso normal", "rega das 3h", "vazamento"],
    "litros": [normal, rega, vazamento],
})
partes["do_total"] = (100 * partes["litros"] / total).round(1)

print(round(por_hora, 1), len(com_vazamento), madrugadas)
print(partes.round(0))
print(round(100 * rega / (rega + vazamento)))
```

```text
26.1 398 16
         parte   litros  do_total
0   uso normal  23567.0      48.0
1  rega das 3h  14940.0      31.0
2    vazamento  10373.0      21.0
59
```

```python
partes.plot(x="parte", y="litros", kind="bar", legend=False, rot=0)
plt.title("Para onde foi a água de novembro")
plt.xlabel("")
plt.ylabel("Litros")
plt.show()
```

![Gráfico de barras: uso normal com cerca de 23.600 litros, rega das 3h com 14.900 e vazamento com 10.400](imagens/missao-8.png)

O vazamento gastou 26,1 litros por hora durante 398 horas. Do desperdício de novembro, **59% vieram da rega das 3h e 41%, do vazamento**. O uso normal foi de 23,6 metros cúbicos, um pouco menos que em outubro, que tem um dia a mais e teve menos chuva.

> **Por que as causas somam mais que o aumento?** Juntas, elas gastaram 25.313 litros, mas a conta subiu 24.589. A diferença, de 724 litros, é o quanto o uso normal **caiu** de outubro para novembro. Sem as duas causas, a conta de novembro teria sido menor que a de outubro.

Se o seu resultado ficou perto disso, está certo. A média do vazamento muda um pouco conforme as horas escolhidas.

> **A armadilha:** quem soma tudo o que passou às 3h e também o vazamento de todas as horas conta 417 litros duas vezes.

### E em dezembro?

```python
rega_por_dia = rega / len(novembro[(novembro["hora"] == 3) & (novembro["consumo"] > 0)])
print(round(31 * rega_por_dia / 1000, 1))
print(round(31 * 24 * por_hora / 1000, 1))
```

```text
18.5
19.4
```

**A ordem se inverte.** Em um mês inteiro, a rega gastaria 18,5 metros cúbicos, e o vazamento, 19,4. Em novembro, ele pesou menos só porque começou depois.

Para Célia, a boa notícia é que a rega não custa quase nada para resolver: basta desligar a das 3h e trocar a pilha. O dinheiro do conserto deve ir para o cano.

## Conclusão modelo

> **Por que o consumo dobrou:** por duas causas somadas. O temporizador voltou ao ajuste de fábrica e passou a regar também às 3h. Oito dias depois, começou um vazamento contínuo.
>
> **Evidências:** a primeira rega das 3h foi em 6 de novembro, na madrugada seguinte à falta de luz, com a pilha do aparelho fraca. A última hora sem consumo foi às 9h do dia 14, pouco antes da anotação sobre as estacas no canteiro 4, onde surgiu uma poça sem que tivesse chovido.
>
> **Quanto cada causa pesou:** cerca de 14,9 metros cúbicos da rega e 10,4 do vazamento, ou 59% e 41% do desperdício.
>
> **Sobre Anselmo:** nada indica que ele tenha tirado água da horta. O hidrômetro não registrou os baldes em nenhum dos cinco dias, e os encontros começaram antes do aumento.
>
> **Explicações descartadas:** choveu mais em novembro, e não menos. As alfaces foram plantadas depois da primeira rega das 3h. O hidrômetro funcionava: marcou zero em todas as noites de outubro.
>
> **O que os dados não mostram:** o hidrômetro diz quanto e quando, mas não **onde**. O furo no canteiro 4 é uma suspeita forte, a confirmar cavando. As tabelas também não dizem o que havia nos baldes nem por que Anselmo não quis falar.
>
> **Confiança:** alta nas datas, nas horas e nos litros. Alta na causa da rega, que se confirma olhando o aparelho. Média para alta na causa do vazamento, até alguém ver o cano.
>
> **O que consertar primeiro:** desligar a rega das 3h e trocar a pilha hoje mesmo. Usar o dinheiro no cano, que gastaria 19,4 metros cúbicos em dezembro.
>
> **Sobre o portão:** trancá-lo não pouparia um litro.

## Epílogo

No sábado, a assembleia começou no canteiro 4, com uma pá. A meio metro de profundidade, a ponta de uma estaca atravessava o cano. Célia riu primeiro: a estaca era a dela.

Rui já tinha trocado a pilha. Faltava a votação do portão, e ninguém levantou a mão.

Foi Rosa quem falou, na primeira visita desde a doença. Queria agradecer a quem tinha cuidado das mudas do canteiro 2. Todos se olharam. Anselmo olhou para o chão.

Em casa, ele junta água da chuva em um tambor. Quando soube que a vizinha estava de cama, passou a trazer dois baldes, antes de o sol nascer, para ninguém ver. Tinha medo de que as mudas não vingassem e não queria que Rosa soubesse por outra pessoa.

"Era para ser surpresa", explicou.

Odete foi a primeira a se levantar. Pediu desculpas na frente de todos e perguntou se ele precisava de ajuda com o segundo balde. No diário, na segunda-feira, a letra dela anotou: "05:10. Anselmo e eu, dois baldes. Ótima conversa."

O portão continua aberto.

## O que levar deste caso

- **Um aumento pode ter mais de uma causa.** Dois degraus no gráfico pediam duas explicações.
- **Um total esconde o ritmo.** A conta do mês dizia "dobrou". Foi a hora do dia que mostrou o que tinha acontecido.
- **Olhe para o que deveria ser zero.** O vazamento só ficou claro nas horas em que ninguém usava água.
- **Quem viu certo pode explicar errado.** Ivo, Bento e Odete contaram fatos verdadeiros. As conclusões é que não se sustentavam.
- **Compare tamanhos antes de acusar.** Vinte litros não explicam 24 mil.
- **O que mais pesou até agora pode não ser o que mais vai pesar.** Para decidir o conserto, olhe para a frente.
- **Silêncio não é confissão.** Anselmo tinha um segredo, e era uma gentileza.
