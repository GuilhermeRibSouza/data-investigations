# Gabarito do Caso 10

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os códigos seguem a ordem das perguntas e cada um usa o que veio antes.

**Resumo:** não há um fantasma, e sim três histórias sem relação entre si. Uma máquina toca, um sensor erra a conta e uma pessoa ensaia escondida.

## Pergunta 1: por que o piano toca sozinho?

### Juntar os três arquivos de som

```python
import matplotlib.pyplot as plt
import pandas as pd

setembro = pd.read_csv("som_setembro.csv")
outubro = pd.read_csv("som_outubro.csv").rename(
    columns={"comeco": "inicio", "termino": "fim", "som": "tipo"})
novembro = pd.read_csv("som_novembro.csv").rename(columns={"data_hora": "inicio"})

formato = "%Y-%m-%d %H:%M"
for tabela in [setembro, outubro]:
    tabela["duracao"] = (pd.to_datetime(tabela["fim"], format=formato)
                         - pd.to_datetime(tabela["inicio"], format=formato))
novembro["duracao"] = novembro["duracao_min"] * pd.Timedelta(minutes=1)

colunas = ["inicio", "duracao", "tipo", "volume_db"]
sons = pd.concat([setembro[colunas], outubro[colunas], novembro[colunas]], ignore_index=True)
sons["inicio"] = pd.to_datetime(sons["inicio"], format=formato)
sons["tipo"] = sons["tipo"].str.lower().replace({"musica": "música"})

print(len(sons), len(sons.drop_duplicates()))
sons = sons.drop_duplicates()
```

```text
255 234
```

São 21 linhas repetidas. Parte veio da conexão que caiu, e parte, do dia 31 de outubro, que está em **dois arquivos**. Essas só aparecem como repetidas depois que os três meses são escritos do mesmo jeito.

### As noites com música

Um plantão começa às 22h e termina às 6h. Para pôr a madrugada na noite certa, volte 12 horas antes de pegar o dia:

```python
hora = sons["inicio"].dt.hour
noturnas = sons[(sons["tipo"] == "música") & ((hora >= 22) | (hora < 6))].copy()
noturnas["noite"] = (noturnas["inicio"] - pd.Timedelta(hours=12)).dt.normalize()

print(len(noturnas), noturnas["noite"].min())
print(noturnas["duracao"].value_counts())
```

```text
24 2026-10-05 00:00:00
duracao
0 days 00:12:00    21
0 days 00:34:00     1
0 days 00:41:00     1
0 days 00:28:00     1
Name: count, dtype: int64
```

São as 24 noites de Otília, e a primeira é **5 de outubro**. A duração chama a atenção: 21 músicas têm **exatamente 12 minutos**, e três não.

### O que mudou em 5 de outubro

Três fontes contam pedaços da mesma história:

- **Manutenção, 5 de outubro:** Davi instalou o desumidificador em uma tomada automática, que só libera energia da meia-noite às 5h, com a umidade do palco acima de 70%. A única tomada já estava ocupada, e ele usou um T.
- **Genaro, o afinador:** o "piano" é uma **pianola**. Quando o motor recebe energia, ela toca o rolo inteiro, por doze minutos, e para.
- **Som:** as músicas de 12 minutos.

A ideia é boa: a tomada liga o desumidificador e, junto, a pianola. Se ela estiver certa, o piano deve tocar **em todas** as noites úmidas desde 5 de outubro e **em nenhuma** noite seca.

```python
clima = pd.read_csv("clima.csv").drop_duplicates()
clima["data_hora"] = pd.to_datetime(clima["data_hora"], format=formato)

madrugada = clima[(clima["sensor"] == "palco") & (clima["data_hora"].dt.hour < 5)].copy()
madrugada["noite"] = (madrugada["data_hora"] - pd.Timedelta(hours=12)).dt.normalize()

noites = madrugada.groupby("noite").agg(umidade=("umidade", "max")).reset_index()
noites = noites[noites["noite"] >= "2026-09-01"]
noites["umida"] = noites["umidade"] > 70
noites["tocou"] = noites["noite"].isin(noturnas["noite"])
noites["com_tomada"] = noites["noite"] >= "2026-10-05"

print(noites.groupby(["com_tomada", "umida", "tocou"]).size())
```

