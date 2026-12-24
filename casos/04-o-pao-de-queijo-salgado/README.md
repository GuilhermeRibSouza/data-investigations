# Caso 04: O pão de queijo salgado

**Nível:** avançado · **Ferramenta:** SQL (SQLite)

**Você vai praticar:** `ROW_NUMBER`, `LAG`, `LEAD`, totais acumulados com `SUM(...) OVER` e contas com horários

**Antes deste caso:** você precisa conhecer subconsultas, `UNION ALL` e `WITH`. Se ainda não conhece, comece pelo [Caso 03](../03-os-leitores-fantasmas/README.md).

## A história

Sábado, 8 de agosto de 2026, dia do concurso de melhor pão de queijo do bairro. Às 7h42, Lia, dona da Padaria Sete Grãos, prova a primeira fornada e quase chora: está intragável de tão salgada.

A receita fica em um sistema, e qualquer pessoa da equipe pode alterá-la pelo computador ou pelo tablet. Lia abre o histórico. Antes de a massa ser pesada, às 7h05, a última alteração do sal foi feita por Jonas, o aprendiz, que acaba de receber uma proposta da padaria rival.

**Sua tarefa:** reconstruir a manhã, minuto a minuto, e explicar como o sal foi parar ali.

## Como começar

1. Baixe o arquivo [caso04.db](caso04.db).
2. Abra-o no [DB Browser for SQLite](https://sqlitebrowser.org/). Use uma versão recente, porque as funções deste caso não existem nas muito antigas.
3. Rode uma consulta de teste:

```sql
SELECT * FROM funcionarios;
```

Se apareceram cinco pessoas, está tudo pronto.

Os comandos novos são explicados na [aula deste caso](aula.md). Se você já os conhece, siga só por este guia.

> Não abra o `gabarito.md` nem o `gerar_banco.py` antes de terminar: os dois contam o final.

## Os dados

Os horários estão no formato `AAAA-MM-DD HH:MM`. Todas as quantidades estão em gramas, exceto as de leite e óleo, em mililitros.

| Tabela | O que contém | Colunas |
|---|---|---|
| `funcionarios` | A equipe | `id`, `nome`, `cargo` |
| `aparelhos` | Os aparelhos ligados ao sistema | `id`, `nome` |
| `alteracoes` | O histórico da receita de pão de queijo | `id`, `aparelho_id`, `sequencia`, `horario`, `funcionario_id`, `ingrediente`, `quantidade` (o novo valor) |
| `alarmes` | O alarme do forno, anotado por cada aparelho | `id`, `toque`, `aparelho_id`, `sequencia`, `horario` |
| `estoque` | Entradas e saídas da despensa, medidas pela balança | `id`, `horario`, `ingrediente`, `quantidade` (negativa nas saídas), `uso` |
| `depoimentos` | O que as pessoas contaram | `id`, `funcionario_id`, `texto` |

Como funciona:

- **`horario`** é a hora marcada no relógio do próprio aparelho. No estoque, é a do relógio da balança.
- **`sequencia`** é um contador de cada aparelho. A cada alteração ou alarme, ele aumenta 1, seja qual for a hora marcada.
- **`toque`** identifica cada vez que o alarme do forno soou. O mesmo toque chega a todos os aparelhos no mesmo instante.
- **O histórico é ordenado por `horario`.** Vale a alteração mais recente de cada ingrediente.

## As missões

As missões 1 a 6 têm uma dica cada. As três últimas não têm nenhuma.

### Missão 1: a cena (revisão)

Leia os depoimentos. Depois, mostre as alterações do sal com o nome de quem fez cada uma. Quanto sal o estoque registra na massa das 7h05?

<details>
<summary>Dica</summary>

São três consultas simples. No estoque, filtre pelo ingrediente e pelo horário.
</details>

### Missão 2: a receita das 7h05

Segundo o histórico, qual era o valor em vigor de **cada** ingrediente às 7h05 de sábado, e quem o definiu? Use uma consulta só. O sal bate com o estoque?

<details>
<summary>Dica</summary>

Numere as alterações de cada ingrediente, da mais recente para a mais antiga, com `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ... DESC)`. Depois, fique com a número 1.
</details>

### Missão 3: antes e depois

Para cada alteração de sábado, mostre o valor anterior ao lado do novo. O que foi feito com o sal que não foi feito com os outros ingredientes?

<details>
<summary>Dica</summary>

`LAG(quantidade) OVER (PARTITION BY ingrediente ORDER BY horario)`. Calcule o `LAG` sobre a semana toda e filtre o sábado depois.
</details>

### Missão 4: a balança é confiável?

Mostre o saldo de sal depois de cada movimento. Compare o saldo final com o que Lia encontrou no pote.

<details>
<summary>Dica</summary>

`SUM(quantidade) OVER (ORDER BY horario)` soma todas as linhas até a atual.
</details>

### Missão 5: o tempo não volta

Para cada aparelho, junte alterações e alarmes na ordem do contador e compare cada horário com o anterior. Encontre algo impossível.

<details>
<summary>Dica</summary>

Una as duas tabelas com `UNION ALL`. Use `LAG(horario)`, separando por aparelho e ordenando por `sequencia`.
</details>

### Missão 6: acerte os relógios

Use os toques do alarme para medir a diferença, em minutos, entre o tablet e o forno. Ela é sempre a mesma?

<details>
<summary>Dica</summary>

Una `alarmes` com ela mesma pelo `toque`. `strftime('%s', horario)` converte um horário em segundos.
</details>

### Missão 7: a ordem verdadeira

Corrija os horários e refaça a Missão 3 para o sal. Justifique quais registros você corrigiu e quais deixou como estavam.

### Missão 8: a prova

Uma boa correção precisa explicar **todas** as massas de pão de queijo da semana, e não só a do sábado. Compare o sal usado em cada uma com o valor em vigor na receita naquele momento.

### Missão 9: a linha do tempo

Reúna em uma única lista, na ordem verdadeira, tudo o que aconteceu com o sal do pão de queijo no sábado, com os toques do alarme como referência.

## Sua conclusão

Copie o modelo e responda com as suas palavras:

```text
O que aconteceu com o sal, em ordem:
Por que o histórico contava outra história:
Quais registros corrigi, em quanto e por quê:
Como sei que a minha correção está certa:
O que cada depoimento acerta, erra ou deixa em aberto:
Minha confiança (baixa, média ou alta) e por quê:
O que os dados não mostram:
O que a padaria deveria mudar:
```

Terminou? Compare com o [gabarito comentado](gabarito.md) e descubra o final da história.

---

Personagens, padaria e dados são fictícios.
