# Caso 11: Os picolés de uva

**Nível:** básico, não exige saber Power BI nem Tableau · **Ferramenta:** Power BI ou Tableau

**Você vai praticar:** importar uma tabela, cartão, gráfico de linhas, gráfico de barras, cores, mapa de calor, filtros e painel

**Antes deste caso:** você não precisa saber nenhuma das duas ferramentas. Se ainda não fez os casos de SQL e de Python, também dá para começar por aqui.

## A história

Segunda-feira, 14 de dezembro de 2026. No clube do bairro, o freezer de picolés funciona na base da confiança. Cada pessoa pega o seu, registra no tablet ao lado e paga R$ 4. Quem se esquece aparece no registro como "não pago".

Sempre houve um esquecido ou outro. Só que, há cinco semanas, a conta parou de fechar.

Rui, o diretor, fez uma soma rápida: a maioria dos picolés não pagos saiu nos turnos de **Nina**, que cuida da piscina às terças e quintas. Ele acha que ela deixa os amigos levarem de graça e quer trocá-la na reunião de amanhã. Nina diz que não viu nada de estranho. Ela pediu só uma coisa: que alguém olhasse os dados antes.

**Sua tarefa:** descobrir quem está levando os picolés, e por quê.

## Por que visualizar?

Em uma tabela com mais de mil linhas, ninguém enxerga um padrão. Em um gráfico, um salto, uma barra alta ou um quadrado escuro aparecem na hora. Neste caso, cada gráfico responde a uma pergunta, e cinco ou seis bastam para resolver tudo.

## Como começar

Escolha **uma** das ferramentas. A aula traz o passo a passo das duas, e o resultado é o mesmo.

