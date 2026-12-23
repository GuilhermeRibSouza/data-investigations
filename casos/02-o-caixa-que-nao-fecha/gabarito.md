# Gabarito do Caso 02

> **Pare aqui se ainda não escreveu a sua conclusão.** Este arquivo conta o final.

As consultas abaixo são um caminho possível. Se a sua é diferente e chega ao mesmo resultado, ela também está certa.

## Missão 1: ouça a vizinhança

```sql
SELECT b.nome AS barraca, v.nome AS responsavel
FROM barracas AS b
JOIN voluntarios AS v ON v.id = b.responsavel_id;
```

| barraca | responsavel |
|---|---|
| Pastel | Duda Martins |
| Bebidas | Nando Alves |
| Milho | Ivone Reis |
| Doces | Paulo Siqueira |
| Pescaria | Tainá Lopes |

```sql
SELECT v.nome, d.texto
FROM depoimentos AS d
JOIN voluntarios AS v ON v.id = d.voluntario_id;
```

São sete depoimentos. O da bicicleta chama atenção, mas não traz informação sobre o caixa. O de Rafa parece só um detalhe técnico, e é o mais importante.

## Missão 2: quanto entrou?

```sql
SELECT b.nome, f.dinheiro_contado + f.pix_recebido AS recebido
FROM fechamentos AS f
JOIN barracas AS b ON b.id = f.barraca_id
ORDER BY recebido DESC;
```

| nome | recebido |
|---|---|
| Pastel | 1590 |
| Bebidas | 1366 |
| Milho | 726 |
| Doces | 662 |
| Pescaria | 634 |

```sql
SELECT SUM(dinheiro_contado + pix_recebido) AS recebido
FROM fechamentos;
```

| recebido |
|---|
| 4978 |

## Missão 3: refaça o relatório

```sql
SELECT b.nome, SUM(v.valor) AS relatorio
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
LEFT JOIN pagamentos AS p ON p.venda_id = v.id
GROUP BY b.nome
ORDER BY relatorio DESC;
```

| nome | relatorio |
|---|---|
| Pastel | 1920 |
| Bebidas | 1432 |
| Milho | 758 |
| Pescaria | 684 |
| Doces | 670 |

Subtraindo o recebido, as diferenças são: Pastel R$ 330, Bebidas R$ 66, Pescaria R$ 50, Milho R$ 32 e Doces R$ 8. O total é R$ 486, igual ao do relatório.

Chegar ao mesmo número não prova que ele está certo. **Repetimos a mesma consulta, então repetimos também os erros dela.**

## Missão 4: conte as linhas

```sql
SELECT COUNT(*) AS linhas, COUNT(DISTINCT v.id) AS vendas
FROM vendas AS v
LEFT JOIN pagamentos AS p ON p.venda_id = v.id;
```

| linhas | vendas |
|---|---|
| 316 | 301 |

São 15 linhas a mais do que vendas. Alguma coisa foi somada mais de uma vez.

## Missão 5: o que se repete?

```sql
SELECT v.id, b.nome, v.valor, COUNT(*) AS pagamentos
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
JOIN pagamentos AS p ON p.venda_id = v.id
GROUP BY v.id, b.nome, v.valor
HAVING COUNT(*) > 1
ORDER BY b.nome, v.id;
```

| id | nome | valor | pagamentos |
|---|---|---|---|
| 35 | Bebidas | 22 | 2 |
| 152 | Bebidas | 18 | 2 |
| 200 | Milho | 16 | 2 |
| 275 | Milho | 14 | 2 |
| 30 | Pastel | 36 | 2 |
| 38 | Pastel | 38 | 2 |
| 44 | Pastel | 24 | 2 |
| 57 | Pastel | 28 | 2 |
| 75 | Pastel | 38 | 2 |
| 133 | Pastel | 40 | 2 |
| 209 | Pastel | 34 | 2 |
| 225 | Pastel | 32 | 2 |
| 242 | Pastel | 30 | 2 |
| 219 | Pescaria | 24 | 2 |
| 255 | Pescaria | 26 | 2 |

Quinze vendas foram pagas em duas partes. Ao unir as tabelas, cada uma virou duas linhas, e o valor **inteiro** entrou duas vezes na soma. Nove delas são da barraca de pastel.

Sem o `JOIN`, a repetição desaparece:

```sql
SELECT SUM(valor) AS sem_repeticao
FROM vendas;
```

| sem_repeticao |
|---|
| 5044 |

A repetição acrescentou 5464 − 5044 = **R$ 420**.

**E se o cliente tiver pagado duas vezes?** Vale descartar essa hipótese. Compare o valor de cada venda com a soma dos seus pagamentos:

```sql
SELECT v.id, v.valor, SUM(p.valor) AS pago, COUNT(DISTINCT p.forma) AS formas
FROM vendas AS v
JOIN pagamentos AS p ON p.venda_id = v.id
GROUP BY v.id, v.valor
HAVING COUNT(*) > 1
ORDER BY v.id;
```

As três primeiras das 15 linhas:

| id | valor | pago | formas |
|---|---|---|---|
| 30 | 36 | 36 | 2 |
| 35 | 22 | 22 | 2 |
| 38 | 38 | 38 | 2 |

Nas 15 vendas, `pago` é igual a `valor`, e há sempre uma parte em Pix e outra em dinheiro. Ninguém foi cobrado em dobro: a repetição só existe na consulta do relatório.

## Missão 6: vendas sem pagamento

```sql
SELECT v.id, b.nome, v.valor, v.situacao
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
LEFT JOIN pagamentos AS p ON p.venda_id = v.id
WHERE p.id IS NULL
ORDER BY v.id;
```

