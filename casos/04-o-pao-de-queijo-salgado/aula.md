# Aula do Caso 04: o que veio antes?

Esta aula ensina as **funções de janela**, que comparam uma linha com as vizinhas. Você já precisa conhecer subconsultas, `UNION ALL` e `WITH`. Se precisar relembrar, volte à [aula do Caso 03](../03-os-leitores-fantasmas/aula.md).

**Como estudar:**
- Deixe esta aula e o [guia do caso](README.md) abertos lado a lado. As missões completas estão no guia.
- Antes de cada consulta, diga em voz alta: "quero comparar **o quê**, dentro de **qual grupo**, em **qual ordem**?"
- Não abra o `gabarito.md` nem o `gerar_banco.py` antes do fim: os dois contam o final.

## Etapa 1: a cena

Leia a história e siga a parte "Como começar" do [guia do caso](README.md). Leia com atenção como funcionam `horario`, `sequencia` e `toque`.

**Agora no caso:** faça a **Missão 1**.

> **Pergunta de investigador:** quais fontes você tem sobre o mesmo fato? Elas dependem uma da outra?

## Etapa 2: numerar linhas

`GROUP BY` junta várias linhas em uma. Uma **função de janela** faz a conta e mantém todas as linhas. O que a identifica é a palavra `OVER`:

```sql
SELECT horario, ingrediente, quantidade,
       ROW_NUMBER() OVER (PARTITION BY ingrediente ORDER BY horario) AS ordem
FROM alteracoes
WHERE ingrediente IN ('queijo', 'leite')
  AND horario < '2026-08-07 00:00'
ORDER BY ingrediente, horario;
```

| horario | ingrediente | quantidade | ordem |
|---|---|---|---|
| 2026-08-03 09:11 | leite | 500 | 1 |
| 2026-08-06 10:40 | leite | 480 | 2 |
| 2026-08-06 14:15 | leite | 500 | 3 |
| 2026-08-03 09:12 | queijo | 350 | 1 |
| 2026-08-04 10:05 | queijo | 400 | 2 |

- `ROW_NUMBER()` numera as linhas.
- `PARTITION BY ingrediente` recomeça a contagem em cada ingrediente.
- O `ORDER BY` dentro do `OVER` define a ordem da numeração. O do final só organiza o resultado na tela.

Com `DESC` dentro do `OVER`, o número 1 passa a ser a linha **mais recente** de cada grupo. É a forma clássica de achar "a última versão de cada coisa".

Um detalhe: o `WHERE` é aplicado **antes** das janelas, então não pode usar o resultado delas. Calcule a janela em uma etapa do `WITH` e filtre na seguinte.

**Treino 1.** Mostre o último movimento de cada ingrediente em `estoque` até o fim de quinta-feira, 6 de agosto.

<details>
<summary>Ver resposta</summary>

```sql
WITH numerados AS (
    SELECT ingrediente, horario, quantidade,
           ROW_NUMBER() OVER (PARTITION BY ingrediente ORDER BY horario DESC) AS ordem
    FROM estoque
    WHERE horario < '2026-08-07 00:00'
)
SELECT ingrediente, horario, quantidade
FROM numerados
WHERE ordem = 1
ORDER BY ingrediente;
```

| ingrediente | horario | quantidade |
|---|---|---|
| polvilho | 2026-08-06 13:00 | -1000 |
| queijo | 2026-08-06 13:00 | -400 |
| sal | 2026-08-06 13:00 | -22 |
</details>

**Agora no caso:** faça a **Missão 2**. O resultado deve ter cinco linhas.

> **Pergunta de investigador:** se duas fontes discordam, o que precisa ser verdade para cada uma delas estar certa?

## Etapa 3: olhar para trás e para a frente

`LAG` traz o valor da linha anterior, e `LEAD`, o da seguinte:

```sql
SELECT horario, quantidade,
       LAG(quantidade) OVER (ORDER BY horario) AS anterior,
       LEAD(quantidade) OVER (ORDER BY horario) AS seguinte
FROM alteracoes
WHERE ingrediente = 'leite'
  AND horario < '2026-08-07 00:00'
ORDER BY horario;
```

