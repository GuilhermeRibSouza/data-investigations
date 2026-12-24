# Gabarito do Caso 09

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

Os códigos abaixo são um caminho possível. Se o seu chega às mesmas respostas, também está certo. Rode-os na ordem, porque cada missão usa o que veio antes.

## Missão 1: conheça os arquivos

```python
import matplotlib.pyplot as plt
import pandas as pd

papel = pd.read_csv("votos_papel.csv")
tablet = pd.read_csv("votos_tablet.csv")
inscricoes = pd.read_csv("inscricoes.csv")
resultado = pd.read_csv("resultado.csv")
anotacoes = pd.read_csv("anotacoes.csv")
depoimentos = pd.read_csv("depoimentos.csv")

print(papel.shape, tablet.shape)
print(papel.head(3))
print(tablet.head(3))
```

```text
(385, 3) (507, 3)
     cedula         data_hora               torta
0  SAB-0275  10/10/2026 15:27              Cereja
1  DOM-0061  10/11/2026 10:46   Banana com canela
2  DOM-0130  10/11/2026 11:48  LIMÃO COM MERENGUE
     codigo        enviado_em                   voto
0  SEX-0001  09/10/2026 10:00  PÊSSEGO DA BIBLIOTECA
1  SEX-0008  09/10/2026 10:10               Noz-pecã
2  SEX-0009  09/10/2026 10:12        Maçã com canela
```

São 385 fichas de papel e 507 envios do tablet. As colunas guardam a mesma coisa, mas com **nomes diferentes**. Os nomes das tortas mudam em maiúsculas, espaços e acentos. E a primeira cédula do tablet é de sexta, 9 de outubro, com a data escrita como `09/10`.

| Fato | Acusação ou opinião |
|---|---|
| Há votos com data de novembro (Frank) | Alguém os acrescentou depois (Frank) |
| Walter e Dorothy são amigos há 30 anos | Por isso, ele a favoreceu (Frank) |
| Walter não juntou nomes parecidos | |

## Missão 2: os votos de novembro

Leia tudo com o mês na frente, como Frank fez:

```python
for tabela, coluna in [(papel, "data_hora"), (tablet, "enviado_em")]:
    como_frank = pd.to_datetime(tabela[coluna], format="%m/%d/%Y %H:%M")
    print(como_frank.dt.date.value_counts().sort_index())
```

```text
data_hora
2026-10-09    120
2026-10-10    112
2026-10-11    153
Name: count, dtype: int64
enviado_em
2026-09-10    126
2026-10-10    212
2026-11-10    169
Name: count, dtype: int64
```

O papel está certo. No tablet, há 169 votos de novembro, mas também 126 **de setembro**, antes de a feira existir. Frank só viu metade do problema.

E o dia é sempre **10**: 10 de setembro, 10 de outubro, 10 de novembro. Esse 10 não é o dia, é o mês. O tablet escreve **o dia na frente**: 09/10, 10/10 e 11/10.

```python
papel["momento"] = pd.to_datetime(papel["data_hora"], format="%m/%d/%Y %H:%M")
tablet["momento"] = pd.to_datetime(tablet["enviado_em"], format="%d/%m/%Y %H:%M")
```

Falta provar. O código da cédula traz o dia da entrega e não depende do relógio do tablet:

```python
tablet["dia_do_codigo"] = tablet["codigo"].str[:3]
tablet["dia"] = tablet["momento"].dt.day
print(tablet.groupby(["dia_do_codigo", "dia"]).size())

print(tablet["momento"].dt.hour.min(), tablet["momento"].dt.hour.max())
```

```text
dia_do_codigo  dia
DOM            11     169
SAB            10     212
SEX            9      126
dtype: int64
10 16
```

Com o formato certo, os 507 envios combinam com o código, sem exceção. Os 169 "de novembro" são todos de cédulas de domingo, 11 de outubro. E todos os envios são da hora das 10h à das 16h, com a votação aberta. **Nenhum voto foi acrescentado depois.**

## Missão 3: refaça a conta de Walter

