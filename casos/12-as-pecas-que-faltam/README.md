# Caso 12: As peças que faltam

**Nível:** iniciante em Power BI ou Tableau · **Ferramenta:** Power BI ou Tableau

**Você vai praticar:** relacionamentos entre tabelas, medidas em DAX (no Power BI), campos calculados (no Tableau) e proporções

**Antes deste caso:** você precisa saber importar uma tabela, fazer gráficos de barras, filtrar e montar um mapa de calor. Se ainda não sabe, comece pelo [Caso 11](../11-os-picoles-de-uva/README.md).

## A história

Segunda-feira, 29 de março de 2027. O Café Dado & Prosa empresta jogos de tabuleiro para quem senta às mesas. É a alegria da casa, menos na hora de guardar as caixas: some um peão aqui, uma casinha ali. Em doze semanas, faltaram **98 peças**.

Dalva, a dona, somou as perdas por atendente em um guardanapo. **Theo** ganhou com folga, com quase o dobro do segundo lugar. Para ela, ele não confere as caixas. A partir de amanhã, Theo só vai servir café, e os jogos ficam com os outros três.

Theo ficou triste, mas não discutiu. Só perguntou se alguém tinha feito a conta direito.

**Sua tarefa:** descobrir para onde vão as peças e dizer se Theo tem culpa.

## O que há de novo

No Caso 11, tudo cabia em uma tabela só. Aqui, são quatro. A tabela de empréstimos diz que o jogo `J04` foi para a mesa `M6`, mas não diz que jogo é esse nem onde fica a mesa. Essas respostas estão em outras tabelas, e você vai **ligá-las**.

Você também vai criar as suas próprias contas, que as ferramentas recalculam sozinhas em cada gráfico.

## Como começar

1. Baixe os quatro arquivos `.csv` para uma pasta. Guarde o [envelope.txt](envelope.txt) em **outra**, para não o importar sem querer.
2. Escolha a ferramenta: Power BI Desktop ou Tableau. Se ainda não instalou, veja como no [Caso 11](../11-os-picoles-de-uva/README.md).
3. Abra a [aula](aula.md) e siga a partir da Etapa 0.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. E deixe o `envelope.txt` fechado até a última missão.

## Os dados

Os registros vão de 5 de janeiro a 28 de março de 2027. O café fecha às segundas.

**[emprestimos.csv](emprestimos.csv)**, com 1.210 linhas. Cada linha é um jogo emprestado:

| Coluna | O que contém |
|---|---|
| `emprestimo` | O código do empréstimo, como `E0001` |
| `data` | O dia |
| `jogo` | O código do jogo |
| `mesa` | O código da mesa |
| `atendente` | O código de quem entregou e recebeu a caixa |
| `pessoas` | Quantas pessoas jogaram |
| `minutos` | Quanto tempo a caixa ficou na mesa |
| `pecas_faltando` | Quantas peças faltavam na devolução. `0` quer dizer que voltou completa |

**As outras três** explicam os códigos:

| Arquivo | Linhas | Colunas |
|---|---|---|
| [jogos.csv](jogos.csv) | 12 | `codigo_jogo`, `nome_jogo`, `tamanho_pecas` (`pequenas`, `médias` ou `grandes`) |
| [mesas.csv](mesas.csv) | 6 | `codigo_mesa`, `nome_mesa`, `posicao` (onde ela fica), `lugares` |
| [atendentes.csv](atendentes.csv) | 4 | `codigo_atendente`, `nome_atendente`, `turno` |

Como funciona o café:

- **Cada caixa** é conferida duas vezes, na entrega e na devolução. Se falta uma peça, o café a repõe antes do empréstimo seguinte.
- **O jogo** fica sempre na mesma mesa, do começo ao fim do empréstimo.
- **O registro** mostra quem atendeu a mesa, mas não quem perdeu a peça.

O que se diz por lá:

- **Dalva, a dona:** "Somei tudo por atendente, e deu o Theo. Fevereiro nem acompanhei direito: o Bispo, nosso gato, machucou a pata e ficou em casa comigo do dia 15 ao dia 28."
- **Theo:** "Trabalho à tarde e à noite, quase todo dia. Confiro cada caixa."
- **Marisa:** "Muita gente pede a mesa do sofá. É a mais gostosa do café."
- **Igor:** "Varro o salão inteiro no fim da tarde e quase nunca acho uma peça."
- **Lúcia:** "Falta peça à noite tanto quanto à tarde. Eu também já perdi, viu?"
- **Bispo, o gato**, deitado no sofá: "Miau."