```text
com_tomada  umida  tocou
False       False  False    25
            True   False     9
True        False  False    21
                   True      3
            True   False     3
                   True     21
dtype: int64
```

- **Antes da tomada**, houve nove noites úmidas, e o piano não tocou em nenhuma. A umidade sozinha não basta.
- **Depois dela**, o piano tocou em 21 das 24 noites úmidas. E ficou calado em 21 das 24 secas.

Sobram seis noites que não obedecem à regra:

```python
print(noites[noites["com_tomada"] & (noites["umida"] != noites["tocou"])][["noite", "umidade", "tocou"]])
```

```text
        noite  umidade  tocou
51 2026-10-21       66   True
62 2026-11-01       71  False
65 2026-11-04       65   True
73 2026-11-12       60   True
77 2026-11-16       81  False
78 2026-11-17       81  False
```

**Em 16 e 17 de novembro**, a noite foi úmida, e o piano ficou calado. Nesses dias, o mecanismo estava na oficina de Genaro. É a melhor prova de todas: sem a pianola, a tomada liga e não há música.

**Em 1º de novembro**, a umidade chegou a 71%, só em uma leitura, e nada tocou. Os registros não explicam por quê. Talvez a tomada meça um pouco diferente, ou a umidade tenha passado do limite por poucos minutos. São palpites. O honesto é dizer que essa noite fica **em aberto**. Ela não derruba a regra, mas também não deve ser escondida.

**As três noites secas com música** são outra história. A tomada estava desligada. Alguém tocou.

> **As armadilhas:**
> - **Usar a data do calendário, e não a da noite.** A música das 2h cai no dia seguinte e é cruzada com o plantão errado.
> - **Usar a umidade do dia inteiro.** Há tardes úmidas em dias de madrugada seca, e a regra deixa de funcionar.
> - **Tratar a dedução como fato.** Nenhum registro diz que a tomada já ocupada era a da pianola. Tudo aponta para isso, mas só olhar o T confirma.
> - **Parar nos 21 acertos.** "Quase sempre" parece bom, mas as três exceções são metade do mistério.

## Pergunta 2: de onde vem o frio?

```python
temperatura = clima.pivot_table(index="data_hora", columns="sensor", values="temperatura_c")
print(temperatura.loc["2026-10-13 08:00":"2026-10-13 13:00"])
```

```text
sensor               palco  plateia
data_hora                          
2026-10-13 08:00:00   20.5     20.7
2026-10-13 09:00:00   20.1     20.7
2026-10-13 10:00:00   20.9     21.4
2026-10-13 11:00:00   -5.9     21.6
2026-10-13 12:00:00   -5.9     21.7
2026-10-13 13:00:00   -5.7     22.2
```

O palco cai de 20,9 °C para −5,9 °C em **uma hora**, às 11h de 13 de outubro, enquanto a plateia não muda. Foi a hora em que Davi trocou o sensor.

As compras explicam o resto. Os sensores originais, TF-10, enviam a temperatura em **graus Fahrenheit**, e o programa foi comprado para eles: converte tudo para Celsius. O sensor novo, TC-20, **já envia em Celsius**. O programa converte de novo.

A conversão é `(F − 32) × 5 / 9`. Um palco a 21 °C vira (21 − 32) × 5 / 9 = −6,1. Para desfazer, faça a conta ao contrário:

```python
troca = temperatura.index >= "2026-10-13 11:00"
temperatura["palco_real"] = temperatura["palco"]
temperatura.loc[troca, "palco_real"] = temperatura["palco"] * 9 / 5 + 32

diferenca = temperatura["plateia"] - temperatura["palco_real"]
print(diferenca[~troca].agg(["min", "mean", "max"]).round(1))
print(diferenca[troca].agg(["min", "mean", "max"]).round(1))
print(temperatura.loc["2026-10-20 15:00"].round(1))
```

```text
min     0.2
mean    0.4
max     0.6
dtype: float64
min     0.1
mean    0.4
max     0.7
dtype: float64
sensor
palco         -5.5
plateia       22.4
palco_real    22.1
Name: 2026-10-20 15:00:00, dtype: float64
```