```python
papel["origem"] = "papel"
tablet["origem"] = "tablet"
tablet = tablet.rename(columns={"codigo": "cedula", "voto": "torta"})

colunas = ["cedula", "momento", "origem", "torta"]
votos = pd.concat([papel[colunas], tablet[colunas]], ignore_index=True)

votos["nome"] = (votos["torta"].str.strip().str.lower()
                 .str.replace(r"\s+", " ", regex=True))

print(len(papel), len(tablet), len(votos))
print(votos["torta"].nunique(), votos["nome"].nunique())
print(votos["nome"].value_counts().head(5))
```

```text
385 507 892
126 28
nome
maçã com canela            133
noz-pecã                   129
abóbora com especiarias     78
limão com merengue          71
banana com canela           70
Name: count, dtype: int64
```

Os cinco números são iguais aos de `resultado.csv`. **Walter fez a conta que disse que fez.** Uma limpeza simples já reduziu 126 formas de escrever para 28, mas ainda sobram 28 nomes para dez tortas.

## Missão 4: um código, um voto

```python
votos = votos.sort_values("momento")
votos["repetido"] = votos.duplicated(subset="cedula")
print(votos["repetido"].sum())

votos["periodo"] = votos["momento"].dt.strftime("%d/%m %Hh")
print(votos[votos["repetido"]].groupby(["origem", "periodo"]).size())
```

```text
58
origem  periodo  
papel   10/10 12h     1
        10/10 15h     1
        11/10 14h     1
        11/10 15h     1
tablet  09/10 11h     1
        09/10 12h     1
        10/10 14h    28
        10/10 15h    23
        10/10 16h     1
dtype: int64
```

São 58 votos repetidos, e 52 deles foram enviados pelo tablet no sábado, das 14h às 16h. Helena anotou o motivo: a internet estava lenta, e as pessoas apertavam "Enviar" de novo. Os outros seis são de visitantes que votaram **no tablet e no papel**.

```python
validos = votos[~votos["repetido"]]
print(validos["nome"].value_counts().head(3))
```

```text
nome
noz-pecã                   116
maçã com canela            113
abóbora com especiarias     74
Name: count, dtype: int64
```

Se este fosse o único problema, **Frank** venceria por três votos.

> **As armadilhas:**
> - **Procurar linhas idênticas.** O segundo envio costuma ter um ou dois minutos de diferença. Só nove das 58 repetições têm código, horário e nome iguais.
> - **Procurar voto e horário iguais, sem olhar o código.** Isso marca 32 linhas, e 23 delas são de pessoas diferentes que votaram na mesma torta no mesmo minuto.
> - **Esquecer de ordenar.** Sem isso, o voto em papel fica na frente do voto no tablet, e quatro códigos contam o segundo voto em vez do primeiro.

## Missão 5: quem é quem

```python
votos["nome_limpo"] = votos["nome"].str.replace(r"^torta de ", "", regex=True)
inscricoes["nome_limpo"] = inscricoes["torta"].str.lower()

conferencia = votos.merge(inscricoes[["nome_limpo", "numero"]], on="nome_limpo",
                          how="left", indicator=True)
sem_par = conferencia[conferencia["_merge"] == "left_only"]
print(sem_par["nome_limpo"].value_counts())
```

```text
nome_limpo
pêssego da biblioteca      47
torta da ruth              35
maca com canela             6
pêssego                     5
maca com caramelo           5
pessego com gengibre        5
abobora com especiarias     5
limao com merengue          4
noz pecã                    4
pessego da biblioteca       3
Name: count, dtype: int64
```

São dez nomes sem par:

| Escrito no voto | Torta | Evidência |
|---|---|---|
| `maca com canela`, `maca com caramelo`, `pessego com gengibre`, `abobora com especiarias`, `limao com merengue` | a mesma, com acento | Só faltam os acentos |
| `noz pecã` | noz-pecã | Só falta o hífen |
| `pêssego da biblioteca`, `pessego da biblioteca` | pêssego com gengibre | Helena escreveu essa placa para a torta número 3, que chegou sem nenhuma |
| `torta da ruth` | pêssego com gengibre | A bibliotecária mandava quem perguntava pela torta da Ruth para a mesa número 3. Ruth Ellison é a única Ruth inscrita |
| `pêssego` | **não dá para saber** | Havia duas tortas de pêssego. Nem June sabe dizer |

