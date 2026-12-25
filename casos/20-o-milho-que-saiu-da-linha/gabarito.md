# Gabarito do Caso 20

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Este é um caminho possível, e não o único. Os códigos seguem a ordem das perguntas, e cada um usa o que veio antes.

**Resumo:** são três histórias misturadas. **Nove** campos entortaram durante uma tempestade geomagnética real, que atrapalhou o GPS em 10 e 11 de maio de 2024. **Oito** têm o defeito do trator 2, cuja antena voltou torta da oficina, e dois deles estão nos dois grupos. **Um** foi desviado de propósito, para poupar ninhos. Nenhum dos 16 entortou por descuido de Cody.

## Primeiro, conheça os dados

```python
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

banco = sqlite3.connect("caso20.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

faixas = pd.read_sql("SELECT * FROM faixas", banco, parse_dates=["comeco_utc", "fim_utc"])
print("Linhas repetidas:", faixas.duplicated().sum())
faixas = faixas.drop_duplicates()

tortos = pd.read_sql("""
    SELECT c.campo, c.dono, c.desconto_pedido AS desconto,
           ROUND(AVG(ABS(m.desvio_cm)), 1) AS desvio_medio,
           ROUND(AVG(m.desvio_cm), 1) AS com_sinal
    FROM campos AS c
    JOIN medicoes AS m ON m.campo = c.campo
    GROUP BY c.campo
    HAVING AVG(ABS(m.desvio_cm)) > 10
""", banco)
print(len(tortos), "campos tortos,", int(tortos["desconto"].sum()), "dólares")
```

```text
Linhas repetidas: 14
16 campos tortos, 9060 dólares
```

Os números batem com os do guia. Agora, a hora. O trator grava em UTC, e a escala usa a hora de Kearney. O Python sabe a diferença:

```python
print(pd.Timestamp("2024-05-10 20:00", tz="UTC").tz_convert("America/Chicago"))
```

```text
2024-05-10 15:00:00-05:00
```

Kearney segue o horário central dos Estados Unidos, o mesmo de Chicago. Em abril e maio, vale o **horário de verão**, e a diferença é de cinco horas, e não de seis. (O oeste de Nebraska usa outro fuso. Se você pesquisou só o estado, valia conferir a cidade.)

## Pergunta 1: o que entortou os campos?

### Quem plantou, com o quê e quando

```python
faixas["comeco"] = faixas["comeco_utc"] - pd.Timedelta(hours=5)
faixas["fim"] = faixas["fim_utc"] - pd.Timedelta(hours=5)


def turno_de(instante):
    """O dia e o turno a que um instante pertence. A noite passa da meia-noite."""
    desde_as_sete = instante - pd.Timedelta(hours=7)
    turno = ["manhã", "tarde", "noite", None][desde_as_sete.hour // 6]
    return desde_as_sete.strftime("%Y-%m-%d"), turno


escala = pd.read_sql("SELECT * FROM escala", banco)
escala["operador"] = escala["operador"].str.strip().str.title()

campos = faixas.groupby("campo").agg(trator=("trator", "first"), comeco=("comeco", "min"), fim=("fim", "max")).reset_index()
campos["dia"] = [turno_de(c)[0] for c in campos["comeco"]]
campos["turno"] = [turno_de(c)[1] for c in campos["comeco"]]
campos = campos.merge(escala, on=["dia", "turno", "trator"], how="left")
print("Campos sem operador:", campos["operador"].isna().sum())

tortos = tortos.merge(campos, on="campo").sort_values("comeco")
print(tortos[["campo", "trator", "operador", "comeco", "desvio_medio", "com_sinal"]].to_string(index=False))
```