| | Power BI Desktop | Tableau Desktop Public Edition |
|---|---|---|
| **Funciona em** | Windows | Windows e Mac |
| **Preço** | Gratuito | Gratuito, para uso não comercial |
| **Onde baixar** | [Página da Microsoft](https://learn.microsoft.com/pt-br/power-bi/fundamentals/desktop-get-the-desktop) | [Página do Tableau Public](https://public.tableau.com/app/discover) |

1. Baixe os arquivos [picoles.csv](picoles.csv) e [mural.txt](mural.txt). Na página de cada um no GitHub, use o botão de download.
2. Abra a [aula](aula.md) e siga a partir da Etapa 0.
3. Ao importar, confira o total: a tabela tem **1.572 linhas**. A aula mostra como.
4. Não se preocupe se o programa abrir em inglês: a aula traz os nomes nas duas línguas.

> Não abra o `gabarito.md`, o `gerar_dados.py` nem a pasta `imagens` antes de terminar: eles contam o final. E deixe o `mural.txt` fechado até a última missão.

## Os dados

O registro vai de 5 de outubro a 12 de dezembro de 2026. Em [picoles.csv](picoles.csv), cada linha é **um picolé** que saiu do freezer:

| Coluna | O que contém |
|---|---|
| `picole` | O código do registro, como `P0001` |
| `data` | O dia em que ele saiu |
| `semana` | A segunda-feira daquela semana |
| `dia` | O dia da semana. O número na frente, como em `1 seg`, mantém os dias na ordem |
| `hora` | A hora: `09h` vai das 9h às 9h59 |
| `sabor` | O sabor |
| `valor` | O preço, em reais |
| `pago` | `sim` ou `não` |
| `atividade` | O que estava marcado na piscina naquela hora. `livre` quer dizer que não havia aula |
| `monitor` | Quem cuidava da piscina naquele dia |

Como funciona o clube:

- **A piscina** abre de segunda a sábado, das 9h às 18h.
- **As aulas** duram 45 minutos. No fim, os alunos têm tempo de passar no freezer antes da hora seguinte.
- **O freezer** fica no corredor, longe da cadeira de quem cuida da piscina.
- **O tablet** registra o picolé, mas não o nome de quem pegou.

O que as pessoas disseram:

- **Rui, diretor:** "Fiz a soma por pessoa. A Nina ganha de longe. Para mim, está resolvido."
- **Nina, monitora:** "Fico de olho na água, não no freezer. Só faltei uma vez: na quinta, 26 de novembro, fui ao médico, e o Otto ficou no meu lugar."
- **Otto, monitor:** "Cobri a Nina naquele dia e não notei nada. Foi uma tarde animada."
- **Telma, professora de hidroginástica:** "Minha turma é a mais alegre do clube. Só não teve aula na terça, 1º de dezembro, porque fiquei gripada."
- **Beto, da manutenção:** "Achei a parede da piscina muito vazia e pendurei uns cartazes que estavam no depósito."

## As missões

A [aula](aula.md) ensina cada recurso antes de você precisar dele. Tente fazer a missão antes de abrir a dica.

### Missão 1: o tamanho do problema

Quantos picolés saíram do freezer? Quantos **não foram pagos**? Quanto dinheiro isso representa?

<details>
<summary>Dica</summary>

São três cartões. Para os dois últimos, filtre `pago` e deixe só `não`. No primeiro, conte os picolés. No último, some a coluna `valor`.
</details>

### Missão 2: quando começou?

Faça um gráfico de linhas com os picolés **não pagos** de cada semana. Em que semana tudo mudou? Quem disse ter feito alguma coisa diferente? Anote a semana: você vai precisar dela no fim.

<details>
<summary>Dica</summary>

É o mesmo gráfico da Etapa 3 da aula, com o filtro `pago` = `não`.
</details>

### Missão 3: qual sabor?

Faça dois gráficos de barras por sabor: um com todos os picolés e outro só com os não pagos. O sabor preferido é o mesmo nos dois?

<details>
<summary>Dica</summary>

Aplique o filtro em apenas um dos gráficos. A Etapa 5 da aula mostra como.
</details>

### Missão 4: que dia engana?

Faça um gráfico de colunas por dia da semana e pinte cada coluna de acordo com `pago`. Em que dia sai mais picolé? Em que dias está o problema?

<details>
<summary>Dica</summary>

Olhe para a altura das colunas e depois só para a cor de `não`. São duas perguntas diferentes.
</details>

### Missão 5: a que horas?

Faça um mapa de calor dos picolés não pagos, com as horas nas linhas e os dias nas colunas. Onde estão os quadrados escuros? O que acontece na piscina naquela hora?

<details>
<summary>Dica 1</summary>

É o mapa da Etapa 6 da aula, com o filtro `pago` = `não`.
</details>

<details>
<summary>Dica 2</summary>

O mapa não mostra a atividade. Faça também um gráfico de barras dos não pagos por `atividade`.
</details>

### Missão 6: foi Nina?

Monte um painel com um gráfico dos não pagos por `monitor` e um filtro clicável de `atividade`.

1. Com todas as atividades, Rui tem razão na conta?
2. Tire a atividade que você encontrou na Missão 5. O que sobra para cada pessoa?

<details>
<summary>Dica</summary>

A Etapa 7 da aula mostra como criar o filtro clicável. Deixe marcadas todas as atividades, menos uma. No Power BI, isso quer dizer clicar nas outras quatro segurando **Ctrl**.
</details>

### Missão 7: os dois dias que decidem

Nina e a turma suspeita quase sempre estão no clube no mesmo dia. Para separar as duas, procure os dias em que **só uma delas** estava lá. Os depoimentos dizem quais são.

Quantos picolés não pagos houve em cada um desses dias? O que isso mostra?

<details>
<summary>Dica</summary>

Faça um gráfico de colunas dos não pagos por `data`, só das terças e quintas a partir de 9 de novembro, e pinte por `monitor`.
</details>

### Missão 8: por quê?

Agora abra o [mural.txt](mural.txt). Ele explica por que começou naquela semana, por que esse sabor e por que essa turma não acha que fez algo errado?

Antes de concluir, separe: o que os gráficos **mostram** e o que você **supõe**?

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que provavelmente aconteceu:
O gráfico que mais me convenceu, e por quê:
O gráfico que quase me enganou:
O que eu diria a Rui sobre Nina, com números:
O que os dados não mostram:
Minha confiança (baixa, média ou alta) e por quê:
O que o clube deveria fazer amanhã:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra como a história acaba.

---

Os personagens, o clube e os dados são fictícios.