```python
nomes_iguais = {
    "maca com canela": "maçã com canela",
    "maca com caramelo": "maçã com caramelo",
    "pessego com gengibre": "pêssego com gengibre",
    "abobora com especiarias": "abóbora com especiarias",
    "limao com merengue": "limão com merengue",
    "noz pecã": "noz-pecã",
    "pêssego da biblioteca": "pêssego com gengibre",
    "pessego da biblioteca": "pêssego com gengibre",
    "torta da ruth": "pêssego com gengibre",
}
votos["torta_certa"] = votos["nome_limpo"].replace(nomes_iguais)
print(votos["torta_certa"].nunique())
```

```text
11
```

Onze nomes: as dez tortas e o `pêssego` sem dona.

> **Limpar demais também é errar.** Quem junta tudo o que tem "pêssego" soma os votos de Ruth e de June, e ainda perde os 35 de "torta da Ruth", que não citam a fruta. Quem junta tudo o que tem "maçã" mistura Dorothy **Hayes**, da canela, com Dorothea **Hays**, do caramelo.

## Missão 6: o resultado

```python
validos = votos[~votos["repetido"]]
tortas = inscricoes.rename(columns={"nome_limpo": "torta_certa"})
final = validos.merge(tortas[["torta_certa", "concorrente"]], on="torta_certa", how="left")

print(len(validos), len(final))
print(final["concorrente"].value_counts(dropna=False))
```

```text
834 834
concorrente
Ruth Ellison     131
Dorothy Hayes    124
Frank Cole       123
Sam Porter        83
Lucille Grant     74
Beatriz Lima      71
Henry Wu          66
Dorothea Hays     57
Nora Fields       52
June Ellis        48
NaN                5
Name: count, dtype: int64
```

**Ruth Ellison venceu, com 131 votos.** Dorothy teve 124, e Frank, 123. Os cinco sem concorrente são os de `pêssego`. Ela nem aparecia entre as cinco primeiras do resultado oficial.

```python
final["escrita"] = "outro nome"
final.loc[final["nome"] == final["torta_certa"], "escrita"] = "nome da inscrição"

partes = final.pivot_table(index="concorrente", columns="escrita", values="cedula",
                           aggfunc="count", fill_value=0)
partes["total"] = partes["nome da inscrição"] + partes["outro nome"]
partes = partes.sort_values("total", ascending=False)
print(partes.head(3))

partes[["nome da inscrição", "outro nome"]].plot(kind="bar", stacked=True)
plt.title("Votos válidos de cada concorrente")
plt.xlabel("")
plt.ylabel("Votos")
plt.show()
```

```text
escrita        nome da inscrição  outro nome  total
concorrente                                        
Ruth Ellison                  43          88    131
Dorothy Hayes                113          11    124
Frank Cole                   116           7    123
```

![Gráfico de barras empilhadas: Ruth tem o maior total, e dois terços dos votos dela usam outro nome](imagens/missao-6.png)

Todos os concorrentes têm alguns votos com outro nome. Em Ruth, eles são **dois em cada três**: 88 de 131. A torta dela foi conhecida por três nomes: 47 votos para "pêssego com gengibre", 49 para "pêssego da biblioteca" e 35 para "torta da Ruth".

## Missão 7: e se parássemos antes?

```python
def contar(tabela, coluna):
    contagem = tabela[coluna].value_counts()
    return contagem[["maçã com canela", "noz-pecã", "pêssego com gengibre"]]

cenarios = pd.DataFrame({
    "resultado oficial": contar(votos, "nome"),
    "só sem repetidos": contar(validos, "nome"),
    "só nomes juntos": contar(votos, "torta_certa"),
    "as duas correções": contar(validos, "torta_certa"),
})
print(cenarios.T)
```