```text
Campos sem operador: 0
campo  trator operador              comeco  desvio_medio  com_sinal
  C23       2   Marcus 2024-05-03 13:10:00          18.0       18.0
  C27       2     Lena 2024-05-04 13:09:00          18.4       18.4
  C04       2     Cody 2024-05-06 13:10:00          18.1       18.1
  C14       2     Lena 2024-05-10 13:09:00          25.9       20.3
  C28       1     Cody 2024-05-10 13:18:00          18.9       -1.2
  C33       3   Marcus 2024-05-10 13:18:00          19.0       -8.8
  C19       3     Cody 2024-05-10 19:15:00          26.0        6.2
  C67       2   Marcus 2024-05-11 07:14:00          28.1        9.2
  C32       1     Cody 2024-05-11 07:15:00          25.7       -5.1
  C12       3     Lena 2024-05-11 07:19:00          25.3       -6.7
  C10       3     Cody 2024-05-11 13:09:00          26.6       -9.4
  C16       1   Marcus 2024-05-11 13:10:00          18.0      -10.2
  C03       2     Lena 2024-05-13 13:13:00          18.2       18.2
  C02       2   Marcus 2024-05-15 13:15:00          18.2       18.2
  C69       1     Cody 2024-05-16 07:20:00          12.0       -2.9
  C63       2     Cody 2024-05-17 07:08:00          17.8       17.8
```

Com a hora certa, **todo** campo encontra o seu operador. Esse é um bom sinal de que a conversão está correta.

### Dois jeitos de sair da linha

Compare o desvio com e sem o sinal. Em alguns campos, os dois números são iguais: a fileira sai sempre para o **mesmo lado**. Em outros, a média com sinal fica bem menor: a fileira **balança**. Um desenho mostra isso melhor:

```python
medicoes = pd.read_sql("SELECT * FROM medicoes", banco)

exemplos = {"C23": "desloca", "C19": "balança", "C69": "desvia em três pontos"}
fig, eixos = plt.subplots(1, 3, figsize=(12, 3.6), sharey=False)
for eixo, (campo, jeito) in zip(eixos, exemplos.items()):
    for faixa, fileira in medicoes[medicoes["campo"] == campo].groupby("faixa"):
        eixo.plot(fileira["ponto_m"], fileira["desvio_cm"], color="steelblue", alpha=0.6)
    eixo.axhline(0, color="black", linewidth=0.8)
    eixo.set_ylim(-220, 220)
    eixo.set_title(f"{campo}: {jeito}")
    eixo.set_xlabel("Metros desde o começo")
eixos[0].set_ylabel("Desvio (cm)")
plt.show()
```

![Três campos: no primeiro, as fileiras são retas, um pouco acima do zero; no segundo, balançam para os dois lados; no terceiro, são retas, menos três curvas grandes](imagens/tres-jeitos.png)

São três desenhos diferentes, e isso já sugere três causas. Para medir cada um, use dois números por faixa: o **lado** (a média com sinal) e o **balanço** (o desvio padrão, que diz quanto os pontos se espalham):

```python
por_faixa = medicoes.groupby(["campo", "faixa"])["desvio_cm"].agg(lado="mean", balanco="std").reset_index()
por_faixa = por_faixa.merge(faixas, on=["campo", "faixa"]).merge(campos[["campo", "operador"]], on="campo")

print("Maior balanço no trator 4, sem GPS:", round(por_faixa.loc[por_faixa["trator"] == 4, "balanco"].max(), 1))
balancam = por_faixa[por_faixa["balanco"] > 12]
print(balancam.groupby(balancam["comeco"].dt.strftime("%Y-%m-%d"))["campo"].agg(["nunique", "size"]))
fim_de_semana = balancam[balancam["comeco"] < "2024-05-12"]
print("Primeira:", fim_de_semana["comeco"].min(), "| última:", fim_de_semana["comeco"].max())
```

```text
Maior balanço no trator 4, sem GPS: 8.3
            nunique  size
comeco                   
2024-05-10        4    31
2024-05-11        6    54
2024-05-16        1     3
Primeira: 2024-05-10 15:12:00 | última: 2024-05-11 17:41:00
```