| horario | quantidade | anterior | seguinte |
|---|---|---|---|
| 2026-08-03 09:11 | 500 | NULL | 480 |
| 2026-08-06 10:40 | 480 | 500 | 500 |
| 2026-08-06 14:15 | 500 | 480 | NULL |

A primeira linha não tem anterior, e a última não tem seguinte. Por isso aparece `NULL`.

Cuidado: `LAG` só enxerga as linhas que passaram pelo `WHERE`. Se você filtrar o sábado cedo demais, o primeiro valor do dia ficará sem anterior.

**Treino 2.** Nas saídas de queijo para pão de queijo, mostre quanto cada uma mudou em relação à anterior.

<details>
<summary>Ver resposta</summary>

```sql
SELECT horario, quantidade,
       quantidade - LAG(quantidade) OVER (ORDER BY horario) AS mudanca
FROM estoque
WHERE ingrediente = 'queijo'
  AND uso = 'pão de queijo'
ORDER BY horario;
```

| horario | quantidade | mudanca |
|---|---|---|
| 2026-08-03 13:00 | -350 | NULL |
| 2026-08-04 13:00 | -400 | -50 |
| 2026-08-05 13:00 | -400 | 0 |
| 2026-08-06 13:00 | -400 | 0 |
| 2026-08-07 13:00 | -400 | 0 |
| 2026-08-07 17:00 | -400 | 0 |
| 2026-08-08 07:05 | -800 | -400 |
| 2026-08-08 08:02 | -800 | 0 |

As saídas são negativas, então uma mudança negativa indica que o consumo aumentou.
</details>

**Agora no caso:** faça a **Missão 3**.

> **Pergunta de investigador:** as mudanças que você vê combinam com o que cada pessoa diz ter feito?

## Etapa 4: acumular

Com `OVER (ORDER BY ...)`, `SUM` vira um total acumulado: soma da primeira linha até a atual.

```sql
SELECT horario, quantidade,
       SUM(quantidade) OVER (ORDER BY horario) AS saldo
FROM estoque
WHERE ingrediente = 'polvilho'
  AND horario < '2026-08-06 00:00'
ORDER BY horario;
```

| horario | quantidade | saldo |
|---|---|---|
| 2026-08-03 08:00 | 15000 | 15000 |
| 2026-08-03 13:00 | -1000 | 14000 |
| 2026-08-04 13:00 | -1000 | 13000 |
| 2026-08-05 13:00 | -1000 | 12000 |

Um cuidado: linhas empatadas no `ORDER BY` são somadas juntas e recebem o mesmo saldo. Se houver empates, acrescente o `id`: `ORDER BY horario, id`.

**Treino 3.** Mostre o saldo de polvilho e o de queijo ao fim de cada movimento de terça-feira, 4 de agosto, em uma única consulta.

<details>
<summary>Ver resposta</summary>

```sql
WITH saldos AS (
    SELECT horario, ingrediente,
           SUM(quantidade) OVER (PARTITION BY ingrediente ORDER BY horario) AS saldo
    FROM estoque
)
SELECT ingrediente, horario, saldo
FROM saldos
WHERE ingrediente IN ('polvilho', 'queijo')
  AND date(horario) = '2026-08-04'
ORDER BY ingrediente;
```

| ingrediente | horario | saldo |
|---|---|---|
| polvilho | 2026-08-04 13:00 | 13000 |
| queijo | 2026-08-04 13:00 | 5250 |

O filtro do dia vem depois da soma. Se viesse antes, o saldo ignoraria a segunda-feira.
</details>

**Agora no caso:** faça a **Missão 4**.

> **Pergunta de investigador:** o que você usou para confirmar a balança veio dela mesma ou de outra fonte?

## Etapa 5: a ordem que não depende do relógio

Até aqui, você ordenou por `horario`. Mas uma janela aceita **qualquer** ordem. Quando existe um contador, dá para verificar se o relógio anda junto com ele.

**Treino 4.** Nos alarmes do forno (aparelho 3), mostre cada horário ao lado do anterior, na ordem de `sequencia`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT sequencia,
       LAG(horario) OVER (ORDER BY sequencia) AS anterior,
       horario