```text
                   maçã com canela  noz-pecã  pêssego com gengibre
resultado oficial              133       129                    46
só sem repetidos               113       116                    43
só nomes juntos                145       136                   136
as duas correções              124       123                   131
```

| Situação | Quem venceria |
|---|---|
| Resultado oficial | Dorothy |
| Só sem repetidos | Frank |
| Só nomes juntos | Dorothy |
| As duas correções | **Ruth** |

**Uma correção pela metade pode ser tão errada quanto nenhuma.** Quem parasse na primeira que lhe agrada poderia "provar" a vitória de Dorothy ou a de Frank.

E se o conselho jogasse fora os votos de novembro?

```python
de_domingo = (votos["origem"] == "tablet") & (votos["momento"] >= "2026-10-11")
print(de_domingo.sum())
print(contar(votos[~de_domingo], "nome"))
```

```text
169
nome
maçã com canela         113
noz-pecã                102
pêssego com gengibre     40
Name: count, dtype: int64
```

Com a conta de Walter, Dorothy continuaria na frente, e 169 envios verdadeiros de domingo iriam para o lixo. Pior: os "de setembro", com o mesmo problema, continuariam lá.

E com as duas correções?

```python
restantes = votos[~de_domingo]
print(contar(restantes[~restantes.duplicated(subset="cedula")], "torta_certa"))
```

```text
torta_certa
maçã com canela         105
noz-pecã                 96
pêssego com gengibre    105
Name: count, dtype: int64
```

**Empate** entre Ruth e Dorothy, com 105 votos cada. Jogar votos fora apagaria a vitória de Ruth.

> **A ordem muda o resultado.** Quem tira os repetidos primeiro e descarta novembro depois encontra 105 a 104 para Ruth. A diferença vem de quem votou no tablet e depois no papel, no domingo. Se o voto do tablet é descartado antes, o segundo voto passa a valer, contra a regra da feira.

## Missão 8: o veredito

### Walter trapaceou?

As repetições tiraram 21 votos de Dorothy, mais do que de qualquer outra. Parece suspeito. Mas compare a **proporção**, só no período de internet lenta:

```python
lentidao = votos[(votos["origem"] == "tablet")
                 & (votos["momento"] >= "2026-10-10 14:00")
                 & (votos["momento"] <= "2026-10-10 16:00")]

taxa = lentidao.groupby("torta_certa").agg(envios=("repetido", "count"), repetidos=("repetido", "sum"))
taxa["eleitores"] = taxa["envios"] - taxa["repetidos"]
taxa["porcentagem"] = (100 * taxa["repetidos"] / taxa["eleitores"]).round()
print(taxa.sort_values("eleitores", ascending=False))
```

```text
                         envios  repetidos  eleitores  porcentagem
torta_certa                                                       
maçã com canela              51         19         32         59.0
noz-pecã                     29         11         18         61.0
pêssego com gengibre         13          5          8         62.0
abóbora com especiarias      10          4          6         67.0
limão com merengue            8          3          5         60.0
banana com canela             7          3          4         75.0
maçã com caramelo             6          2          4         50.0
cereja                        6          2          4         50.0
mirtilo                       4          1          3         33.0
pêssego com creme             5          2          3         67.0
```

De cada cem eleitores de Dorothy naquelas duas horas, 59 repetiram o envio. De Frank, 61. De Ruth, 62. Nas outras, os números variam mais porque são poucos eleitores. **O erro atingiu todos do mesmo jeito.** Dorothy teve mais repetições porque teve mais eleitores naquela hora: foi quando o coral dela chegou.

> **Achou 18 repetições de Dorothy, e não 19?** Uma delas chegou exatamente às 16h00. Se o seu filtro para antes disso, a proporção é de 56%, e a conclusão é a mesma.

Essa é a prova principal. Outros fatos a apoiam:

- A conta que Walter publicou é exatamente a que descreveu.
- Os códigos e os horários dos 507 envios combinam com a votação.
- Das 14h05 às 16h, ele estava **no palco**, segundo Helena. Isso cobre a hora dos envios, mas não o que veio depois, quando ele ficou sozinho com os arquivos. Por isso, o álibi não basta.