O limite de 12 fica acima de tudo o que o trator 4 faz no volante. O balanço forte só aparece em dois momentos: **de sexta, 10 de maio, à tarde, até o fim da tarde de sábado**, em nove campos (o de sexta à noite passa da meia-noite e conta nos dois dias), e em três faixas de um campo do dia 16.

### Causa 1: o fim de semana em que tudo balançou

Os quatro quadrados do Caso 19, com o trator no lugar do suspeito:

```python
inicio, final = fim_de_semana["comeco"].min(), fim_de_semana["comeco"].max()
janela = por_faixa[por_faixa["comeco"].between(inicio, final)]
print(janela.groupby(["trator", "piloto"]).agg(faixas=("faixa", "size"), balanco=("balanco", "mean")).round(1))
print(janela[janela["piloto"] == "automático"].groupby("operador").agg(campos=("campo", "nunique"), balanco=("balanco", "mean")).round(1))
```

```text
                   faixas  balanco
trator piloto                     
1      automático      26     29.7
       manual           4      5.6
2      automático      19     30.3
3      automático      43     24.3
4      manual          18      4.8
          campos  balanco
operador                 
Cody           4     27.7
Lena           2     25.9
Marcus         3     27.2
```

- **Os três tratores com GPS** balançaram, com **três operadores** diferentes.
- **O trator 4**, sem GPS, plantou reto nas mesmas horas.
- **Marcus**, no sábado à tarde, desligou o piloto no meio do campo. Da faixa 8 em diante, a fileira volta a ficar reta.
- **Nos três campos de sexta à tarde**, as primeiras faixas saíram retas e as seguintes, tortas. O operador, o trator e o campo eram os mesmos. Só a hora mudou.

O que falhou foi o GPS, em todos os tratores ao mesmo tempo. Uma causa assim não está na cooperativa: é hora de sair dos dados (Pergunta 3).

### Causa 2: o trator que anda de lado

```python
automatico = por_faixa[por_faixa["piloto"] == "automático"].copy()
automatico["depois"] = automatico["comeco"] >= "2024-05-03"
normais = automatico[~automatico["comeco"].between(inicio, final)]
print(normais.groupby(["trator", "depois"])["lado"].agg(["mean", "min", "max", "size"]).round(1))
```

```text
               mean   min   max  size
trator depois                        
1      False   -0.1  -1.2   2.1   108
       True     0.0  -1.8   1.5   146
2      False    0.0  -1.1   1.2    84
       True    18.1  17.0  19.1    77
3      False    0.0  -1.4   1.0    96
       True    -0.0  -1.2   1.5   173
```

O trator 2 andava reto até a noite de 2 de maio. A partir da tarde do dia 3, sai sempre uns **18 centímetros à direita**, com os três operadores. Na manhã do dia 3, ele passou por uma revisão, com lavagem da cabine. Hank, o mecânico, conta que "o que fica em cima da cabine saiu e voltou para o lugar". O guia diz o que fica ali: **a antena do GPS**. Se ela volta fora do lugar, o trator acha que está em um ponto e está em outro, ao lado.

Judy Keller confirma por outro caminho. O trator vai e volta. Como o erro é sempre à direita **dele**, uma volta se afasta da vizinha e a seguinte se aproxima: um vão largo, um estreito, um largo.

São seis campos só com esse defeito, e mais dois do fim de semana. Neles, as faixas plantadas antes de o balanço começar já estavam 18 centímetros fora:

```python
dois = tortos.loc[(tortos["trator"] == 2) & tortos["dia"].isin(["2024-05-10", "2024-05-11"]), "campo"]
print(por_faixa[por_faixa["campo"].isin(dois)].groupby(["campo", por_faixa["balanco"] > 12])["lado"].agg(["mean", "size"]).round(1))
```

```text
               mean  size
campo balanco            
C14   False    18.4     5
      True     21.7     7
C67   True      9.2    12
```

