# Aula do Caso 02: de onde veio esse número?

Esta aula ensina os comandos novos do caso. Você já precisa conhecer `WHERE`, `JOIN` e `GROUP BY`. Se precisar relembrar, volte à [aula do Caso 01](../01-o-sumico-no-armazem/aula.md).

**Como estudar:**
- Deixe esta aula e o [guia do caso](README.md) abertos lado a lado. As missões completas e as dicas estão no guia.
- Digite as consultas em vez de copiar.
- Não abra o `gabarito.md` nem o `gerar_banco.py` antes do fim: os dois contam o final.

## Etapa 1: as versões

Leia a história e siga a parte "Como começar" do [guia do caso](README.md).

Um lembrete: `JOIN` une duas tabelas por uma coluna em comum. Aqui, `barracas.responsavel_id` e `depoimentos.voluntario_id` apontam para `voluntarios.id`.

**Agora no caso:** faça a **Missão 1**. São cinco barracas e sete depoimentos.

> **Pergunta de investigador:** quais depoimentos falam do dinheiro da festa e quais são só comentário?

## Etapa 2: somar

`COUNT` conta linhas. `SUM` soma os valores de uma coluna:

```sql
SELECT COUNT(*) AS vendas, SUM(valor) AS total
FROM vendas
WHERE horario < '2026-06-20 17:00';
```

| vendas | total |
|---|---|
| 51 | 752 |

Também dá para fazer contas com colunas da mesma linha, como `coluna_a + coluna_b` ou `coluna_a - coluna_b`. O `SUM` trabalha na vertical, juntando linhas. O `+` trabalha na horizontal, dentro de cada linha.

**Treino 1.** Qual é o total dos pagamentos feitos em Pix?

<details>
<summary>Ver resposta</summary>

```sql
SELECT SUM(valor) AS total_pix
FROM pagamentos
WHERE forma = 'pix';
```

| total_pix |
|---|
| 2952 |
</details>

**Agora no caso:** faça a **Missão 2**. O total da festa deve ser igual ao valor recebido que aparece na história.

## Etapa 3: refazer a conta

`SUM` também funciona com `GROUP BY`, e uma consulta pode ter mais de um `JOIN`.

**Treino 2.** Quanto cada barraca vendeu das 19:00 às 19:59? Mostre o nome da barraca.

<details>
<summary>Ver resposta</summary>

```sql
SELECT b.nome, SUM(v.valor) AS total
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
WHERE v.horario BETWEEN '2026-06-20 19:00' AND '2026-06-20 19:59'
GROUP BY b.nome
ORDER BY total DESC;
```

| nome | total |
|---|---|
| Bebidas | 206 |
| Pastel | 196 |
| Milho | 140 |
| Pescaria | 90 |
| Doces | 90 |
</details>

**Agora no caso:** faça a **Missão 3**. A consulta do relatório usa `LEFT JOIN`, que você verá na Etapa 5. Por enquanto, mantenha essa linha como está.

Pare e escreva: onde está o problema, e quem você investigaria primeiro?

> **Pergunta de investigador:** você chegou ao mesmo total do relatório. Isso prova que ele está certo?

## Etapa 4: contar direito

### Contar sem repetir

`COUNT(*)` conta todas as linhas. `COUNT(DISTINCT coluna)` conta só os valores diferentes:

```sql
SELECT COUNT(*) AS vendas, COUNT(DISTINCT barraca_id) AS barracas
FROM vendas
WHERE horario < '2026-06-20 17:00';
```

| vendas | barracas |
|---|---|
| 51 | 5 |

Foram várias vendas, mas de poucas barracas diferentes.

**Treino 3.** Em quantas horas diferentes do dia houve vendas? Lembre que `strftime('%H', horario)` extrai a hora.

<details>
<summary>Ver resposta</summary>

```sql
SELECT COUNT(DISTINCT strftime('%H', horario)) AS horas
FROM vendas;
```

| horas |
|---|
| 6 |
</details>

**Agora no caso:** faça a **Missão 4**.

### Filtrar grupos

`WHERE` filtra linhas **antes** de agrupar. `HAVING` filtra os grupos **depois** de contar ou somar:

```sql
SELECT b.nome, COUNT(*) AS vendas
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
GROUP BY b.nome
HAVING COUNT(*) > 60;
```

