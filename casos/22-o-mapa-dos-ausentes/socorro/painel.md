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

Está em [mapa-no-painel.md](../mapa-no-painel.md), com um caminho para cada tipo de conta. Aquele arquivo não conta como socorro.
</details>

<details>
<summary><b>Mostrar mais de uma tabela no mesmo mapa</b></summary>

O jeito que serve nos dois programas é empilhar tudo em uma tabela só, com uma coluna que diz o que é cada linha. Isso se faz antes, no caderno:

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

No **Tableau**, arraste as duas tabelas para a tela da fonte de dados. Embaixo, nas duas listas de campos da relação, o último item é **Criar cálculo de relacionamento** (*Create Relationship Calculation*): escreva `1` de um lado e `1` do outro. Depois crie o campo:

```text
SUM(IF DISTANCE(MAKEPOINT([Latitude], [Longitude]),
                MAKEPOINT([Latitude (Pombos.Csv)], [Longitude (Pombos.Csv)]), 'km') <= 0.5
    THEN 1 ELSE 0 END)
```

O Tableau dá um nome novo às colunas repetidas, e diferencia maiúscula de minúscula: `[Latitude (pombos.csv)]` dá erro. Na dúvida, arraste o campo da lista para dentro da fórmula, em vez de digitar.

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

O `2` faz a segunda-feira valer 1, e o domingo, 7. No Tableau, use `DATEPART('hour', [Quando])` e `DATENAME('weekday', [Quando])`. Clique com o botão direito na hora e escolha **Converter em dimensão** (*Convert to Dimension*). Para o mesmo filtro valer na página inteira, abra o menu dele e escolha **Aplicar a planilhas > Todas que usam esta fonte de dados** (*Apply to Worksheets > All Using This Data Source*).

**Treino.** Conte só os pombos de antes do meio-dia. As três padarias passam a ter 2, 0 e 2.
</details>