No de sábado, não há faixa tranquila para comparar. A conclusão se apoia no que o trator fez antes e depois daquele dia. Se você pôs esse campo só na tempestade e explicou por quê, também vale: 210 dólares passam da oficina para o fundo.

### O que foi testado e descartado

- **O vento.** Os dias mais ventosos foram 30 de abril, 6 e 15 de maio, e só o trator 2 errou neles. Em 10 e 11 de maio, o vento era fraco.
- **O programa do GPS**, atualizado no trator 3 em 29 de abril. Ele plantou reto por mais de uma semana depois disso.
- **O pneu do trator 1**, trocado em 9 de maio. Na manhã seguinte, o trator plantou reto.
- **A noite.** Houve muitas noites de plantio, e só uma saiu torta.

## Pergunta 2: a conta de Ruth está certa?

Ela usou a hora em que cada campo ficou pronto, "no registro dos tratores", e viu quem trabalhava naquele turno. Refaça a conta como ela fez, **sem** converter a hora:

```python
def nomes_no_turno(instante):
    dia, turno = turno_de(instante)
    return escala.loc[(escala["dia"] == dia) & (escala["turno"] == turno), "operador"].tolist()


fim_utc = faixas.groupby("campo")["fim_utc"].max()
de_ruth = [nomes_no_turno(fim_utc[campo]) for campo in tortos["campo"]]
print("O nome de Cody aparece em", sum("Cody" in nomes for nomes in de_ruth), "| ninguém no turno:", sum(not nomes for nomes in de_ruth))
print("Quem plantou de verdade:", tortos["operador"].value_counts().to_dict())
certos = sum("Cody" in nomes and operador == "Cody" for nomes, operador in zip(de_ruth, tortos["operador"]))
print("Dos campos que Ruth deu a Cody, eram mesmo dele:", certos)
```

```text
O nome de Cody aparece em 10 | ninguém no turno: 4
Quem plantou de verdade: {'Cody': 7, 'Marcus': 5, 'Lena': 4}
Dos campos que Ruth deu a Cody, eram mesmo dele: 2
```

O número dela se repete: 10. Mas há dois erros. A hora estava em UTC, cinco horas adiantada, e isso empurrou cada campo para o turno **seguinte**. E ela contou quem trabalhava no turno, sem olhar o trator. Cody quase sempre faz a noite, e por isso herdou os campos da tarde. Os campos "sem ninguém", que ela estranhou, eram o aviso de que a hora estava errada.

Na verdade, Cody plantou **sete** dos 16, e só dois deles estavam na lista de Ruth. Ainda é mais do que os outros. O que isso prova? Compare os dias comuns:

```python
campos["torto"] = campos["campo"].isin(tortos["campo"])
sexta_e_sabado = campos["dia"].isin(["2024-05-10", "2024-05-11"])
antena = (campos["trator"] == 2) & (campos["comeco"] >= "2024-05-03")
print(campos[~sexta_e_sabado & ~antena].groupby("operador")["torto"].agg(["size", "sum"]))
print(campos[sexta_e_sabado].groupby("operador").size())
```

```text
          size  sum
operador           
Cody        16    1
Earl         5    0
Lena        16    0
Marcus      16    0
operador
Cody      4
Earl      2
Lena      3
Marcus    4
dtype: int64
```

Fora do fim de semana e do trator 2, Cody plantou 16 campos, e só **um** saiu torto: o dos Miller. Ele aparece mais porque trabalhou **quatro turnos** naquele fim de semana.

**E a pausa para fotografar o céu?** O registro confirma os 35 minutos. Mas o campo já balançava **antes** dela:

```python
noite = por_faixa[por_faixa["comeco"].between("2024-05-10 19:00", "2024-05-11 01:00")]
print(noite[["faixa", "comeco", "fim", "balanco"]].round(1).to_string(index=False))
```