Duas provas independentes de que a correção está certa:

- Antes da troca, o palco era, em média, 0,4 °C mais frio que a plateia. Com a correção, continua sendo.
- Em 20 de outubro, às 15h, Davi mediu 22 °C com o termômetro de mão. O programa mostrava −5,5. Corrigido, dá **22,1**.

```python
temperatura["dia"] = temperatura.index.normalize()
temperatura.groupby("dia")[["plateia", "palco", "palco_real"]].mean().plot()
plt.title("Temperatura média por dia")
plt.xlabel("Dia")
plt.ylabel("Graus Celsius")
plt.show()

print(temperatura.loc[troca, "palco_real"].agg(["min", "mean", "max"]).round(1))
```

```text
min     16.7
mean    20.2
max     23.4
Name: palco_real, dtype: float64
```

![Gráfico de linha: o palco despenca em 13 de outubro, mas a temperatura corrigida acompanha a plateia o tempo todo](imagens/pergunta-2.png)

O palco nunca ficou gelado. Desde a troca, a temperatura real ficou perto de 20 °C, sem nada de sobrenatural.

> **E a umidade?** O erro é só na conversão da temperatura. A umidade não é convertida, então a resposta da Pergunta 1 continua valendo.

## Pergunta 3: quem é o vulto?

### As três noites

```python
tres = noites[noites["com_tomada"] & ~noites["umida"] & noites["tocou"]]
print(noturnas[noturnas["noite"].isin(tres["noite"])][["noite", "inicio", "duracao", "volume_db"]])

portas = pd.read_csv("portas.csv")
portas["data_hora"] = pd.to_datetime(portas["data_hora"], format=formato)
hora = portas["data_hora"].dt.hour
de_noite = portas[(portas["porta"] != "rua") & ((hora >= 22) | (hora < 6))].copy()
de_noite["noite"] = (de_noite["data_hora"] - pd.Timedelta(hours=12)).dt.normalize()
de_noite["musica"] = de_noite["noite"].isin(noturnas["noite"])
print(de_noite[["noite", "data_hora", "porta", "musica"]])
```

```text
         noite              inicio         duracao  volume_db
146 2026-10-21 2026-10-21 23:38:00 0 days 00:34:00         52
197 2026-11-04 2026-11-05 00:25:00 0 days 00:41:00         52
222 2026-11-12 2026-11-12 23:52:00 0 days 00:28:00         58
          noite           data_hora   porta  musica
178  2026-09-11 2026-09-11 22:41:00   palco   False
407  2026-09-24 2026-09-24 23:05:00   palco   False
662  2026-10-08 2026-10-08 22:20:00  ateliê   False
663  2026-10-08 2026-10-08 23:10:00  ateliê   False
875  2026-10-21 2026-10-21 23:31:00  ateliê    True
876  2026-10-21 2026-10-22 00:15:00  ateliê    True
900  2026-10-22 2026-10-23 00:40:00   palco   False
1118 2026-11-04 2026-11-05 00:18:00  ateliê    True
1119 2026-11-04 2026-11-05 01:11:00  ateliê    True
1227 2026-11-10 2026-11-11 01:15:00   palco   False
1269 2026-11-12 2026-11-12 23:44:00  ateliê    True
1270 2026-11-12 2026-11-13 00:26:00  ateliê    True
1354 2026-11-17 2026-11-17 23:48:00  ateliê   False
```

Nas 21 noites da pianola, nenhuma das duas portas do palco se abriu entre 22h e 6h: **ninguém entrou**. Nas três noites que sobraram, a do **ateliê** se abriu uma vez antes da música e outra depois.

Mas há seis noites com porta aberta e **sem música**. Alguém ficou até mais tarde, e nada tocou. Uma porta aberta, sozinha, não prova nada. O que chama a atenção nas três noites é o horário: sete ou oito minutos antes da música e de três a seis minutos depois dela.

Duas das músicas começaram antes da meia-noite, quando a tomada nem funciona. Nenhuma tem doze minutos.

### Quem estava com a chave