| nome | vendas |
|---|---|
| Bebidas | 85 |
| Pastel | 69 |

**Treino 4.** Em quais horas houve mais de 50 vendas?

<details>
<summary>Ver resposta</summary>

```sql
SELECT strftime('%H', horario) AS hora, COUNT(*) AS vendas
FROM vendas
GROUP BY hora
HAVING COUNT(*) > 50
ORDER BY hora;
```

| hora | vendas |
|---|---|
| 16 | 51 |
| 18 | 56 |
| 20 | 62 |
</details>

**Agora no caso:** faça a **Missão 5**.

<details>
<summary>Só abra depois da Missão 5: o que cada linha representa?</summary>

Imagine uma compra de R$ 100 paga com dois cartões. Na tabela de compras, ela é uma linha. Na de pagamentos, são duas. Ao unir as tabelas, o resultado fica assim:

| compra | valor da compra | valor do pagamento |
|---|---|---|
| 1 | 100 | 70 |
| 1 | 100 | 30 |

Se você somar o valor da compra, terá 200. Cada linha deixou de representar uma compra e passou a representar um pagamento.

Antes de usar `SUM` depois de um `JOIN`, complete a frase: "cada linha deste resultado é um(a) ___". Se a resposta não combina com o que você quer somar, a conta sairá errada.
</details>

> **Pergunta de investigador:** o que você acaba de descobrir muda a sua suspeita da Etapa 3?

## Etapa 5: procurar quem não tem par

`JOIN` mostra só as linhas que têm par nas duas tabelas. `LEFT JOIN` mantém **todas** as linhas da primeira tabela e preenche com `NULL` quando não há par:

```sql
SELECT v.nome, b.nome AS barraca
FROM voluntarios AS v
LEFT JOIN barracas AS b ON b.responsavel_id = v.id
ORDER BY v.id
LIMIT 3;
```

| nome | barraca |
|---|---|
| Célia Duarte | NULL |
| Duda Martins | Pastel |
| Nando Alves | Bebidas |

Célia não é responsável por nenhuma barraca, por isso aparece `NULL`. Para ver só quem não tem par, filtre com `IS NULL`:

```sql
SELECT v.nome
FROM voluntarios AS v
LEFT JOIN barracas AS b ON b.responsavel_id = v.id
WHERE b.id IS NULL
ORDER BY v.nome;
```

| nome |
|---|
| Célia Duarte |
| Igor Vale |
| Lurdes Pinho |
| Rafa Moura |
| Zeca Brandão |

**Treino 5.** Quais voluntários não deram depoimento?

<details>
<summary>Ver resposta</summary>

```sql
SELECT v.nome
FROM voluntarios AS v
LEFT JOIN depoimentos AS d ON d.voluntario_id = v.id
WHERE d.id IS NULL
ORDER BY v.nome;
```

| nome |
|---|
| Lurdes Pinho |
| Paulo Siqueira |
| Tainá Lopes |
</details>

**Agora no caso:** faça a **Missão 6**. O resultado deve ter quatro linhas.

> **Pergunta de investigador:** essas vendas deveriam estar no total do relatório?

## Etapa 6: separar em colunas

`CASE` escolhe um valor de acordo com uma condição:

```sql
SELECT id, valor,
       CASE WHEN valor >= 20 THEN 'grande' ELSE 'pequena' END AS tamanho
FROM vendas
ORDER BY id
LIMIT 4;
```

| id | valor | tamanho |
|---|---|---|
| 1 | 20 | grande |
| 2 | 16 | pequena |
| 3 | 8 | pequena |
| 4 | 10 | pequena |

Dentro de um `SUM`, ele permite somar só o que interessa. Quem não atende à condição entra como zero:

```sql
SELECT b.nome,
       SUM(CASE WHEN v.horario < '2026-06-20 19:00' THEN 1 ELSE 0 END) AS antes_das_19h,
       SUM(CASE WHEN v.horario >= '2026-06-20 19:00' THEN 1 ELSE 0 END) AS depois
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
GROUP BY b.nome
ORDER BY b.nome;
```

| nome | antes_das_19h | depois |
|---|---|---|
| Bebidas | 46 | 39 |
| Doces | 30 | 26 |
| Milho | 23 | 28 |
| Pastel | 31 | 38 |
| Pescaria | 17 | 23 |