```text
 faixa              comeco                 fim  balanco
     1 2024-05-10 19:15:00 2024-05-10 19:40:00     37.0
     2 2024-05-10 19:41:00 2024-05-10 20:04:00     23.6
     3 2024-05-10 20:05:00 2024-05-10 20:29:00     23.8
     4 2024-05-10 20:30:00 2024-05-10 20:55:00     29.4
     5 2024-05-10 20:56:00 2024-05-10 21:20:00     24.3
     6 2024-05-10 21:21:00 2024-05-10 21:45:00     29.7
     7 2024-05-10 22:21:00 2024-05-10 22:44:00     32.9
     8 2024-05-10 22:45:00 2024-05-10 23:09:00     31.6
     9 2024-05-10 23:10:00 2024-05-10 23:35:00     25.6
    10 2024-05-10 23:36:00 2024-05-11 00:01:00     22.8
    11 2024-05-11 00:02:00 2024-05-11 00:26:00     25.7
    12 2024-05-11 00:27:00 2024-05-11 00:50:00     26.7
```

## Pergunta 3: o que aconteceu fora da cooperativa?

As pistas: GPS ruim em todos os tratores, 10 e 11 de maio de 2024, Nebraska e um céu cor-de-rosa. Uma busca como `tractors GPS Nebraska May 10 2024` leva à **tempestade geomagnética** de maio de 2024, a mais forte em cerca de 20 anos. Uma erupção no Sol lança partículas que agitam o campo magnético e a alta atmosfera da Terra, por onde passam os sinais dos satélites.