```python
chaves = pd.read_csv("chaves.csv")
for coluna in ["retirada", "devolucao"]:
    chaves[coluna] = pd.to_datetime(chaves[coluna], format="%d/%m/%Y %H:%M")

print(chaves[chaves["devolucao"].dt.normalize() > chaves["retirada"].dt.normalize()])
```

```text
               retirada           devolucao   chave        nome
87  2026-10-08 09:11:00 2026-10-09 08:47:00  ateliê        íris
113 2026-10-21 09:42:00 2026-10-22 08:39:00  ateliê        Íris
146 2026-11-04 09:25:00 2026-11-05 08:58:00  ateliê       I. M.
159 2026-11-12 09:15:00 2026-11-13 08:52:00  ateliê  iris moura
171 2026-11-17 09:47:00 2026-11-18 08:30:00  ateliê  Íris Moura
```

A chave do ateliê passou a noite fora em cinco ocasiões, e três são as nossas. Os nomes são "Íris", "iris moura" e **"I. M."**.

"I. M." pode ser Íris Moura ou **Irineu Matos**, que assina assim no depósito. Mas, em 4 de novembro, Irineu montava um cenário em outra cidade, onde ficou de 2 a 8. Fora essa linha, o caderno não tem nenhuma chave com o nome dele nesses dias. Resta Íris.

As outras duas noites, 8 de outubro e 17 de novembro, mostram o limite dessa pista. A chave ficou fora e a porta do ateliê até se abriu, mas não houve música. Íris disse que fica até mais tarde quando há figurino para entregar, e os registros combinam com isso. Trabalhar à noite não é tocar piano.

### O que as testemunhas viram

```python
relatos = pd.read_csv("relatos.csv")
relatos["enviado_em"] = pd.to_datetime(relatos["enviado_em"], format=formato)
relatos["noite"] = pd.to_datetime(relatos["noite"], format="%d/%m/%Y")
relatos["de_branco"] = relatos["relato"].str.contains("branco")
relatos["depois_do_jornal"] = relatos["enviado_em"] >= "2026-10-29"

print(relatos.groupby("depois_do_jornal")["de_branco"].agg(["count", "sum"]))
print(relatos[relatos["de_branco"]]["noite"].isin(tres["noite"]).sum())
print(relatos[relatos["noite"].isin(tres["noite"])][["noite", "nome", "relato"]])
```

```text
                  count  sum
depois_do_jornal            
False                 3    0
True                 55   33
0
        noite                nome  \
1  2026-10-21       Raul, taxista   
16 2026-11-04  Norma, da farmácia   

                                                                                                                                                                                                                    relato  
1   Passei pela praça perto da meia-noite. Pela janela do palco, vi uma mulher ao piano. Cabelo preso, óculos na ponta do nariz e uma fita comprida pendurada no pescoço. Parava, voltava e tocava o mesmo pedaço de novo.  
16                                                                                                                                        Desta vez a música era outra, e quem tocava errou, riu e recomeçou. Fantasma ri?
```

- **Antes da reportagem**, chegaram três relatos, e nenhum fala em branco. **Depois**, 33 dos 55 citam a mulher de branco, a expressão do título do jornal.
- **Nenhum** dos 33 é de uma noite em que alguém tocou. Além disso, as visitas terminam às 23h, e a pianola só pode tocar depois da meia-noite.

Não é preciso que alguém tenha mentido. Quem vai ao teatro esperando ver uma mulher de branco no escuro pode achar que viu. Só não dá para saber de onde Lorena tirou a imagem: antes dela, há apenas três relatos.

Os relatos úteis são os outros. Em 21 de outubro, oito dias **antes** da reportagem, Raul viu uma mulher ao piano, de óculos e com "uma fita comprida pendurada no pescoço". Parava, voltava e repetia o mesmo pedaço. Em 4 de novembro, Norma ouviu alguém errar, rir e recomeçar. Uma pianola não erra, não ri e não repete um pedaço. Já uma costureira costuma usar a fita métrica no pescoço.

### As evidências, noite por noite