Aqui somamos 1 por venda, ou seja, contamos. Para somar dinheiro, troque o `1` por `v.valor`.

**Treino 6.** Mostre, em uma linha só, o valor total das vendas de até R$ 20 e o das vendas acima de R$ 20.

<details>
<summary>Ver resposta</summary>

```sql
SELECT SUM(CASE WHEN valor <= 20 THEN valor ELSE 0 END) AS ate_20,
       SUM(CASE WHEN valor > 20 THEN valor ELSE 0 END) AS acima_de_20
FROM vendas;
```

| ate_20 | acima_de_20 |
|---|---|
| 2928 | 2116 |
</details>

**Agora no caso:** faça a **Missão 7**.

## Etapa 7: a conta certa

Você já tem tudo de que precisa. Antes de escrever a consulta, responda:

1. O que cada linha deve representar?
2. Quais vendas devem ficar de fora?
3. Alguma tabela do `JOIN` pode repetir as vendas?

**Agora no caso:** faça as **Missões 8 e 9**. As duas devem trazer cinco linhas, uma por barraca.

> **Pergunta de investigador:** toda diferença precisa de um culpado? E de uma explicação?

## Etapa 8: o veredito

Copie o modelo de conclusão do [guia do caso](README.md) e responda com as suas palavras. Antes de terminar, confira se:

- [ ] as partes que você encontrou somam exatamente R$ 486;
- [ ] cada parte tem uma consulta que a sustenta;
- [ ] você explicou por que o pastel parecia suspeito;
- [ ] você separou o que está provado do que é só provável;
- [ ] você citou pelo menos uma coisa que os dados não mostram.

Tudo marcado? Abra o [gabarito comentado](gabarito.md) e descubra o final da história.

## Treinos extras (opcionais)

**Extra 1 (revisão do Caso 01).** Quais voluntários têm a letra `z` no nome?

<details>
<summary>Ver resposta</summary>

```sql
SELECT nome
FROM voluntarios
WHERE nome LIKE '%z%';
```

| nome |
|---|
| Zeca Brandão |
</details>

**Extra 2.** Quais barracas têm venda média acima de R$ 15? Use `AVG(valor)`, que calcula a média do mesmo jeito que `SUM` calcula a soma. Para arredondar, use `ROUND(..., 1)`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT b.nome, ROUND(AVG(v.valor), 1) AS media
FROM vendas AS v
JOIN barracas AS b ON b.id = v.barraca_id
GROUP BY b.nome
HAVING AVG(v.valor) > 15
ORDER BY media DESC;
```

| nome | media |
|---|---|
| Pastel | 23.5 |
| Bebidas | 16.4 |
| Pescaria | 15.8 |
</details>

**Extra 3.** Quantas barracas cada voluntário comanda, incluindo quem não comanda nenhuma? Compare `COUNT(*)` com `COUNT(b.id)`.

<details>
<summary>Ver resposta</summary>

```sql
SELECT v.nome, COUNT(*) AS linhas, COUNT(b.id) AS barracas
FROM voluntarios AS v
LEFT JOIN barracas AS b ON b.responsavel_id = v.id
GROUP BY v.nome
ORDER BY v.nome
LIMIT 4;
```

| nome | linhas | barracas |
|---|---|---|
| Célia Duarte | 1 | 0 |
| Duda Martins | 1 | 1 |
| Igor Vale | 1 | 0 |
| Ivone Reis | 1 | 1 |

O `LIMIT` só encurta o exemplo. `COUNT(*)` conta a linha mesmo sem par, e `COUNT(b.id)` ignora os `NULL`. Por isso, só a segunda coluna está certa.
</details>

## Resumo dos comandos

| Para | Use |
|---|---|
| Somar uma coluna | `SUM(coluna)` |
| Calcular a média | `AVG(coluna)` |
| Contar valores diferentes | `COUNT(DISTINCT coluna)` |
| Filtrar grupos | `HAVING` |
| Manter linhas sem par | `LEFT JOIN` |
| Achar quem não tem par | `LEFT JOIN` com `IS NULL` |
| Escolher um valor por condição | `CASE WHEN ... THEN ... ELSE ... END` |
| Somar só uma parte das linhas | `SUM(CASE ...)` |
