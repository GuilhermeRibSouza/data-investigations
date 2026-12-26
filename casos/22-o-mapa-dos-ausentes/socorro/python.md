# Caixa de ferramentas: Python

Cada item ensina um comando, com uma história pequena que não tem nada a ver com o caso. Nem todos servem aqui.

Os exemplos rodam no seu caderno, depois das duas primeiras células dele.

<details>
<summary><b>Pôr pontos sobre um mapa</b>: <code>scatter</code>, <code>plot</code> e <code>annotate</code></summary>

O `mapa-fundo.png` é uma imagem comum. O que faz dela um mapa é a função `abre_mapa`, do seu caderno, que diz ao programa que latitude e que longitude ficam em cada borda. Depois dela, todo desenho usa coordenadas de verdade.

Um papagaio fugiu de casa, em Northshore, e foi visto em quatro lugares:

```python
papagaio = pd.DataFrame({
    "ordem": [1, 2, 3, 4],
    "latitude": [35.0607, 35.0650, 35.0712, 35.0683],
    "longitude": [-85.3068, -85.3021, -85.3079, -85.2990],
})

ax = abre_mapa(quadro=[-85.330, -85.280, 35.050, 35.080])
ax.plot(papagaio["longitude"], papagaio["latitude"], color="#257de0", linewidth=1.5)
ax.scatter(papagaio["longitude"], papagaio["latitude"], s=90, color="#f47230", edgecolor="white", zorder=3)
for p in papagaio.itertuples():
    ax.annotate(str(p.ordem), (p.longitude, p.latitude), xytext=(7, 7), textcoords="offset points")
plt.show()
```

- **Longitude vai no eixo X, latitude no Y.** Trocar as duas é o erro mais comum, e o mapa fica vazio.
- Chamando mais de um `scatter` no mesmo `ax`, você empilha camadas.
- Com centenas de pontos, `s=8` e `alpha=0.5` deixam ver onde eles se amontoam. Com `s=coluna`, o tamanho do ponto vira informação.
</details>

<details>
<summary><b>Medir distância entre dois pontos</b>: <code>distancia_km</code></summary>

A função já está no seu caderno, e aceita números ou colunas inteiras:

```python
primeiro, ultimo = papagaio.iloc[0], papagaio.iloc[-1]
round(distancia_km(primeiro["latitude"], primeiro["longitude"], ultimo["latitude"], ultimo["longitude"]), 2)
```

Dá **1,1 km**, em linha reta. Somando os três trechos do voo dá **2,38 km**. Nenhum dos dois é a distância **por rua**, que é sempre maior que a reta: essa, só um serviço de mapas dá.
</details>

<details>
<summary><b>Ler datas escritas de outro jeito</b>: <code>format</code></summary>

Cada país, e cada máquina, escreve a data de um jeito. O programa lê qualquer um, se você contar a ordem:

```python
print(pd.to_datetime("04/07/2025 21:30", format="%d/%m/%Y %H:%M"))
print(pd.to_datetime("07/04/2025 09:30 PM", format="%m/%d/%Y %I:%M %p"))
print(pd.to_datetime("4 Jul 2025", format="%d %b %Y"))
```

| Código | O que é | Código | O que é |
|---|---|---|---|
| `%d` | dia | `%H` | hora, de 0 a 23 |
| `%m` | mês, em número | `%I` | hora, de 1 a 12 |
| `%b` | mês, abreviado em inglês | `%p` | `AM` ou `PM` |
| `%Y` | ano, com quatro dígitos | `%M` | minuto |

Confira sempre uma data em que o dia passe de 12: é a única que denuncia a ordem trocada. E cuidado com a meia-noite: `12:15 AM` é 0h15.
</details>

<details>
<summary><b>Saber se um resultado é raro</b>: repetir o acaso muitas vezes</summary>

O dado do Beto deu seis em 11 de 30 jogadas. O dado é torto, ou o Beto tem sorte? Jogue um dado honesto 30 vezes, repita isso cem mil vezes, e conte em quantas o acaso faz igual ou melhor:

```python
sorteio = np.random.default_rng(1)
jogadas = sorteio.integers(1, 7, size=(100_000, 30))      # cem mil rodadas de 30
seis = (jogadas == 6).sum(axis=1)
print(f"{100 * (seis >= 11).mean():.2f}% das rodadas")
```

Menos de 1%. Não prova que o dado é torto, mas agora vale a pena pesá-lo.

- **O sorteio tem que imitar a situação.** Antes de escrever o código, complete a frase: *"se fosse só acaso, então..."*. O que vier depois é o que você vai sortear.
- **Diga quantas coisas você testou.** Quem testa vinte ideias acha uma de 5% quase sempre.
- Para sortear sem repetir, como quem tira nomes de um chapéu, use `sorteio.choice(lista, size=quantos, replace=False)`.
</details>

<details>
<summary><b>Resumir por semana ou por mês</b>: <code>dt.to_period</code></summary>

```python
vendas = pd.DataFrame({"dia": pd.to_datetime(["2025-05-03", "2025-05-28", "2025-06-02"]), "paes": [6, 4, 10]})
vendas.groupby(vendas["dia"].dt.to_period("M"))["paes"].sum()
```

Trocando `"M"` por `"W"`, sai por semana. Bom para ver tendência, e ruim para ver uma noite só.
</details>

<details>
<summary><b>Ver como os valores se espalham</b>: <code>hist</code></summary>

```python
espera = pd.Series([4, 5, 5, 6, 6, 6, 7, 7, 8, 21])
espera.plot.hist(bins=range(0, 25, 1), color="#257de0")
plt.show()
```

A média destas esperas é 7,5 minutos, e só duas pessoas em dez esperaram mais que isso. O gráfico mostra o que a média esconde.
</details>