| O que você precisa confirmar | Fonte (em inglês) |
|---|---|
| A tempestade chegou ao nível máximo, G5, em 10 de maio, às 18h54 de Nova York, ou **17h54 em Kearney** | [NOAA](https://www.spaceweather.gov/news/g5-conditions-observed), agência do governo dos Estados Unidos |
| Tratores perderam o GPS e pararam, inclusive em Nebraska | [404 Media](https://www.404media.co/solar-storm-knocks-out-tractor-gps-systems-during-peak-planting-season) |
| Sem o GPS firme, os tratores davam guinadas, como se estivessem possuídos, e muitos operadores pegaram o volante ou pararam | [Space.com](https://www.space.com/the-universe/sun/wonky-row-crops-and-possessed-tractors-the-surprising-impact-of-solar-storms-on-modern-farming) |
| A aurora foi vista em Nebraska na noite de sexta | [News Channel Nebraska](https://northeast.newschannelnebraska.com/story/50773479/northern-lights-shine-throughout-nebraska-on-friday-night-chance-on-saturday) |

O céu de Cody era uma **aurora**. A foto que parecia prova de descuido era, na verdade, uma pista da causa.

### A medição oficial

O **índice Kp**, do centro de pesquisa alemão GFZ, mede a agitação magnética do planeta, de 0 a 9, a cada três horas, em UTC. O arquivo tem todos os anos desde 1932:

```python
KP = "https://kp.gfz.de/app/files/Kp_ap_since_1932.txt"
nomes = ["ano", "mes", "dia", "hora", "meio", "dias", "dias_meio", "kp", "ap", "definitivo"]
kp = pd.read_csv(KP, sep=r"\s+", comment="#", names=nomes)
kp = kp[(kp["ano"] == 2024) & kp["mes"].isin([4, 5])]
kp["bloco"] = pd.to_datetime(dict(year=kp["ano"], month=kp["mes"], day=kp["dia"], hour=kp["hora"].astype(int)))

com_kp = por_faixa.copy()
com_kp["bloco"] = com_kp["comeco_utc"].dt.floor("3h")
com_kp = com_kp.merge(kp[["bloco", "kp"]], on="bloco")
com_kp = com_kp[(com_kp["piloto"] == "automático")]
com_kp["nivel"] = pd.cut(com_kp["kp"], [-1, 5, 8, 9], labels=["até 5", "de 5 a 8", "acima de 8"])
print(com_kp.groupby("nivel", observed=True)["balanco"].agg(["size", "mean", "max"]).round(1))
```

```text
            size  mean   max
nivel                       
até 5        649   1.5   2.7
de 5 a 8      39  13.8  41.7
acima de 8    84  22.7  51.1
```

`pd.cut` separa os valores em níveis. Você também podia filtrar um de cada vez. (Se o site não abrir, o `medicao-reserva.csv` traz o mesmo índice, com ponto e vírgula.)

Acima de 8, quase tudo balança. Até 5, nada. No meio, há de tudo, e vale olhar de perto:

```python
meio = com_kp[com_kp["kp"].between(5, 8)]
print(meio.groupby([meio["comeco"].dt.strftime("%Y-%m-%d"), "kp"])["balanco"].agg(["size", "mean"]).round(1))
```

```text
                  size  mean
comeco     kp               
2024-05-10 7.667    10   1.6
2024-05-11 7.667    19  26.5
2024-05-17 5.333    10   1.7
```

Na manhã do dia 10, o índice já estava em 7,7, e os tratores plantaram reto. No sábado, com o mesmo valor, eles balançaram. **O que a medição mostra:** houve uma agitação enorme, bem naquele fim de semana. **O que ela não mostra:** a hora em que o GPS falhou em Kearney. O Kp é um número só para o planeta inteiro, e cada lugar sente a tempestade em um momento. Quem dá a hora local são as próprias faixas.

Isso combina com outro relato: uma empresa de GPS agrícola de Iowa, o estado vizinho, disse que os telefonemas dos clientes se concentraram entre 15h e 19h daquela sexta, segundo o jornal Iowa Capital Dispatch. Aqui, o balanço começa pouco depois das 15h.

## Pergunta 4: o campo de que Cody não quer falar

```python
miller = tortos.loc[tortos["dono"] == "Miller", "campo"].iloc[0]
print(campos.loc[campos["campo"] == miller, ["campo", "trator", "operador", "comeco"]].to_string(index=False))
do_miller = por_faixa[por_faixa["campo"] == miller].copy()
do_miller["minutos"] = (do_miller["fim"] - do_miller["comeco"]).dt.total_seconds() / 60
print(do_miller[["faixa", "piloto", "minutos", "balanco"]].round(1).to_string(index=False))
print(medicoes[(medicoes["campo"] == miller) & (medicoes["desvio_cm"].abs() > 50)].to_string(index=False))
```

```text
campo  trator operador              comeco
  C69       1     Cody 2024-05-16 07:20:00
 faixa     piloto  minutos  balanco
     1 automático     24.0      1.2
     2 automático     24.0      1.3
     3 automático     25.0      1.6
     4     manual     30.0     71.6
     5     manual     30.0     63.0
     6 automático     24.0      2.0
     7 automático     25.0      1.5
     8 automático     23.0      1.4
     9     manual     30.0     73.9
    10 automático     23.0      1.4
    11 automático     25.0      1.3
    12 automático     25.0      1.8
campo  faixa  ponto_m  desvio_cm
  C69      4      100     -105.9
  C69      4      150     -189.8
  C69      4      200     -105.0
  C69      5      250      -94.1
  C69      5      300     -169.9
  C69      5      350      -91.8
  C69      9      150      109.0
  C69      9      200      198.5
  C69      9      250      107.9
```

O campo dos Miller foi plantado no dia 16, bem depois da tempestade, com o trator 1, que não tem defeito. Nove faixas são perfeitas. Nas outras três, Cody **pegou o volante**, andou mais devagar e fez uma curva de até dois metros em volta de **um ponto**. Quem se distrai não erra assim, três vezes, e volta para a linha.

Nora, de 10 anos, conta o resto sem saber: em maio, um *killdeer* se arrastava ali, fingindo uma asa quebrada. O killdeer é uma ave parente do quero-quero, que faz ninho **no chão**, até em campo arado. Quando alguém chega perto, ele [finge que está ferido](https://www.audubon.org/birds/killdeer) para levar o perigo para longe dos ovos. Costuma pôr quatro, e eles levam de 24 a 28 dias para abrir. Três desvios, onze filhotes em junho: a conta combina.

**As duas evidências independentes:** o trator, que registrou o volante e a demora, e Nora, que viu a ave. O drone confirma o formato das curvas. **O que falta:** ninguém viu Cody desviar, e só ele pode dizer por quê. A confiança é alta, mas a conversa com ele vem antes da reunião.

## Pergunta 5: quem paga?

```python
def causa(linha):
    no_fim_de_semana = linha["dia"] in ("2024-05-10", "2024-05-11")
    if linha["dono"] == "Miller":
        return "ninhos"
    if linha["trator"] == 2:
        return "antena e tempestade" if no_fim_de_semana else "antena"
    return "tempestade"


tortos["causa"] = tortos.apply(causa, axis=1)
resumo = tortos.groupby("causa")["desconto"].agg(["size", "sum"]).astype(int)
print(resumo)

metade = resumo.loc["antena e tempestade", "sum"] / 2
print("Fundo de emergência:", resumo.loc["tempestade", "sum"] + metade)
print("Oficina:", resumo.loc["antena", "sum"] + metade)
print("A decidir:", resumo.loc["ninhos", "sum"], "| Total:", resumo["sum"].sum())
```

```text
                     size   sum
causa                          
antena                  6  3780
antena e tempestade     2  1120
ninhos                  1   520
tempestade              7  3640
Fundo de emergência: 4200.0
Oficina: 4340.0
A decidir: 520 | Total: 9060
```

| Quem | Quanto | Por quê |
|---|---|---|
| Fundo de emergência | 4.200 dólares | Ninguém na equipe tinha como evitar a tempestade |
| Oficina | 4.340 dólares | A antena saiu do lugar na revisão, dentro da garantia de 90 dias |
| A decidir pela gerência | 520 dólares | O campo dos Miller: não foi erro, mas Cody não avisou |
| Bônus de Cody | 0 | Nenhum campo saiu torto por descuido dele |

Oito campos têm o defeito da antena. Dois estão nos dois grupos, e cada causa paga metade.

> **Seja justo com todos.** Hank disse que os tratores saíram "andando em linha reta", e é verdade: reta, e ao lado. Ele não mentiu, só não conferiu o lugar da linha. E Cody **devia** ter avisado sobre os ninhos. Proteger a ave foi bom. Calar deixou a conta para os outros explicarem.

### O que vai para a parede, e o que não vai

- **Vai:** a tempestade, a antena, o valor de cada parte e a fonte externa. O campo dos Miller aparece só como "em conversa com o dono".
- **Não vai:** a primeira conta de Ruth, os ninhos, o silêncio de Cody nem o nome do mecânico.
- **Antes, em particular:** com Cody, sobre os ninhos. Com os Miller, que talvez nem queiram o desconto. Com a oficina, que deve ouvir da cooperativa, e não de um telão, que a antena está torta.

![Modelo de painel: título com a descoberta, um gráfico com o desvio de cada campo pela data de plantio, colorido por causa, barras com o valor de cada causa e a fonte](imagens/painel-modelo.png)

### Confira o seu painel

- [ ] O título diz o que você descobriu.
- [ ] As partes somam 9.060 dólares.
- [ ] Os dois campos com duas causas não foram contados duas vezes.
- [ ] A fonte externa aparece.
- [ ] Nenhuma pessoa é exposta sem necessidade, nem por uma cor ou uma legenda.
- [ ] Alguém de fora entendeu a mensagem em um minuto.

## Conclusão modelo

> **As causas:** tempestade geomagnética, sete campos; antena do trator 2, seis; as duas juntas, dois; desvio de ninhos, um. São 16.
>
> **Como separei:** pelo formato. A antena desloca para o mesmo lado, a tempestade balança e o ninho faz uma curva em um ponto só.
>
> **A conta de Ruth:** usou a hora universal como se fosse a local e não olhou o trator. São sete campos de Cody, e não 10.
>
> **O que aconteceu fora:** a tempestade de 10 e 11 de maio de 2024 (NOAA e 404 Media).
>
> **A medição oficial:** o índice Kp chegou a 9, o máximo. Ele não mostra a hora da falha em Kearney.
>
> **O campo dos Miller:** três desvios no volante, confirmados pelo trator, e uma ave fingindo de ferida, contada por Nora.
>
> **O que descartei:** vento, programa do trator 3, pneu do trator 1 e plantio à noite.
>
> **Quem paga:** fundo, 4.200; oficina, 4.340; a decidir, 520. Total: 9.060 dólares.
>
> **O que corrigi:** 14 linhas repetidas, os nomes da escala e o fuso. Depois disso, todo campo achou o seu operador.
>
> **Minha confiança:** alta para a tempestade e para a antena. Alta para o desvio, e média para o motivo, até Cody falar.
>
> **O que os dados não mostram:** quanto milho cada campo perdeu de verdade.
>
> **O que mudar:** conferir a antena depois de cada revisão, acompanhar os avisos de tempestade solar e ter um jeito simples de avisar sobre desvios.

## O que é real e o que foi inventado

| Real | Inventado |
|---|---|
| Kearney, a tempestade, a aurora em Nebraska e a falha do GPS em tratores | A cooperativa, as pessoas, os campos e o contrato |
| O índice Kp, do [GFZ](https://kp.gfz.de/) (licença CC BY 4.0) | O tamanho dos desvios e a hora exata em que o GPS falhou e voltou |
| O comportamento do killdeer | O campo dos Miller, os ninhos e os onze filhotes |

Na vida real, muitos agricultores pararam o plantio ao ver o GPS falhar, e o efeito variou de um lugar para outro.

As fontes foram conferidas em dezembro de 2026. Se algum endereço mudar, pesquise pelo nome da instituição e pela data.

## Epílogo

Cody falou na quarta-feira, no galpão, depois que Ruth fechou a porta. Eram três ninhos. Ele tinha descido do trator para ter certeza. "Achei que, se eu contasse, alguém ia passar por cima", disse. "Ou rir."

Ruth não riu. Abriu o contrato, riscou "avisar a gerência" e escreveu, por cima, "avisar a gerência, **que não vai rir**".

Na quinta, os donos viram o painel em silêncio. A oficina já tinha prometido pagar a parte dela e recolocar a antena, desta vez com uma trena. Quando chegou a vez dos Miller, o pai de Nora pediu a palavra e retirou o pedido de desconto. Nora pediu a palavra logo depois, para informar os nomes dos onze filhotes.

A foto que Cody tirou naquela sexta virou a capa do calendário da cooperativa: o trator parado, o céu cor-de-rosa e, se você olhar bem, uma fileira de milho que sai um pouco da linha. O mês de maio ficou com os filhotes.

## O que levar deste caso

- **O mesmo sintoma pode ter causas diferentes.** "Torto" era uma palavra só para três histórias.
- **Olhe o formato, e não só o tamanho.** Deslocar, balançar e desviar têm médias parecidas.
- **Confira o fuso antes de acusar alguém.** Cinco horas trocaram o nome do culpado.
- **O que não encaixa é um aviso.** Os campos "sem ninguém" mostravam o erro da conta.
- **Quem aparece mais pode só ter trabalhado mais.**
- **Uma medição oficial confirma o acontecimento, e não o seu caso.** Junte as duas pontas.
- **O silêncio não é confissão.** Às vezes, é alguém protegendo um ninho.

Esta foi a última prova desta fase. Você chegou até aqui juntando tabelas, limpando registros, desenhando gráficos e saindo dos dados quando eles acabaram. É assim que se investiga.