FROM alarmes
WHERE aparelho_id = 3
ORDER BY sequencia;
```

| sequencia | anterior | horario |
|---|---|---|
| 1 | NULL | 2026-08-07 13:30 |
| 2 | 2026-08-07 13:30 | 2026-08-07 16:30 |
| 3 | 2026-08-07 16:30 | 2026-08-08 05:30 |
| 4 | 2026-08-08 05:30 | 2026-08-08 06:10 |
| 5 | 2026-08-08 06:10 | 2026-08-08 06:50 |
| 6 | 2026-08-08 06:50 | 2026-08-08 07:30 |
| 7 | 2026-08-08 07:30 | 2026-08-08 08:10 |

No forno, o horário sempre aumenta junto com o contador, como deveria ser.
</details>

**Agora no caso:** faça a **Missão 5**. O resultado deve ter uma linha.

> **Pergunta de investigador:** o que você encontrou diz qual dos dois horários está errado?

## Etapa 6: contas com horários

Não dá para subtrair dois textos como `'10:30'` e `'09:50'`. Primeiro, `strftime('%s', horario)` converte cada um em segundos. Depois, divida por 60 para ter minutos:

```sql
SELECT (strftime('%s', '2026-08-01 10:30') - strftime('%s', '2026-08-01 09:50')) / 60 AS minutos;
```

| minutos |
|---|
| 40 |

Para somar ou subtrair tempo de um horário, passe um ajuste. O formato no começo mantém o resultado igual ao das tabelas:

```sql
SELECT strftime('%Y-%m-%d %H:%M', '2026-08-01 10:30', '-15 minutes') AS antes,
       strftime('%Y-%m-%d %H:%M', '2026-08-01 23:50', '+20 minutes') AS depois;
```

| antes | depois |
|---|---|
| 2026-08-01 10:15 | 2026-08-02 00:10 |

### Unir uma tabela com ela mesma

Para comparar linhas da mesma tabela, use-a duas vezes com apelidos diferentes. Aqui, o computador (1) e a balança (4) no mesmo toque:

```sql
SELECT a.toque, a.horario AS computador, b.horario AS balanca
FROM alarmes AS a
JOIN alarmes AS b ON b.toque = a.toque
WHERE a.aparelho_id = 1
  AND b.aparelho_id = 4
ORDER BY a.toque
LIMIT 3;
```

| toque | computador | balanca |
|---|---|---|
| 1 | 2026-08-07 13:30 | 2026-08-07 13:30 |
| 2 | 2026-08-07 16:30 | 2026-08-07 16:30 |
| 3 | 2026-08-08 05:30 | 2026-08-08 05:30 |

**Treino 5.** Quantos minutos se passaram entre cada toque do forno e o seguinte, no sábado? Use `LEAD`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT toque, horario,
       (strftime('%s', LEAD(horario) OVER (ORDER BY toque)) - strftime('%s', horario)) / 60 AS ate_o_proximo
FROM alarmes
WHERE aparelho_id = 3
  AND horario >= '2026-08-08 00:00'
ORDER BY toque;
```

| toque | horario | ate_o_proximo |
|---|---|---|
| 3 | 2026-08-08 05:30 | 40 |
| 4 | 2026-08-08 06:10 | 40 |
| 5 | 2026-08-08 06:50 | 40 |
| 6 | 2026-08-08 07:30 | 40 |
| 7 | 2026-08-08 08:10 | NULL |
</details>

**Agora no caso:** faça a **Missão 6**. O resultado deve ter sete linhas.

> **Pergunta de investigador:** como saber qual dos dois relógios está errado? Quem poderia desempatar?

## Etapa 7: corrigir e provar

Daqui em diante, as missões não têm dicas. Antes de corrigir, responda por escrito:

1. Quais registros têm problema, e como você sabe onde ele começa e termina?
2. O que acontece se você corrigir registros a mais? E a menos?
3. Que dado independente pode confirmar a correção?

Um lembrete útil: `CASE` pode ser usado para alterar só parte das linhas, e uma etapa do `WITH` pode guardar os dados corrigidos para as seguintes.

**Agora no caso:** faça as **Missões 7, 8 e 9**. A Missão 8 deve trazer oito linhas.