| id | nome | valor | situacao |
|---|---|---|---|
| 117 | Pastel | 14 | cancelada |
| 199 | Doces | 10 | cancelada |
| 300 | Bebidas | 14 | cancelada |
| 301 | Pastel | 10 | cancelada |

Todas foram canceladas. Ninguém pagou por elas, mas o relatório as contou: **R$ 48**.

## Missão 7: separe as situações

```sql
SELECT b.nome,
       SUM(CASE WHEN v.situacao = 'concluída' THEN v.valor ELSE 0 END) AS concluidas,
       SUM(CASE WHEN v.situacao = 'cancelada' THEN v.valor ELSE 0 END) AS canceladas
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
GROUP BY b.nome
ORDER BY b.nome;
```

| nome | concluidas | canceladas |
|---|---|---|
| Bebidas | 1378 | 14 |
| Doces | 660 | 10 |
| Milho | 728 | 0 |
| Pastel | 1596 | 24 |
| Pescaria | 634 | 0 |

## Missão 8: o relatório correto

```sql
SELECT b.nome,
       SUM(v.valor) AS vendido,
       f.dinheiro_contado + f.pix_recebido AS recebido,
       SUM(v.valor) - (f.dinheiro_contado + f.pix_recebido) AS diferenca
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
JOIN fechamentos AS f ON f.barraca_id = b.id
WHERE v.situacao = 'concluída'
GROUP BY b.nome, f.dinheiro_contado, f.pix_recebido
ORDER BY diferenca DESC;
```

| nome | vendido | recebido | diferenca |
|---|---|---|---|
| Bebidas | 1378 | 1366 | 12 |
| Pastel | 1596 | 1590 | 6 |
| Milho | 728 | 726 | 2 |
| Pescaria | 634 | 634 | 0 |
| Doces | 660 | 662 | -2 |

A diferença total cai de R$ 486 para **R$ 18**. A maior nem está mais no pastel. Em Doces, o sinal negativo indica que sobraram R$ 2.

## Missão 9: o que sobrou

```sql
SELECT b.nome,
       SUM(CASE WHEN p.forma = 'dinheiro' THEN p.valor ELSE 0 END) AS dinheiro_registrado,
       f.dinheiro_contado,
       SUM(CASE WHEN p.forma = 'pix' THEN p.valor ELSE 0 END) AS pix_registrado,
       f.pix_recebido
FROM pagamentos AS p
JOIN vendas AS v ON v.id = p.venda_id
JOIN barracas AS b ON b.id = v.barraca_id
JOIN fechamentos AS f ON f.barraca_id = b.id
GROUP BY b.nome, f.dinheiro_contado, f.pix_recebido
ORDER BY b.nome;
```

| nome | dinheiro_registrado | dinheiro_contado | pix_registrado | pix_recebido |
|---|---|---|---|---|
| Bebidas | 596 | 584 | 782 | 782 |
| Doces | 300 | 302 | 360 | 360 |
| Milho | 234 | 232 | 494 | 494 |
| Pastel | 600 | 594 | 996 | 996 |
| Pescaria | 314 | 314 | 320 | 320 |

O Pix bate em todas as barracas. A diferença está só no dinheiro, espalhada em valores pequenos, e em uma barraca sobrou. Isso combina com erros de troco, mas não prova que foram eles.

No pastel, faltaram R$ 6. Igor assumiu a barraca às 20h, mas houve um único fechamento, no fim da festa. Por isso, os dados não dizem se a diferença surgiu no período de Duda ou no de Igor.

## Conclusão modelo

> **De onde vêm os R$ 486:**
>
> | Parte | Valor | Confiança |
> |---|---|---|
> | Vendas pagas em duas partes e somadas em dobro | R$ 420 | Alta |
> | Vendas canceladas que entraram no total | R$ 48 | Alta |
> | Diferença no dinheiro, talvez por erro de troco | R$ 18 | Baixa quanto à causa |
>
> **Evidências:** o relatório soma 15 linhas a mais do que as vendas existentes; 15 vendas têm dois pagamentos, que somam exatamente o valor de cada uma; as quatro vendas sem pagamento estão canceladas; o Pix confere em todas as barracas.
>
> **Por que o pastel parecia suspeito:** nove das 15 vendas repetidas são de lá. Os pedidos eram maiores, e Duda contou que famílias juntavam Pix com dinheiro.
>
> **O que os dados não mostram:** a causa dos R$ 18, em que turno do pastel surgiram os R$ 6 e qualquer venda que não tenha sido registrada. A bicicleta não aparece em nenhuma tabela e não é evidência de nada.
>
> **O que eu diria no grupo:** "O relatório tinha um erro de cálculo. A diferença real é de R$ 18, espalhada pelas barracas, e não aponta para ninguém."

## Epílogo

Rafa corrigiu o relatório, pediu desculpas a Duda e prometeu nunca mais fazer contas depois da meia-noite. Zeca apagou o comentário sobre a bicicleta e, na semana seguinte, pediu uma volta nela.

Os R$ 18 foram anotados como "diferença sem explicação". Para a próxima festa, Célia já separou um pote com notas pequenas para o troco.

## O que levar deste caso

- **Um número pronto também precisa ser investigado.** Pergunte como ele foi calculado.
- **Consulta sem erro não é consulta certa.** O banco respondeu exatamente o que foi pedido, mas a pergunta estava errada.
- **Antes de somar, pergunte o que cada linha representa.** Depois do `JOIN`, cada linha deixou de ser uma venda e passou a ser um pagamento.
- **Conte antes e depois do `JOIN`.** Se o número de linhas mudou, descubra o motivo.
- **Uma diferença pequena sem explicação pode ficar sem explicação.** É melhor registrá-la do que inventar uma causa.