## As missões

A [aula](aula.md) ensina cada recurso antes de você precisar dele. Tente fazer a missão antes de abrir a dica.

### Missão 1: ligue as tabelas

Ligue as três tabelas de códigos à de empréstimos. Depois, confira: quantos empréstimos houve? Quantas peças faltaram ao todo?

<details>
<summary>Dica</summary>

Veja "Para ver um total", na Etapa 2 da aula. Conte os empréstimos e some `pecas_faltando`. Se o total não for 98, confira se há algum filtro ligado.
</details>

### Missão 2: refaça a conta de Dalva

Faça um gráfico de barras com o **total** de peças que faltaram por `nome_atendente`. Dalva somou certo? O que essa conta não leva em consideração?

<details>
<summary>Dica</summary>

Faça outro gráfico, ao lado, com a quantidade de **empréstimos** de cada atendente.
</details>

### Missão 3: uma conta mais justa

Crie uma medida (ou campo calculado) com as **peças que faltaram a cada 100 empréstimos** e refaça o gráfico por atendente. O que mudou? Theo é pior que os outros?

<details>
<summary>Dica 1</summary>

É a mesma ideia dos minutos por empréstimo, da Etapa 4 da aula. Troque os minutos pelas peças e multiplique por 100.
</details>

<details>
<summary>Dica 2</summary>

- **Power BI:** `Peças por 100 = 100 * DIVIDE(SUM(emprestimos[pecas_faltando]), [Empréstimos])`
- **Tableau:** `100 * SUM([Pecas Faltando]) / COUNT([Emprestimo])`
</details>

### Missão 4: quais jogos?

Se não é **quem**, talvez seja **o quê**. Use a sua medida por `nome_jogo` e por `tamanho_pecas`. O que os jogos com mais perdas têm em comum?

<details>
<summary>Dica</summary>

Primeiro, um gráfico por jogo, da maior barra para a menor. Depois, outro por tamanho das peças.
</details>

### Missão 5: em que lugar?

Agora, **onde**. Use a medida por `posicao`. Uma mesa se destaca?

<details>
<summary>Dica</summary>

A coluna `posicao` está na tabela `mesas`. O gráfico só funciona se ela estiver ligada à de empréstimos.
</details>

### Missão 6: as duas pistas juntas

Faça um mapa de calor da medida, com `posicao` nas linhas e `tamanho_pecas` nas colunas. As peças pequenas somem em todas as mesas? A mesa que você encontrou perde peças de todos os tamanhos?

<details>
<summary>Dica</summary>

É o mapa da Etapa 5 da aula, com a sua medida no lugar dos minutos. No Power BI, a cor some quando você troca a medida: refaça a formatação condicional. Procure os quadrados escuros e, principalmente, os claros.
</details>

### Missão 7: e quando ele não estava?

Você já sabe onde e com quais jogos. Alguém costuma ficar naquele lugar, mas passou um tempo fora. Quem? Compare o período em que essa figura **não estava** no café com o resto.

Quantos empréstimos de peças pequenas houve naquela mesa durante a ausência? E quantas peças faltaram?

<details>
<summary>Dica 1</summary>

Releia o que Dalva disse sobre fevereiro.
</details>

<details>
<summary>Dica 2</summary>

Deixe só a mesa e o tamanho que você encontrou: no Power BI, em **Filtros nesta página** (*Filters on this page*); no Tableau, em **Filtros** (*Filters*), como no Caso 11. Depois, use um filtro de data, de 15 a 28 de fevereiro, e veja dois números: empréstimos e peças que faltaram.
</details>

### Missão 8: o conselho e o envelope

Antes de abrir o envelope, escreva um conselho para Dalva: **onde** ela deve procurar, e quantas peças você espera encontrar de **cada jogo**.

Só depois abra o [envelope.txt](envelope.txt) e compare. O que bateu? O que não bateu, e por quê?

<details>
<summary>Dica</summary>

Use o total de peças, e não a proporção. Filtre a mesa e o tamanho, e separe por jogo.
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Para onde vão as peças:
As duas pistas que, juntas, resolveram o caso:
O que eu diria a Dalva sobre Theo, com números:
Por que a conta dela enganava:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que o café deveria fazer:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

Os personagens, o café e os dados são fictícios.