<details>
<summary>Só abra depois da Missão 8: por que testar na semana inteira?</summary>

Se você ajusta uma correção olhando para um único caso, ela sempre explica aquele caso. Isso não prova muito.

O teste de verdade é aplicá-la a dados que você **não** usou para criá-la. Se ela também funciona neles, ganha força. Se quebra algo que antes estava certo, há um erro na correção.
</details>

## Etapa 8: o veredito

Copie o modelo de conclusão do [guia do caso](README.md) e responda com as suas palavras. Antes de terminar, confira se:

- [ ] a sua linha do tempo está na ordem real, e não na registrada;
- [ ] você justificou onde a correção começa e onde termina;
- [ ] a receita e o estoque concordam nas oito massas;
- [ ] você comparou cada depoimento com os dados;
- [ ] você disse o que ficou em aberto, sem escolher um lado por simpatia;
- [ ] você separou o que aconteceu da intenção de quem fez.

Tudo marcado? Abra o [gabarito comentado](gabarito.md) e descubra o final da história.

## Treinos extras (opcionais)

**Extra 1 (revisão do Caso 03).** Liste os ingredientes que aparecem em `alteracoes` e nunca aparecem em `estoque`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT DISTINCT ingrediente
FROM alteracoes
WHERE ingrediente NOT IN (SELECT ingrediente FROM estoque)
ORDER BY ingrediente;
```

| ingrediente |
|---|
| leite |
| óleo |
</details>

**Extra 2.** Qual foi a primeira alteração da semana feita por cada funcionário?

<details>
<summary>Ver resposta</summary>

```sql
WITH numeradas AS (
    SELECT funcionario_id, horario, ingrediente,
           ROW_NUMBER() OVER (PARTITION BY funcionario_id ORDER BY horario) AS ordem
    FROM alteracoes
)
SELECT f.nome, n.horario, n.ingrediente
FROM numeradas AS n
JOIN funcionarios AS f ON f.id = n.funcionario_id
WHERE n.ordem = 1
ORDER BY n.horario;
```

| nome | horario | ingrediente |
|---|---|---|
| Mirtes Azevedo | 2026-08-03 09:10 | polvilho |
| Lia Monteiro | 2026-08-05 11:20 | sal |
| Jonas Prado | 2026-08-06 10:40 | leite |
</details>

**Extra 3.** Qual porcentagem de todo o queijo gasto na semana cada massa consumiu? Um `SUM` com `OVER ()`, sem nada dentro, soma todas as linhas.

<details>
<summary>Ver resposta</summary>

```sql
SELECT horario, -quantidade AS gramas,
       ROUND(100.0 * quantidade / SUM(quantidade) OVER (), 1) AS porcentagem
FROM estoque
WHERE ingrediente = 'queijo'
  AND quantidade < 0
ORDER BY horario;
```

| horario | gramas | porcentagem |
|---|---|---|
| 2026-08-03 13:00 | 350 | 8.9 |
| 2026-08-04 13:00 | 400 | 10.1 |
| 2026-08-05 13:00 | 400 | 10.1 |
| 2026-08-06 13:00 | 400 | 10.1 |
| 2026-08-07 13:00 | 400 | 10.1 |
| 2026-08-07 17:00 | 400 | 10.1 |
| 2026-08-08 07:05 | 800 | 20.3 |
| 2026-08-08 08:02 | 800 | 20.3 |

O `100.0`, com ponto, evita que o SQLite faça uma divisão inteira e descarte as casas decimais.
</details>

## Resumo dos comandos

| Para | Use |
|---|---|
| Numerar linhas em cada grupo | `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` |
| Pegar o valor da linha anterior | `LAG(coluna) OVER (...)` |
| Pegar o valor da linha seguinte | `LEAD(coluna) OVER (...)` |
| Calcular um total acumulado | `SUM(coluna) OVER (ORDER BY ...)` |
| Calcular o total geral em cada linha | `SUM(coluna) OVER ()` |
| Converter um horário em segundos | `strftime('%s', horario)` |
| Somar ou subtrair minutos | `strftime(formato, horario, '-10 minutes')` |
| Filtrar pelo resultado de uma janela | Uma etapa no `WITH` e o `WHERE` na seguinte |
