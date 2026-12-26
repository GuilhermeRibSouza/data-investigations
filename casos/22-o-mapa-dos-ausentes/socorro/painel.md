# Caixa de ferramentas: Power BI e Tableau

Cada item ensina um passo, com uma história pequena que não tem nada a ver com o caso.

Os exemplos usam dois arquivos de treino. Cole esta célula no seu caderno para criá-los, na pasta `treino`:

```python
Path("treino").mkdir(exist_ok=True)
Path("treino/padarias.csv").write_text("""padaria,latitude,longitude
Broto,35.0620,-85.3060
Cantinho,35.0730,-85.3000
Forno Velho,35.0460,-85.3090
""", encoding="utf-8")
Path("treino/pombos.csv").write_text("""quando,latitude,longitude
2025-05-03 08:10,35.0625,-85.3055
2025-05-03 09:20,35.0611,-85.3072
2025-05-03 17:40,35.0632,-85.3041
2025-05-04 08:30,35.0465,-85.3095
2025-05-04 08:45,35.0452,-85.3081
2025-05-04 12:05,35.0471,-85.3102
2025-05-04 18:20,35.0448,-85.3097
2025-05-04 19:00,35.0560,-85.2900
""", encoding="utf-8")
```

São três padarias e oito pombos. Abra os dois na sua ferramenta e **não ligue um ao outro**: eles não têm coluna em comum.

<details>
<summary><b>As coordenadas chegaram como 350620, ou como texto</b></summary>

O programa leu o ponto do jeito brasileiro. Troque a localidade da coluna, como no quadro **"O preço virou 85, ou virou texto?"** da [aula do Caso 21](https://github.com/GuilhermeRibSouza/data-investigations/blob/main/casos/21-o-que-o-gelo-levou/aula.ipynb).
</details>

<details>
<summary><b>Pôr pontos em um mapa</b></summary>

No **Power BI**:

1. Clique em `latitude`, abra **Ferramentas de coluna** (*Column tools*) e escolha, em **Resumo** (*Summarization*), **Não resumir** (*Don't summarize*). Em **Categoria de dados** (*Data category*), escolha **Latitude**. Faça o mesmo com `longitude`. Sem isso, ele soma as latitudes.
2. Insira o visual **Azure Maps**. Se o seu Power BI ainda mostrar os antigos, com *(retiring)* no nome, deixe-os de lado: eles vão sair do programa. Arraste `latitude` para **Latitude**, `longitude` para **Longitude** e `padaria` para **Legenda** (*Legend*).

No **Tableau**: arraste `Longitude` para **Colunas** e `Latitude` para **Linhas**, as duas como **Dimensão**. O mapa aparece sozinho.
</details>

<details>
<summary><b>O mapa não apareceu, ou pediu uma conta</b></summary>

Sem uma conta conectada, o Power BI pede um e-mail assim que você arrasta as coordenadas. Se você cancelar, o visual fica cinza, com o aviso *"To display Azure Maps visuals, sign in"*. Com a conta conectada, ainda depende da sua região e do que o administrador liberou. O plano B vale igual: pontos sobre a imagem do mapa.

No **Power BI**, use um **gráfico de dispersão** (*Scatter chart*), com `longitude` no eixo X e `latitude` no eixo Y. No formato do visual, fixe o intervalo dos dois eixos (X de -85,385 a -85,235; Y de 34,982 a 35,080), abra **Fundo da área de plotagem** (*Plot area background*), escolha o `mapa-fundo.png` e o ajuste **Preencher** (*Fill*). Desligue os títulos dos eixos e as linhas de grade, e deixe o gráfico um quarto mais largo que alto. Se os pontos incharem quando só uma camada estiver ligada, tire a coluna que está em **Tamanho** (*Size*) e escolha o tamanho no formato dos marcadores.

No **Tableau**, sem internet, use **Mapa > Imagens de fundo** (*Map > Background Images*), com os mesmos quatro limites.
</details>

<details>
<summary><b>Mostrar mais de uma tabela no mesmo mapa</b></summary>

Os dois programas desenham uma tabela por mapa. A saída é empilhar tudo em uma só, com uma coluna que diz o que é cada linha. Isso se faz antes, no caderno:

```python
padarias = pd.read_csv("treino/padarias.csv")
pombos = pd.read_csv("treino/pombos.csv")

camadas = pd.concat([padarias.rename(columns={"padaria": "nome"}).assign(camada="padaria"),
                     pombos.assign(camada="pombo")])
camadas.to_csv("treino/camadas.csv", index=False, encoding="utf-8-sig")
```

Com `camada` na legenda e em uma **segmentação** (*Slicer*), quem abre o painel liga e desliga cada uma.
</details>

<details>
<summary><b>Contar o que há em volta do lugar escolhido</b></summary>

Quantos pombos há num raio de 500 metros de cada padaria? No **Power BI**, crie a medida em `pombos`:

```dax
Pombos por perto =
VAR la = SELECTEDVALUE(padarias[latitude])
VAR lo = SELECTEDVALUE(padarias[longitude])
RETURN
    COUNTROWS(
        FILTER(
            pombos,
            SQRT(
                ((pombos[latitude] - la) * 111) ^ 2
                    + ((pombos[longitude] - lo) * 111 * COS(RADIANS(la))) ^ 2
            ) <= 0.5
        )
    ) + 0
```

- `SELECTEDVALUE` devolve a latitude da padaria **escolhida**: a da segmentação, ou a da linha da tabela onde a medida aparece. Com nenhuma escolhida, ou com várias, ele não devolve nada.
- `FILTER` guarda só os pombos a até 0,5 km, e `COUNTROWS` conta.
- O `+ 0` troca o vazio por zero. Sem ele, a tabela esconde as linhas que não têm nenhum.

No **Tableau**, arraste as duas tabelas para a tela da fonte de dados e ligue-as por um **cálculo de relacionamento** (*Relationship Calculation*), com `1` de um lado e `1` do outro. Depois crie o campo:

```text
SUM(IF DISTANCE(MAKEPOINT([Latitude], [Longitude]),
                MAKEPOINT([Latitude (pombos.csv)], [Longitude (pombos.csv)]), 'km') <= 0.5
    THEN 1 ELSE 0 END)
```

**Treino.** Faça uma tabela com as três padarias e a medida. Quanto dá cada uma?

<details>
<summary>Ver resposta</summary>

Broto 3, Cantinho 0 e Forno Velho 4. O oitavo pombo não está perto de nenhuma.
</details>
</details>

<details>
<summary><b>Filtrar por hora e por dia da semana</b></summary>

São duas colunas novas em `pombos`:

```dax
Hora = HOUR(pombos[quando])
Dia da semana = WEEKDAY(pombos[quando], 2)
```

O `2` faz a segunda-feira valer 1, e o domingo, 7. No Tableau, use `DATEPART('hour', [Quando])` e `DATENAME('weekday', [Quando])`.

**Treino.** Conte só os pombos de antes do meio-dia. As três padarias passam a ter 2, 0 e 2.
</details>
