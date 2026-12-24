# Preparação para o Caso 05: investigar sem mapa

Este caso não traz comandos novos. O que muda é que ninguém vai dizer qual consulta fazer. Esta página ajuda você a se organizar e **não dá pistas sobre a solução**.

## Como investigar sem uma lista de missões

1. **Conheça as fontes.** Veja algumas linhas de cada tabela. O que é uma linha? Quem a registrou, uma pessoa ou uma máquina?
2. **Escreva perguntas pequenas.** "Quem foi?" é grande demais. "Quem passou por aqui neste intervalo?" já vira uma consulta.
3. **Anote o que você supõe.** Toda consulta supõe algo, como "o relógio está certo" ou "este nome é desta pessoa". Teste cada suposição.
4. **Procure o que contradiz a sua ideia.** Se ela sobreviver, fica mais forte.
5. **Confirme por outro caminho.** Duas consultas sobre a mesma tabela podem repetir o mesmo erro. Prefira fontes diferentes.

Um caderno de investigação ajuda:

| Pergunta | Consulta | O que encontrei | O que isso supõe | Como posso conferir |
|---|---|---|---|---|
| | | | | |

## Qual ferramenta usar?

| Preciso... | Use | Relembre em |
|---|---|---|
| Filtrar por texto ou intervalo | `LIKE`, `BETWEEN` | [Caso 01](../01-o-sumico-no-armazem/aula.md) |
| Unir tabelas e resumir por grupo | `JOIN`, `GROUP BY` | [Caso 01](../01-o-sumico-no-armazem/aula.md) |
| Saber se um `JOIN` repetiu linhas | `COUNT(*)` e `COUNT(DISTINCT ...)` | [Caso 02](../02-o-caixa-que-nao-fecha/aula.md) |
| Achar quem não tem par | `LEFT JOIN` e `IS NULL` | [Caso 02](../02-o-caixa-que-nao-fecha/aula.md) |
| Separar valores conforme uma condição | `CASE` | [Caso 02](../02-o-caixa-que-nao-fecha/aula.md) |
| Padronizar nomes | `TRIM`, `LOWER`, `REPLACE` | [Caso 03](../03-os-leitores-fantasmas/aula.md) |
| Reescrever datas | `substr` e `\|\|` | [Caso 03](../03-os-leitores-fantasmas/aula.md) |
| Empilhar tabelas | `UNION ALL` | [Caso 03](../03-os-leitores-fantasmas/aula.md) |
| Dividir o problema em etapas | `WITH` | [Caso 03](../03-os-leitores-fantasmas/aula.md) |
| Numerar linhas de um grupo | `ROW_NUMBER` | [Caso 04](../04-o-pao-de-queijo-salgado/aula.md) |
| Comparar com a linha anterior ou a seguinte | `LAG`, `LEAD` | [Caso 04](../04-o-pao-de-queijo-salgado/aula.md) |
| Fazer contas com horários | `strftime` | [Caso 04](../04-o-pao-de-queijo-salgado/aula.md) |

## Aquecimento (opcional)

Três exercícios no `caso05.db`, sem relação com o mistério.

**1.** Quantas viagens do elevador terminaram em cada andar?

<details>
<summary>Ver resposta</summary>

```sql
SELECT destino, COUNT(*) AS viagens
FROM elevador
GROUP BY destino
ORDER BY destino;
```

| destino | viagens |
|---|---|
| -1 | 29 |
| 0 | 454 |
| 1 | 76 |
| 2 | 84 |
| 3 | 76 |
| 4 | 100 |
| 5 | 69 |
| 6 | 77 |
</details>

**2.** Em que dias houve mais de três impressões?

<details>
<summary>Ver resposta</summary>

```sql
SELECT substr(horario, 1, 10) AS dia, COUNT(*) AS impressoes
FROM impressoes
GROUP BY dia
HAVING COUNT(*) > 3
ORDER BY dia;
```

| dia | impressoes |
|---|---|
| 2026-09-30 | 5 |
| 2026-10-13 | 4 |
| 2026-10-14 | 4 |
</details>

**3.** Qual foi a maior impressão de cada semana? Conte as semanas a partir de 21/09/2026 e, no empate, fique com a mais antiga.

<details>
<summary>Ver resposta</summary>

```sql
WITH numeradas AS (
    SELECT horario, paginas,
           (strftime('%s', horario) - strftime('%s', '2026-09-21')) / 604800 + 1 AS semana
    FROM impressoes
),
ordenadas AS (
    SELECT semana, horario, paginas,
           ROW_NUMBER() OVER (PARTITION BY semana ORDER BY paginas DESC, horario) AS ordem
    FROM numeradas
)
SELECT semana, horario, paginas
FROM ordenadas
WHERE ordem = 1
ORDER BY semana;
```

| semana | horario | paginas |
|---|---|---|
| 1 | 2026-09-23 15:13 | 9 |
| 2 | 2026-09-30 17:37 | 9 |
| 3 | 2026-10-11 16:37 | 8 |
| 4 | 2026-10-14 15:41 | 9 |

Uma semana tem 604.800 segundos. A divisão entre números inteiros descarta o resto.
</details>

## Antes de abrir o gabarito

- [ ] você respondeu às cinco perguntas de Eunice;
- [ ] você testou os relógios e os nomes antes de confiar neles;
- [ ] cada acusação tem pelo menos duas evidências independentes;
- [ ] você procurou outra explicação para cada evidência;
- [ ] você separou o que os dados mostram do que você imagina;
- [ ] você disse o que ficou em aberto.

Tudo marcado? Volte ao [guia do caso](README.md), escreva a sua conclusão e abra o [gabarito comentado](gabarito.md).
