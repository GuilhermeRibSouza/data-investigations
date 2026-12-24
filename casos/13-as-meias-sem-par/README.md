# Caso 13: As meias sem par

**Nível:** intermediário em Power BI ou Tableau · **Ferramenta:** Power BI ou Tableau

**Você vai praticar:** tabela de datas, contas com condição (`CALCULATE`, no Power BI, e `IF`, no Tableau), comparação com o ano anterior e proporções entre duas tabelas

**Antes deste caso:** você precisa saber ligar tabelas e criar uma medida ou um campo calculado. Se ainda não sabe, comece pelo [Caso 12](../12-as-pecas-que-faltam/README.md).

## A história

Segunda-feira, 1º de março de 2027. Em Pine Harbor, cidadezinha de Minnesota, nos Estados Unidos, o inverno é longo e a lavanderia Bolha Azul está sempre cheia. Meia que aparece sem par vai para uma cesta no balcão. Quase sempre o dono volta, acha a sua e assina o caderno.

Só que, neste inverno, muitas meias sumiram da cesta sem assinatura nenhuma.

Gus, o dono, fez a conta: em janeiro e fevereiro, sumiram **138 meias**. Em setembro e outubro, tinham sido 50. **Quase o triplo.** E o que mudou entre uma coisa e outra? Caleb, o atendente novo, chegou em 4 de janeiro. Gus quer dispensá-lo na sexta-feira.

Caleb jura que só dobra toalhas. E pediu que alguém olhasse o caderno inteiro, não só o pedaço que Gus olhou.

**Sua tarefa:** descobrir para onde vão as meias e dizer se Caleb tem culpa.

## O que há de novo

No Caso 12, uma tabela guardava os acontecimentos. Aqui são **duas**: a das lavagens e a das meias. Elas não têm nenhum código em comum. O que elas têm em comum é o **dia**, e por isso o caso traz um calendário.

Você também vai comparar um período com outro, e descobrir que nem toda comparação é justa.

## Como começar

1. Baixe os três arquivos `.csv` para uma pasta. Guarde o [programa.txt](programa.txt) em **outra**, sem abrir.
2. Abra a [aula](aula.md) e siga a partir da Etapa 0. Ela traz o passo a passo no Power BI e no Tableau.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. E deixe o `programa.txt` fechado até a última missão.

## Os dados

Os registros vão de 1º de setembro de 2025 a 28 de fevereiro de 2027.

**[calendario.csv](calendario.csv)**, com 546 linhas. Cada linha é um dia, mesmo que a lavanderia não tenha aberto:

| Coluna | O que contém |
|---|---|
| `data` | O dia |
| `ano_mes` | O ano e o mês, como `2026_11` |
| `mes` | Só o mês, como `11_nov` |
| `temporada` | `2025_26` vai de setembro de 2025 a agosto de 2026. `2026_27` começa em setembro de 2026 |
| `dia_semana` | O dia da semana. O número na frente, como em `1 seg`, mantém a ordem |
| `estacao` | A estação do ano em Minnesota, onde o inverno vai de dezembro a fevereiro |
| `evento` | O que a cidade tinha naquele dia, ou `nenhum` |
| `atendente` | Quem trabalhou no balcão |

**[lavagens.csv](lavagens.csv)**, com 2.338 linhas. Cada linha é uma máquina em um dia:

| Coluna | O que contém |
|---|---|
| `data_lavagem` | O dia |
| `maquina` | De `L1` a `L5` |
| `quantidade` | Quantas lavagens a máquina fez |

**[meias.csv](meias.csv)**, com 598 linhas. Cada linha é uma meia que sumiu da cesta:

| Coluna | O que contém |
|---|---|
| `meia` | O código da meia, como `S0001` |
| `data_sumico` | O dia em que ela sumiu |
| `cor` | A cor ou a estampa |
| `tipo` | `neutra` (branca, preta ou cinza) ou `colorida` (as outras) |

Como funciona a lavanderia:

- **A cesta** fica no balcão, ao alcance de todos, com um cartaz: *"Sem par? Leve para casa!"*
- **O caderno** é conferido toda noite. A meia que saiu da cesta sem assinatura entra em `meias.csv`.
- **Quem se esquece** de assinar sempre existiu. Algumas meias por mês são normais.
- **A lavanderia** só fecha no Dia de Ação de Graças, no Natal e no Ano-Novo.

O que se diz por lá:

- **Gus, o dono:** "Comparei antes e depois do Caleb. Quase o triplo. O que mais você quer?"
- **Caleb, atendente de segunda a quinta:** "Eu dobro toalhas. Nem gosto de meia, uso chinelo."
- **Rosa, atendente de sexta a domingo:** "No frio, todo mundo usa mais meia. É assim todo ano."
- **Dennis, que se aposentou em 31 de dezembro:** "Fiquei 20 anos nesse balcão. No fim do ano, a cesta andava mais vazia, mas achei que era impressão minha."
- **Opal, cliente:** "Lavo aqui as cortinas da biblioteca. Que gente simpática!"
- **O carteiro:** "Dia 21 de janeiro nevou tanto que quase tudo na cidade fechou. A Bolha Azul abriu. O Caleb foi a pé."

## As missões

A [aula](aula.md) ensina cada recurso antes de você precisar dele. As dicas dizem o caminho, mas não trazem a fórmula pronta.

### Missão 1: um calendário para duas tabelas

Ligue as lavagens e as meias ao calendário. Quantas lavagens houve ao todo? Quantas meias sumiram?

<details>
<summary>Dica</summary>

Crie uma conta para cada total. As lavagens são **somadas**, porque cada linha traz uma quantidade. As meias são **contadas**, porque cada linha é uma meia.
</details>

### Missão 2: a conta de Gus

Faça um gráfico das meias que sumiram por `ano_mes`. Gus somou certo? Quando você olha os 18 meses de uma vez, o que aparece que ele não viu?

<details>
<summary>Dica</summary>

Procure o inverno anterior, quando Caleb nem trabalhava lá.
</details>

### Missão 3: inverno com inverno

Compare janeiro e fevereiro de 2027 com **os mesmos meses** de 2026. De quanto foi o aumento, em porcentagem? Ele é maior ou menor do que a conta de Gus fazia parecer?

<details>
<summary>Dica</summary>

É a Etapa 3 da aula, com as meias no lugar das lavagens. Filtre os dois meses para ver o total dos dois juntos. Lembre-se: as meias são contadas, e não somadas.
</details>

### Missão 4: havia mais roupa para lavar?

Uma parte do aumento pode vir do movimento maior. Crie a conta das **meias que sumiram a cada 100 lavagens** e compare de novo os dois invernos. O aumento desapareceu ou só diminuiu?

<details>
<summary>Dica</summary>

A conta usa as duas tabelas: divida as meias pelas lavagens e multiplique por 100. Quem permite isso é o calendário. Mostre duas casas decimais.
</details>

### Missão 5: quando começou?

Compare as duas temporadas mês a mês, com a sua conta por 100 lavagens. Até que mês elas andam juntas? Em que mês se separam? Quem estava no balcão, de segunda a quinta, naquele mês?

<details>
<summary>Dica</summary>

Use a coluna `mes` no eixo e separe as cores por `temporada`. Só dá para comparar os meses que existem nas duas.
</details>

### Missão 6: que dia e que meia?

Daqui em diante, olhe só o período do problema, do mês que você achou até fevereiro de 2027. Cruze `dia_semana` com `tipo`. Onde está o excesso?

<details>
<summary>Dica 1</summary>

Faça um mapa de calor com a quantidade de meias.
</details>

<details>
<summary>Dica 2</summary>

Faça o mesmo mapa para os mesmos meses da temporada anterior. Compare os números: o destaque já existia?
</details>

### Missão 7: o que há nesse dia?

Olhe só para o dia da semana e o tipo de meia que você encontrou. Agora, separe por `evento`. O que acontece nos dias **iguais, mas sem o evento**? E quando o evento mudou de dia, o sumiço foi junto?

Com isso, responda também: Caleb estava no balcão em todas as vezes?

<details>
<summary>Dica 1</summary>

Conte os dias, e não só as meias. Crie uma conta só para o tipo de meia que você achou, em vez de filtrar: a Etapa 5 da aula explica por quê.
</details>

<details>
<summary>Dica 2</summary>

Depois, tire o filtro do dia da semana e deixe só o evento. Veja as datas, uma a uma. Alguma foge do padrão?
</details>

### Missão 8: quantas foram?

Antes de abrir o programa, faça uma estimativa: nos dias do evento, quantas meias coloridas sumiram **além do normal**? Escreva o número, quem você acha que foi e por quê.

Só depois abra o [programa.txt](programa.txt) e compare.

<details>
<summary>Dica</summary>

Primeiro, descubra o normal: quantas meias coloridas somem por dia, em média, nos dias em que a lavanderia abriu e não houve o evento? Depois, multiplique pelo número de dias com o evento e desconte.
</details>

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
Para onde foram as meias:
A comparação de Gus, e o que há de errado com ela:
A comparação que eu usei no lugar, com números:
O que eu diria a Gus sobre Caleb:
As duas semanas ou dias que mais me convenceram:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que a lavanderia deveria fazer:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

Os personagens, a cidade, a lavanderia e os dados são fictícios.