| Noite | Chave do ateliê | Porta do ateliê | Testemunha |
|---|---|---|---|
| 21/10 | Íris | abriu às 23h31 e à 0h15 | Raul descreve uma mulher com uma fita no pescoço |
| 04/11 | "I. M.", com Irineu fora da cidade | abriu à 0h18 e à 1h11 | Norma ouve alguém errar e rir |
| 12/11 | "iris moura" | abriu às 23h44 e à 0h26 | nenhuma |

Para **21 de outubro**, há duas evidências independentes que apontam para ela: o caderno e o relato de Raul. Para as outras duas noites, só o caderno traz um nome. A porta mostra que alguém entrou, mas não quem. É provável que tenha sido Íris nas três, com confiança **alta** na primeira e **média** nas outras.

## Pergunta 4: o que há contra Benício?

A conta de Otília está certa: 18 das 24 noites. Mas falta outra: **quantas noites ele trabalhou?**

```python
plantoes = pd.read_csv("plantoes.csv")
plantoes["noite"] = pd.to_datetime(plantoes["data"], format="%d/%m/%Y")
plantoes = noites[noites["com_tomada"]].merge(plantoes, on="noite")

plantoes["pianola"] = plantoes["tocou"] & plantoes["umida"]
print(plantoes.groupby("porteiro").agg(
    noites=("tocou", "count"),
    com_musica=("tocou", "sum"),
    proporcao=("tocou", "mean"),
    com_pianola=("pianola", "sum"),
    proporcao_pianola=("pianola", "mean"),
).round(2))
```

```text
          noites  com_musica  proporcao  com_pianola  proporcao_pianola
porteiro                                                               
Benício       39          18       0.46           17               0.44
Tadeu          9           6       0.67            4               0.44
```

Benício trabalhou em 39 das 48 noites, ou seja, quatro em cada cinco. Teve música em **46%** delas. Nas noites de Tadeu, foram **67%**. Se a presença provasse alguma coisa, o suspeito seria o substituto.

Só com as noites da pianola, a proporção é **a mesma** para os dois: 44%. A máquina não quer saber quem está na portaria.

> **Contou 40 plantões em 49 noites?** Você incluiu 22 de novembro, que os registros só cobrem até a meia-noite. A proporção da pianola fica em 42% para Benício e 44% para Tadeu, e a conclusão não muda.

```python
plantoes["musica"] = "sem música"
plantoes.loc[plantoes["tocou"], "musica"] = "com música"
plantoes.pivot_table(index="porteiro", columns="musica", values="umidade", aggfunc="count").plot(
    kind="bar", stacked=True, rot=0)
plt.title("Noites de plantão desde 5 de outubro")
plt.xlabel("")
plt.ylabel("Noites")
plt.show()
```

![Gráfico de barras empilhadas: Benício tem mais noites com música porque tem muito mais plantões](imagens/pergunta-4.png)

E o resto do que se diz dele?

| Contra Benício | O que os dados mostram |
|---|---|
| Estava lá em 18 das 24 noites | Estava lá em quase todas, com ou sem música |
| Podia ter tocado o piano | Nas 21 noites da pianola, nenhuma porta do palco se abriu |
| Ganhava com o fantasma | O piano começou 24 dias antes da reportagem, e as visitas noturnas só vieram depois dela |
| Não quis contar o que sabia | Falou de "coisas bonitas" que não lhe cabia contar, e Tadeu repete o conselho dele: "deixe quem estiver lá em paz" |

**Não resta nada contra ele.** Ele estava de plantão em 12 de novembro, uma das três noites. Pelo que ele e Tadeu disseram, é provável que tenha ouvido a música e preferido guardar um segredo a se defender.

## Pergunta 5: o que dizer ao conselho?

**Dizer:**

- O piano é uma pianola que liga junto com o desumidificador. Basta separar as tomadas.
- O frio é um erro de conversão. É preciso ajustar o programa ou trocar o sensor. Até lá, a temperatura do palco não vale.
- Benício não tem relação com nada disso.
- Em três noites, uma pessoa da equipe usou o piano depois do expediente. Não houve dano.

**Não precisa ser dito:** o nome de Íris. A votação é sobre Benício, e para inocentá-lo basta mostrar a pianola, as portas e os plantões. O nome de Íris não muda a decisão, e a confiança não é a mesma nas três noites. O caminho justo é falar com ela antes.