Nada nos dados indica trapaça. Mas Walter errou em dois pontos: não aplicou a regra do código e só contou que havia nomes parecidos quando já havia briga.

### O resultado é firme?

Ruth tem sete votos a mais que Dorothy. Só cinco ficaram sem dona, e eles são de uma torta de pêssego: ou de Ruth, ou de June, que tem 48. **Nenhuma divisão muda a vencedora.**

E se a junção de um dos nomes estivesse errada? Sem os 35 votos de "torta da Ruth", ela teria 96. Sem os 49 "da biblioteca", 82. Nos dois casos, perderia. Por isso, essas duas junções precisam de prova, e não de palpite. As duas têm: a anotação de Helena, escrita na sexta, antes do primeiro voto, e o depoimento da bibliotecária.

## Conclusão modelo

> **Os votos de novembro:** são de domingo, 11 de outubro. O tablet escrevia o dia antes do mês. A prova é o código das cédulas, que combina com a data certa nos 507 envios.
>
> **Quem ganhou:** Ruth Ellison, com 131 votos. Dorothy teve 124, e Frank, 123.
>
> **O que cada correção mudou:** tirar os 58 votos repetidos poria Frank na frente. Juntar os nomes manteria Dorothy. Só as duas juntas dão o resultado certo.
>
> **Nomes juntados:** os que diferem só por acento, hífen ou pelo começo "torta de". "Pêssego da biblioteca", pela placa que Helena fez. "Torta da Ruth", pelo depoimento da bibliotecária e pela lista de inscrições.
>
> **Votos sem dona:** cinco, só com "pêssego". Não mudam a vencedora em nenhum caso.
>
> **Sobre Walter:** não há sinal de trapaça. As repetições atingiram todas as tortas em proporção parecida, e a conta dele se repete. Ele errou ao não aplicar a regra do código e ao não avisar logo sobre os nomes parecidos.
>
> **O que os dados não mostram:** a intenção de ninguém. Também não dizem se um arquivo foi alterado depois da feira, se algum visitante pegou mais de uma cédula ou se quem digitou as fichas errou alguma.
>
> **Confiança:** alta nas datas e nas repetições, que têm prova direta. Alta também na vitória, que depende de duas junções bem documentadas.
>
> **Recomendação:** corrigir o resultado e não anular nada. No próximo ano, trocar o nome escrito pelo **número** da torta, aceitar só um envio por código e conferir a data do tablet antes de abrir a votação.

## Epílogo

Na terça-feira, o conselho ouviu tudo em silêncio. Frank foi o primeiro a falar. Disse que tinha contado novembro, mas não tinha contado setembro, e estendeu a mão para Walter.

Dorothy já estava de pé. Tirou a fita azul do casaco, atravessou a rua até a biblioteca e a prendeu no avental de Ruth, que recolocava livros na estante com um balde ao lado, por causa da goteira.

"Mas eu nem fiquei entre as cinco", disse Ruth.

"Ficou", respondeu Dorothy. "Três vezes."

O telhado ficou pronto em dezembro. Na inauguração, houve três tortas de pêssego com gengibre, cada uma com uma placa diferente. Eram todas iguais, e todas acabaram.

## O que levar deste caso

- **Data estranha pede uma pergunta sobre o formato, e não sobre o culpado.** Antes de acusar, veja quem escreveu a data e como.
- **Procure uma prova que não dependa do dado suspeito.** O código da cédula confirmou o dia sem usar o relógio do tablet.
- **Limpar dados é tomar decisões.** Cada junção de nomes precisa de uma evidência, escrita ao lado.
- **Limpar de menos erra, e limpar demais também.** Nomes parecidos podem ser de pessoas diferentes.
- **Não pare na correção que lhe agrada.** Pela metade, a limpeza elegia a pessoa errada.
- **Compare proporções antes de ver favorecimento.** Quem tem mais votos também tem mais erros.
- **Diga o que ficou sem resposta, e meça se faz diferença.** Aqui, cinco votos não faziam.
