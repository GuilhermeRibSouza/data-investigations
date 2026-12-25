# Gabarito do Caso 19

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os códigos seguem a ordem das missões e cada um usa o que veio antes.

**Resumo:** o forno **estava lá**, mas não foi ele. Quatro das cinco quedas aconteceram no **intervalo de um jogo do Brasil**, na Copa de 2022, quando o prédio inteiro foi para a cozinha ao mesmo tempo. A outra veio de uma máquina de solda. Mesmo sem o forno, a luz teria caído em todas. Tainá não deve a multa.

## Missão 1: a acusação

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

banco = sqlite3.connect("caso19.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

quedas = pd.read_sql("""
    SELECT q.queda, q.caiu, q.voltou,
           ROUND((julianday(q.voltou) - julianday(q.caiu)) * 1440) AS minutos,
           CASE WHEN u.equipamento IS NULL THEN 'não' ELSE 'sim' END AS forno
    FROM quedas AS q
    LEFT JOIN usos AS u ON u.equipamento LIKE 'forno%'
                       AND q.caiu >= u.liga
                       AND q.caiu < u.desliga
    ORDER BY q.caiu
""", banco)
print(quedas)
```

```text
   queda              caiu            voltou  minutos forno
0      1  2022-11-22 10:20  2022-11-22 10:41     21.0   não
1      2  2022-11-24 16:52  2022-11-24 17:09     17.0   sim
2      3  2022-11-28 13:51  2022-11-28 14:04     13.0   sim
3      4  2022-12-02 16:53  2022-12-02 17:12     19.0   não
4      5  2022-12-09 12:51  2022-12-09 13:06     15.0   sim
```

O forno estava ligado em **três das cinco** quedas. É a maioria, mas não basta: em duas, ele estava desligado, e a luz caiu mesmo assim. Isso já derruba a frase "sem o forno, a luz não cai". Ainda não inocenta Tainá nas outras três.

## Missão 2: a conta de Seu Valter

```python
print(pd.read_sql("""
    WITH forno AS (
        SELECT SUM(julianday(desliga) - julianday(liga)) * 24 AS ligado
        FROM usos
        WHERE equipamento LIKE 'forno%'
    )
    SELECT 'ligado' AS forno, ROUND(ligado) AS horas, 3 AS quedas, ROUND(100 * 3 / ligado, 2) AS por_100_horas FROM forno
    UNION ALL
    SELECT 'desligado', ROUND(38 * 24 - ligado), 2, ROUND(100 * 2 / (38 * 24 - ligado), 2) FROM forno
""", banco))
```

```text
       forno  horas  quedas  por_100_horas
0     ligado   58.0       3           5.17
1  desligado  854.0       2           0.23
```

Com o forno ligado, há 22 vezes mais quedas por hora. O número é verdadeiro e impressiona. Ele mostra que o forno e as quedas **andam juntos**. Não mostra que um causa o outro.

## Missão 3: os minutos antes da queda

```python
consumo = pd.read_sql("SELECT * FROM consumo", banco, parse_dates=["horario"])


def janela(inicio, antes=30, depois=120):
    inicio = pd.Timestamp(inicio)
    trecho = consumo[consumo["horario"].between(inicio - pd.Timedelta(minutes=antes), inicio + pd.Timedelta(minutes=depois))]
    minutos = (trecho["horario"] - inicio).dt.total_seconds() / 60
    return pd.Series(trecho["kw"].values, index=minutos.astype(int))


for caiu in quedas["caiu"]:
    janela(caiu, antes=60, depois=40).plot(label=caiu)
plt.axhline(60, color="black", linestyle="--")
plt.title("O consumo em volta de cada queda")
plt.xlabel("Minutos a partir da queda")
plt.ylabel("kW")
plt.legend()
plt.show()

for caiu in quedas["caiu"]:
    antes = janela(caiu, antes=35, depois=0)
    print(caiu, "| meia hora antes:", antes.iloc[0], "kW | na queda:", antes.iloc[-1], "kW")
```

```text
2022-11-22 10:20 | meia hora antes: 23.2 kW | na queda: 64.0 kW
2022-11-24 16:52 | meia hora antes: 25.4 kW | na queda: 68.0 kW
2022-11-28 13:51 | meia hora antes: 26.2 kW | na queda: 67.0 kW
2022-12-02 16:53 | meia hora antes: 21.3 kW | na queda: 64.0 kW
2022-12-09 12:51 | meia hora antes: 26.1 kW | na queda: 68.0 kW
```

![O consumo em volta das cinco quedas: baixo e quieto até uns dez minutos antes, um salto acima de 60 kW e o zero da falta de luz](imagens/quedas.png)

O prédio puxava de 20 a 29 kW e, em poucos minutos, passou dos 60. A subida foi de uns 40 kW, **oito vezes** o que o forno puxa. E o forno não foi ligado naquele momento: em 28 de novembro e em 9 de dezembro, ele já trabalhava havia mais de três horas.

## Missão 4: o que se repete, e o que destoa

```python
print(pd.read_sql("SELECT * FROM registros", banco))
print(pd.read_sql("SELECT pessoa, depoimento FROM depoimentos", banco))
```

```text
          dia                                                                              registro
0  2022-11-10                                                               limpeza da caixa-d'água
1  2022-11-14                                                             Tainá se mudou para o 302
2  2022-11-22             visita do técnico do elevador, das 10h às 11h30, com uma máquina de solda
3  2022-11-29                    a bomba-d'água foi para o conserto; a água vem da rua até o dia 1º
4  2022-12-01                             Tainá viajou e deixou a chave na portaria; volta no dia 5
5  2022-12-05  confraternização no salão de festas, das 15h30 às 18h30: 74 pessoas e uma pipoqueira
6  2022-12-08                                                                               feriado
7  2022-12-12                                                       pintura do corredor do 2º andar
       pessoa                                                                                                                                                            depoimento
0  Seu Valter        Moro aqui há 30 anos. Não tivemos uma queda sequer na semana antes de ela chegar. Depois que ela chegou, foram cinco. Forno elétrico em prédio velho dá nisso.
1       Tainá                           Meu forno puxa 5 quilowatts, e eu uso quase todo dia. Se fosse ele, a luz cairia quase todo dia. Numa das vezes, eu nem estava em Salvador.
2     Edvaldo  Quando cai, quem desce para religar sou eu. O disjuntor geral desarma acima de 60 quilowatts. Em dia comum, no meio da tarde, a gente fica em torno da metade disso.
3  Dona Irene                                                         Só sei que duas vezes a pipoca ficou crua dentro do micro-ondas. E eu não era a única reclamando no corredor.
```

**A que destoa é a de 22 de novembro.** Ela foi de manhã, com o forno desligado. O livro registra a visita do técnico do elevador, das 10h às 11h30, com uma **máquina de solda**. A luz caiu às 10h20, dentro da visita, e o consumo pulou de 24 para 64 kW de uma leitura para a outra. É o jeito de uma máquina grande sendo ligada. Ninguém escreveu "foi a solda": a conclusão é sua, e é forte.

**As outras quatro se parecem.** O consumo ficou baixo e parado por quase uma hora, começou a subir uns cinco minutos antes e saltou. Na solda, não houve essa subida: uma máquina só foi ligada. Dona Irene conta o que os números não mostram: a pipoca estava no micro-ondas, e ela "não era a única". Muita gente foi para a cozinha **ao mesmo tempo**. O que falta é saber por quê.

## Missão 5: o que os dados não contam

As quatro datas são de **jogos do Brasil na Copa do Mundo de 2022**. A queda veio sempre no mesmo minuto, e não na mesma hora:

| Dia | Jogo | Começo (Brasília) | Queda | Minutos depois |
|---|---|---|---|---|
| 24/11 | Brasil x Sérvia | 16h | 16h52 | 52 |
| 28/11 | Brasil x Suíça | 13h | 13h51 | 51 |
| 2/12 | Camarões x Brasil | 16h | 16h53 | 53 |
| 9/12 | Croácia x Brasil | 12h | 12h51 | 51 |

O primeiro tempo dura 45 minutos, mais os acréscimos. O minuto 51 ou 52 cai no **intervalo**.

Duas fontes: a [Agência Brasil](https://agenciabrasil.ebc.com.br/esportes/noticia/2022-11/richarlison-decide-e-brasil-inicia-copa-com-vitoria-sobre-servia), sobre a estreia, e o [Canal Solar](https://canalsolar.com.br/jogos-do-brasil-na-copa-registraram-queda-no-consumo-de-energia), que traz os horários dos outros jogos e já fala do consumo de energia. Se ele não abrir, o [Diário do Nordeste](https://diariodonordeste.verdesmares.com.br/jogada/fifa-divulga-tabela-detalhada-da-copa-do-mundo-veja-horarios-dos-jogos-do-brasil-1.3212374) tem os três primeiros, e o [Money Times](https://www.moneytimes.com.br/brasil-x-croacia-confira-o-horario-e-onde-assistir-ao-jogo-desta-sexta-9-12/), o da Croácia.

Este é o indício mais forte até aqui. Quando o jogo mudou das 16h para as 13h, a queda mudou junto. Os bolos da tarde, das 16h às 18h, não explicam isso.

## Missão 6: a resposta de Seu Valter

**A comparação justa.** Para cada horário da tabela do Edvaldo, veja o que houve entre o minuto 45 e o 65:

```python
usos = pd.read_sql("SELECT * FROM usos", banco, parse_dates=["liga", "desliga"])
forno = usos[usos["equipamento"].str.startswith("forno")]

jogos = pd.read_csv("tabela-do-edvaldo.csv")
jogos["brasil"] = jogos["jogo"].str.contains("Brasil")
horarios = jogos.groupby("comeco")["brasil"].max().reset_index()  # jogos simultâneos viram uma linha

linhas = []
for _, jogo in horarios.iterrows():
    intervalo = pd.Timestamp(jogo["comeco"]) + pd.Timedelta(minutes=50)
    trecho = janela(jogo["comeco"], antes=0).loc[45:65]
    linhas.append({
        "comeco": jogo["comeco"],
        "brasil": jogo["brasil"],
        "forno": ((forno["liga"] <= intervalo) & (intervalo < forno["desliga"])).any(),
        "maior_kw": trecho.max(),
        "caiu": trecho.min() == 0,
    })
intervalos = pd.DataFrame(linhas)

print(intervalos.groupby(["brasil", "forno"]).agg(ocasioes=("caiu", "size"), quedas=("caiu", "sum"), maior_kw=("maior_kw", "max")))
print(intervalos[intervalos["brasil"]])
```

```text
              ocasioes  quedas  maior_kw
brasil forno                            
False  False        36       0      29.9
       True         13       0      34.4
True   False         1       1      64.0
       True          4       3      68.0
              comeco  brasil  forno  maior_kw   caiu
15  2022-11-24 16:00    True   True      68.0   True
30  2022-11-28 13:00    True   True      67.0   True
39  2022-12-02 16:00    True  False      64.0   True
45  2022-12-05 16:00    True   True      32.0  False
48  2022-12-09 12:00    True   True      68.0   True
```

Leia os quatro grupos:

- **Jogo de outras seleções, com o forno ligado:** 13 intervalos, **nenhuma** queda. O forno estava lá e nada aconteceu.
- **Jogo do Brasil, sem o forno:** um intervalo, uma queda. Foi em 2 de dezembro, com Tainá viajando.
- **Jogo do Brasil, com o forno:** quatro intervalos, três quedas.
- **Sem um nem outro:** nenhuma queda.

O que muda o resultado é o Brasil em campo, e não o forno. (Se você só usou os jogos da tarde, os grupos dos outros jogos ficam menores, e a conclusão é a mesma.)

E a queda da solda, em 22 de novembro? Naquele dia, houve um jogo às 10h, mas a luz caiu no minuto 20 e já tinha voltado no minuto 45. Fora da janela, ela não entra na conta.

> **O ponto fraco:** o Brasil só jogou cinco vezes, e **uma só** sem o forno. É pouco para confiar apenas neste quadro. Por isso, as outras provas importam: a queda mudou de hora com o jogo, o pico passa do limite mesmo sem o forno, e o país inteiro fez o mesmo.

**O primeiro argumento.** A conta das 22 vezes junta horas muito diferentes. Os jogos do Brasil trazem encomendas **e** trazem a corrida para a cozinha. Uma terceira coisa mexe com as duas. Fora dos intervalos do Brasil, o forno trabalhou mais de 50 horas, e a luz não caiu **nenhuma** vez:

```python
horas = (forno["desliga"] - forno["liga"]).dt.total_seconds().sum() / 3600
print("Horas de forno:", horas, "| Fora dos intervalos do Brasil:", round(horas - 4 * 20 / 60, 1))
```

```text
Horas de forno: 58.0 | Fora dos intervalos do Brasil: 56.7
```

**E sem o forno?** Tire os 5 kW do momento de cada queda:

```python
for caiu, ligado in zip(quedas["caiu"], quedas["forno"]):
    pico = janela(caiu, antes=5, depois=0).max()
    sem_forno = round(pico - (5 if ligado == "sim" else 0), 1)
    print(caiu, "| pico:", pico, "| sem o forno:", sem_forno, "| cairia?", sem_forno > 60)
```

```text
2022-11-22 10:20 | pico: 64.0 | sem o forno: 64.0 | cairia? True
2022-11-24 16:52 | pico: 68.0 | sem o forno: 63.0 | cairia? True
2022-11-28 13:51 | pico: 67.0 | sem o forno: 62.0 | cairia? True
2022-12-02 16:53 | pico: 64.0 | sem o forno: 64.0 | cairia? True
2022-12-09 12:51 | pico: 68.0 | sem o forno: 63.0 | cairia? True
```

Sem o forno, o consumo ainda passaria de 60 kW em todas. A luz cairia do mesmo jeito.

> **Seja justo com Seu Valter.** O forno não é invisível: ele pôs 5 kW em cima de um prédio que já estava no limite. Se os vizinhos tivessem puxado um pouco menos, ele poderia ter feito a diferença. Nestes cinco dias, não fez.

**O segundo argumento.** Em 5 de dezembro, o Brasil jogou, o forno estava ligado e a luz não caiu. O livro explica: havia uma **confraternização no salão de festas**, com 74 pessoas, em um prédio de uns 80 moradores, e **uma** pipoqueira. Quase todo mundo estava lá. Muito provavelmente, viram o jogo ali. O pico foi de 32 kW. O jogo não derruba a luz sozinho. O que derruba é cada apartamento ligar o seu micro-ondas no mesmo minuto. O dia que parecia desmentir a explicação ajudou a deixá-la mais exata.

## Missão 7: o país inteiro

```python
carga = pd.read_csv("https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/curva-carga-ho/CURVA_CARGA_2022.csv", sep=";")
carga.columns = ["sigla", "regiao", "horario", "mw"]
carga["horario"] = pd.to_datetime(carga["horario"])

nordeste = carga[(carga["regiao"] == "NORDESTE") & carga["horario"].between("2022-11-07", "2022-12-14 23:00")].copy()
nordeste["dia"] = nordeste["horario"].dt.strftime("%Y-%m-%d")
nordeste["hora"] = nordeste["horario"].dt.hour
nordeste["semana"] = nordeste["horario"].dt.day_of_week

do_brasil = horarios.loc[horarios["brasil"], "comeco"]
comuns = nordeste[~nordeste["dia"].isin(do_brasil.str[:10])]
normal = comuns.groupby(["semana", "hora"])["mw"].mean().rename("normal")
nordeste = nordeste.join(normal, on=["semana", "hora"])
nordeste["diferenca"] = ((nordeste["mw"] / nordeste["normal"] - 1) * 100).round(1)

for comeco in do_brasil:
    inicio = pd.Timestamp(comeco)
    jogo = nordeste[nordeste["horario"].between(inicio, inicio + pd.Timedelta(hours=1))]
    print(comeco, jogo["diferenca"].tolist())
```

```text
2022-11-24 16:00 [-11.7, -8.6]
2022-11-28 13:00 [-8.5, -11.7]
2022-12-02 16:00 [-16.2, -13.5]
2022-12-05 16:00 [-14.1, -10.0]
2022-12-09 12:00 [-13.7, -16.7]
```

Nas duas horas a partir do começo do jogo, o Nordeste puxou de 8% a 17% menos energia do que em um dia comum. Nos cinco jogos, a região inteira parou, como o Edifício Maresia. (Um dos dias "comuns", 8 de dezembro, foi feriado. Tirá-lo muda um pouco os números de quinta-feira, e não a conclusão.)

**E o salto do intervalo?** Ele não aparece, porque cada linha é a média de uma hora. No próprio prédio, a média também o esconde:

```python
hora = consumo[consumo["horario"].between("2022-12-05 16:00", "2022-12-05 16:55")]["kw"]
print("5 de dezembro, das 16h às 17h | maior:", hora.max(), "| média:", round(hora.mean(), 1))
```

```text
5 de dezembro, das 16h às 17h | maior: 32.0 | média: 23.0
```

Quem mediu de minuto em minuto foi o próprio ONS, e a imprensa contou:

| Jogo | O salto no intervalo | Fonte |
|---|---|---|
| Sérvia | Cerca de 2.600 MW, ou 4% da carga do país | [IstoÉ Dinheiro](https://www.istoedinheiro.com.br/carga-de-energia-reduziu/), com a Reuters |
| Croácia | 2.000 MW em nove minutos, ou 3% | [Brazil Journal](https://braziljournal.com/na-copa-o-desafio-do-ons-e-garantir-a-tv-ligada-e-a-cerveja-gelada/) |

O diretor do ONS dá a mesma explicação de Dona Irene: no intervalo, as pessoas abrem a geladeira e ligam o micro-ondas.

**O que isso prova?** Que o efeito existe e é grande, em todo o país. **O que não prova:** que foi ele no Edifício Maresia. Para isso, você precisou dos dados do prédio. As duas coisas juntas é que convencem.

## Missão 8: conte para o condomínio

![Modelo de painel: título com o veredito, as linhas de consumo alinhadas pelo minuto do jogo com o limite de 60 kW, as barras com ocasiões e quedas em cada situação, a recomendação e a fonte](imagens/painel-modelo.png)

**A recomendação, com número:** o pior momento chegou a 68 kW. Para ficar abaixo de 60, é preciso cortar pouco mais de 8 kW. A 1,2 kW cada um, são **sete micro-ondas** a menos ao mesmo tempo, e ainda assim o prédio ficaria em 59,6 kW, no limite. Com folga, **dez**: 56 kW. O salão já mostrou que dá: em 5 de dezembro, o pico foi de 32 kW.

**E a final, no domingo, 18 de dezembro?** O Brasil já está fora. Nos jogos das outras seleções, o prédio nem se mexeu. Uma final pode ser diferente, e os dados não têm nenhuma. Um telão no salão custa pouco e resolve a dúvida.

## Conclusão modelo

> **Por que a acusação parecia certa:** as quedas só vieram depois de Tainá, o forno estava ligado em três das cinco, e a taxa era 22 vezes maior.
>
> **A queda diferente:** 22 de novembro. Foi a máquina de solda do elevador.
>
> **As outras quatro:** intervalos de jogos do Brasil na Copa (Agência Brasil e Canal Solar).
>
> **Minha comparação:** com o forno ligado, em intervalos de outros jogos, 13 ocasiões e nenhuma queda. Sem o forno, em intervalo do Brasil, uma ocasião e uma queda.
>
> **Se o forno não existisse:** o consumo ainda passaria de 60 kW, e a luz cairia.
>
> **Minha resposta aos dois argumentos:** o jogo traz as encomendas e também a corrida para a cozinha, e por isso o forno e as quedas andam juntos. Em 5 de dezembro, os vizinhos estavam no salão, com uma pipoqueira só.
>
> **O ponto fraco:** só cinco jogos do Brasil, e um só sem o forno.
>
> **O que os dados oficiais confirmam:** a região parou nos cinco jogos. **O que não mostram:** o salto do intervalo, porque são médias de hora. O ONS o mediu de outra forma.
>
> **Tainá deve pagar a multa?** Não.
>
> **Minha recomendação:** todos juntos no salão, com um telão. Ou uns dez micro-ondas a menos no intervalo.
>
> **O que me faria mudar de ideia:** uma queda com o forno ligado em um dia comum, ou picos que ficassem abaixo de 60 kW sem ele.
>
> **Confiança:** alta para o intervalo. São só cinco jogos, mas as pistas são independentes e apontam para o mesmo lado.

## O que é real e o que foi inventado

| Real | Inventado |
|---|---|
| Salvador, os jogos e os horários de começo ([tabela aberta](https://github.com/openfootball/worldcup.json), convertida para o horário de Brasília) | O prédio, as pessoas, o forno e as quedas |
| A carga do Nordeste, dos [dados abertos do ONS](https://dados.ons.org.br/dataset/curva-carga) | O consumo do Edifício Maresia |
| O salto de energia no intervalo, medido pelo ONS | O minuto exato de cada queda, escolhido para cair no intervalo |

Um disjuntor de verdade não desarma sempre no mesmo valor: ele aguenta mais por pouco tempo. O limite fixo de 60 kW simplifica a história.

As fontes foram conferidas em dezembro de 2026. Se algum endereço mudar, pesquise pelo nome da instituição e pela data.

## Epílogo

A reunião começou às oito e terminou às oito e doze, um recorde do Edifício Maresia.

Seu Valter olhou o gráfico na parede por um bom tempo. Depois, tirou a multa do bolso e a rasgou em quatro, como tinha prometido. "A conta estava certa", resmungou. "Estava", disse Tainá. "Só não era sobre mim."

Votaram o telão para a final. Edvaldo ficou encarregado da única pipoqueira. Dona Irene pediu que constasse em ata que a pipoca dela, naquele dia, tinha ficado crua **duas vezes**.

No domingo, Seu Valter bateu no 302 com uma folha dobrada. Tainá respirou fundo antes de abrir. Era uma encomenda: um bolo de aipim, para quarenta pessoas, a ser assado **no sábado**.

"Por garantia", ele disse.

## O que levar deste caso

- **Andar junto não é causar.** Uma taxa 22 vezes maior pode ser verdadeira e enganar.
- **Desconfie de "só começou depois que ela chegou".** Muita coisa começou naquele mês.
- **Preencha os quatro quadrados.** O mais esquecido é "o suspeito estava, e nada aconteceu".
- **Procure a terceira coisa.** Aqui, o jogo ligava o forno e os micro-ondas.
- **Pergunte: e sem ele?** Se o resultado seria o mesmo, ele não decidiu nada.
- **O caso que desmente pode ensinar.** O dia sem queda mostrou que o problema não era o jogo, e sim todos na cozinha.
- **Saiba o que o arquivo consegue mostrar.** Uma média de hora não vê um salto de dez minutos.