Descobrir uma coisa não obriga você a anunciá-la. Só não esconda do conselho que há uma parte que você preferiu tratar em particular.

## Conclusão modelo

> **Por que o piano toca:** desde 5 de outubro, a pianola divide a tomada automática com o desumidificador. Ela toca quando a umidade do palco passa de 70%, da meia-noite às 5h. A regra acerta 21 noites com música e 21 sem. Em 16 e 17 de novembro, a noite foi úmida e não houve música, porque o mecanismo estava na oficina.
>
> **O que a explicação não cobre:** 21 de outubro, 4 e 12 de novembro. Eram noites secas, com outra duração e com a porta do ateliê aberta logo antes e logo depois. E 1º de novembro, úmida e calada, que fica sem explicação.
>
> **O frio:** o sensor novo já mede em Celsius, e o programa converte de novo. A temperatura real ficou perto de 20 °C, como na plateia. O termômetro de mão confirma.
>
> **O vulto:** nas três noites, alguém tocou. Provavelmente Íris Moura, pelo caderno de chaves e, em 21 de outubro, também pelo relato de Raul.
>
> **Os relatos:** confio nos que vieram antes da reportagem e nos que trazem detalhes que o jornal não publicou. A mulher de branco só aparece depois do título do jornal.
>
> **Benício:** a pianola tocou em 44% dos plantões dele e em 44% dos de Tadeu. Não há nada contra ele.
>
> **O que corrigi:** juntei três formatos de som, tirei 21 linhas repetidas, pus cada madrugada na noite em que começou e desfiz a conversão da temperatura.
>
> **Confiança:** alta para a pianola, para o frio e para a inocência de Benício. Alta para Íris em 21 de outubro e média nas outras duas noites.
>
> **O que os dados não mostram:** por que ela tocava escondida e o que exatamente Benício sabia. Isso só eles podem contar. Também falta olhar o T, para confirmar que a pianola estava mesmo naquela tomada.

## Epílogo

Na sexta-feira, Otília ouviu tudo sem interromper. No fim, pediu que desligassem o T. O teatro ficou em silêncio pela primeira vez em semanas, e ela disse, olhando para Benício: "Eu fiz a conta certa e a pergunta errada. Peço desculpas."

Íris soube no dia seguinte, em particular, tomando café no ateliê. Ficou um tempo calada, enrolando a fita métrica nos dedos. Contou que tinha largado o piano aos 16 anos para trabalhar e que, numa noite de outubro, ouviu a pianola tocar sozinha uma valsa que ela sabia de cor. Subiu a escada para ver. Dias depois, subiu para tocar.

"Eu escolhia as folgas do Benício, para ninguém pôr a culpa nele", contou. "Na terceira vez, errei o dia. Ele me ouviu até o fim, bateu palmas do corredor, sem abrir a porta, e nunca me disse nada."

A última visita noturna foi em dezembro, com todos os lugares vendidos. As luzes se apagaram, o piano começou, e o público prendeu a respiração. Então acenderam o refletor.

Era Íris, de vestido branco, feito por ela mesma. Errou uma nota no meio, riu e recomeçou.

Na primeira fila, com a portaria nas mãos de Tadeu, Benício foi o primeiro a se levantar.

## O que levar deste caso

- **Um mistério pode ser vários.** Piano, frio e vulto pareciam uma história só porque aconteceram no mesmo lugar.
- **Teste também o silêncio.** Uma boa explicação prevê quando a coisa não acontece. As noites sem música valeram tanto quanto as outras.
- **Olhe para as exceções.** A regra acertava quase tudo. A história mais bonita estava nas três noites em que ela falhava.
- **"Ele estava lá" precisa de um "de quantas?".** Quem trabalha quase todas as noites estará em quase tudo o que acontece à noite.
- **Um número impossível costuma ser um problema de medida.** Antes de explicar o frio, pergunte quem mediu e em que unidade.
- **O que se lê antes muda o que se vê depois.** A data de um relato pode dizer mais que o texto.
- **Nem toda verdade precisa de plateia.** Investigar bem inclui decidir com cuidado a quem contar.
