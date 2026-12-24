# Lesson for Case 04: what came before?

This lesson teaches **window functions**, which compare a row with its neighbors. You should already know subqueries, `UNION ALL` and `WITH`. If you need a refresher, go back to the [lesson for Case 03](../03-the-ghost-readers/lesson.md).

**How to study:**
- Keep this lesson and the [case guide](README.md) open side by side. The full missions are in the guide.
- Before each query, say out loud: "I want to compare **what**, within **which group**, in **which order**?"
- Don't open `solution.md` or `generate_database.py` before the end: both give away the ending.

## Step 1: the scene

Read the story and follow the "Getting started" section of the [case guide](README.md). Read carefully how `logged_at`, `sequence` and `ring` work.

**Now in the case:** do **Mission 1**.

> **Investigator's question:** what sources do you have about the same fact? Do they depend on each other?

## Step 2: numbering rows

`GROUP BY` combines several rows into one. A **window function** does the calculation and keeps every row. What identifies it is the word `OVER`:

```sql
SELECT logged_at, ingredient, quantity,
       ROW_NUMBER() OVER (PARTITION BY ingredient ORDER BY logged_at) AS position
FROM changes
WHERE ingredient IN ('cheese', 'milk')
  AND logged_at < '2026-08-07 00:00'
ORDER BY ingredient, logged_at;
```

| logged_at | ingredient | quantity | position |
|---|---|---|---|
| 2026-08-03 09:12 | cheese | 350 | 1 |
| 2026-08-04 10:05 | cheese | 400 | 2 |
| 2026-08-03 09:11 | milk | 500 | 1 |
| 2026-08-06 10:40 | milk | 480 | 2 |
| 2026-08-06 14:15 | milk | 500 | 3 |

- `ROW_NUMBER()` numbers the rows.
- `PARTITION BY ingredient` restarts the count for each ingredient.
- The `ORDER BY` inside `OVER` sets the order of the numbering. The one at the end only organizes the result on the screen.

With `DESC` inside `OVER`, number 1 becomes the **most recent** row in each group. It is the classic way to find "the latest version of each thing".

One detail: `WHERE` is applied **before** the windows, so it can't use their result. Calculate the window in one `WITH` step and filter in the next.

**Practice 1.** Show the last movement of each ingredient in `stock` up to the end of Thursday, August 6.

<details>
<summary>Show answer</summary>

```sql
WITH numbered AS (
    SELECT ingredient, logged_at, quantity,
           ROW_NUMBER() OVER (PARTITION BY ingredient ORDER BY logged_at DESC) AS position
    FROM stock
    WHERE logged_at < '2026-08-07 00:00'
)
SELECT ingredient, logged_at, quantity
FROM numbered
WHERE position = 1
ORDER BY ingredient;
```

| ingredient | logged_at | quantity |
|---|---|---|
| cassava starch | 2026-08-06 13:00 | -1000 |
| cheese | 2026-08-06 13:00 | -400 |
| salt | 2026-08-06 13:00 | -22 |
</details>

**Now in the case:** do **Mission 2**. The result should have five rows.

> **Investigator's question:** if two sources disagree, what has to be true for each of them to be right?

## Step 3: looking back and ahead

`LAG` brings the value from the previous row, and `LEAD` brings the value from the next one:

```sql
SELECT logged_at, quantity,
       LAG(quantity) OVER (ORDER BY logged_at) AS previous,
       LEAD(quantity) OVER (ORDER BY logged_at) AS next
FROM changes
WHERE ingredient = 'milk'
  AND logged_at < '2026-08-07 00:00'
ORDER BY logged_at;
```

| logged_at | quantity | previous | next |
|---|---|---|---|
| 2026-08-03 09:11 | 500 | NULL | 480 |
| 2026-08-06 10:40 | 480 | 500 | 500 |
| 2026-08-06 14:15 | 500 | 480 | NULL |

The first row has no previous one, and the last has no next one. That is why `NULL` appears.

Be careful: `LAG` only sees the rows that got past the `WHERE`. If you filter Saturday too early, the day's first value will have no previous one.

**Practice 2.** For the cheese taken out to make cheese bread, show how much each amount changed compared with the previous one.

<details>
<summary>Show answer</summary>

```sql
SELECT logged_at, quantity,
       quantity - LAG(quantity) OVER (ORDER BY logged_at) AS change
FROM stock
WHERE ingredient = 'cheese'
  AND purpose = 'cheese bread'
ORDER BY logged_at;
```

| logged_at | quantity | change |
|---|---|---|
| 2026-08-03 13:00 | -350 | NULL |
| 2026-08-04 13:00 | -400 | -50 |
| 2026-08-05 13:00 | -400 | 0 |
| 2026-08-06 13:00 | -400 | 0 |
| 2026-08-07 13:00 | -400 | 0 |
| 2026-08-07 17:00 | -400 | 0 |
| 2026-08-08 07:05 | -800 | -400 |
| 2026-08-08 08:02 | -800 | 0 |

Amounts taken out are negative, so a negative change means that consumption went up.
</details>

**Now in the case:** do **Mission 3**.

> **Investigator's question:** do the changes you see match what each person says they did?

## Step 4: running totals

With `OVER (ORDER BY ...)`, `SUM` becomes a running total: it adds up from the first row to the current one.

```sql
SELECT logged_at, quantity,
       SUM(quantity) OVER (ORDER BY logged_at) AS balance
FROM stock
WHERE ingredient = 'cassava starch'
  AND logged_at < '2026-08-06 00:00'
ORDER BY logged_at;
```

| logged_at | quantity | balance |
|---|---|---|
| 2026-08-03 08:00 | 15000 | 15000 |
| 2026-08-03 13:00 | -1000 | 14000 |
| 2026-08-04 13:00 | -1000 | 13000 |
| 2026-08-05 13:00 | -1000 | 12000 |

One warning: rows that tie in the `ORDER BY` are added together and get the same balance. If there are ties, add the `id`: `ORDER BY logged_at, id`.

**Practice 3.** Show the balance of cassava starch and of cheese after each movement on Tuesday, August 4, in a single query.

<details>
<summary>Show answer</summary>

```sql
WITH balances AS (
    SELECT logged_at, ingredient,
           SUM(quantity) OVER (PARTITION BY ingredient ORDER BY logged_at) AS balance
    FROM stock
)
SELECT ingredient, logged_at, balance
FROM balances
WHERE ingredient IN ('cassava starch', 'cheese')
  AND date(logged_at) = '2026-08-04'
ORDER BY ingredient;
```

| ingredient | logged_at | balance |
|---|---|---|
| cassava starch | 2026-08-04 13:00 | 13000 |
| cheese | 2026-08-04 13:00 | 5250 |

The day filter comes after the sum. If it came before, the balance would ignore Monday.
</details>

**Now in the case:** do **Mission 4**.

> **Investigator's question:** did what you used to confirm the scale come from the scale itself or from another source?

## Step 5: the order that doesn't depend on the clock

So far, you have sorted by `logged_at`. But a window accepts **any** order. When there is a counter, you can check whether the clock moves along with it.

**Practice 4.** For the oven's alarms (device 3), show each time next to the previous one, in `sequence` order.

<details>
<summary>Show answer</summary>

```sql
SELECT sequence,
       LAG(logged_at) OVER (ORDER BY sequence) AS previous,
       logged_at
FROM alarms
WHERE device_id = 3
ORDER BY sequence;
```

| sequence | previous | logged_at |
|---|---|---|
| 1 | NULL | 2026-08-07 13:30 |
| 2 | 2026-08-07 13:30 | 2026-08-07 16:30 |
| 3 | 2026-08-07 16:30 | 2026-08-08 05:30 |
| 4 | 2026-08-08 05:30 | 2026-08-08 06:10 |
| 5 | 2026-08-08 06:10 | 2026-08-08 06:50 |
| 6 | 2026-08-08 06:50 | 2026-08-08 07:30 |
| 7 | 2026-08-08 07:30 | 2026-08-08 08:10 |

In the oven, the time always goes up along with the counter, as it should.
</details>

**Now in the case:** do **Mission 5**. The result should have one row.

> **Investigator's question:** does what you found tell you which of the two times is wrong?

## Step 6: time calculations

You can't subtract two texts such as `'10:30'` and `'09:50'`. First, `strftime('%s', logged_at)` converts each one into seconds. Then divide by 60 to get minutes:

```sql
SELECT (strftime('%s', '2026-08-01 10:30') - strftime('%s', '2026-08-01 09:50')) / 60 AS minutes;
```

| minutes |
|---|
| 40 |

To add or subtract time, pass an adjustment. The format at the beginning keeps the result in the same style as the tables:

```sql
SELECT strftime('%Y-%m-%d %H:%M', '2026-08-01 10:30', '-15 minutes') AS earlier,
       strftime('%Y-%m-%d %H:%M', '2026-08-01 23:50', '+20 minutes') AS later;
```

| earlier | later |
|---|---|
| 2026-08-01 10:15 | 2026-08-02 00:10 |

### Joining a table with itself

To compare rows from the same table, use it twice with different aliases. Here, the computer (1) and the scale (4) at the same ring:

```sql
SELECT a.ring, a.logged_at AS computer, b.logged_at AS scale
FROM alarms AS a
JOIN alarms AS b ON b.ring = a.ring
WHERE a.device_id = 1
  AND b.device_id = 4
ORDER BY a.ring
LIMIT 3;
```

| ring | computer | scale |
|---|---|---|
| 1 | 2026-08-07 13:30 | 2026-08-07 13:30 |
| 2 | 2026-08-07 16:30 | 2026-08-07 16:30 |
| 3 | 2026-08-08 05:30 | 2026-08-08 05:30 |

**Practice 5.** How many minutes passed between each oven ring and the next one, on Saturday? Use `LEAD`.

<details>
<summary>Show answer</summary>

```sql
SELECT ring, logged_at,
       (strftime('%s', LEAD(logged_at) OVER (ORDER BY ring)) - strftime('%s', logged_at)) / 60 AS until_next
FROM alarms
WHERE device_id = 3
  AND logged_at >= '2026-08-08 00:00'
ORDER BY ring;
```

| ring | logged_at | until_next |
|---|---|---|
| 3 | 2026-08-08 05:30 | 40 |
| 4 | 2026-08-08 06:10 | 40 |
| 5 | 2026-08-08 06:50 | 40 |
| 6 | 2026-08-08 07:30 | 40 |
| 7 | 2026-08-08 08:10 | NULL |
</details>

**Now in the case:** do **Mission 6**. The result should have seven rows.

> **Investigator's question:** how can you tell which of the two clocks is wrong? Who could break the tie?

## Step 7: correcting and proving

From here on, the missions have no hints. Before correcting anything, answer in writing:

1. Which records have a problem, and how do you know where it starts and ends?
2. What happens if you correct too many records? And too few?
3. What independent data can confirm the correction?

A useful reminder: `CASE` can be used to change only some of the rows, and a `WITH` step can keep the corrected data for the steps that follow.

**Now in the case:** do **Missions 7, 8 and 9**. Mission 8 should return eight rows.

<details>
<summary>Open only after Mission 8: why test on the whole week?</summary>

If you adjust a correction while looking at a single case, it will always explain that case. That doesn't prove much.

The real test is to apply it to data that you did **not** use to create it. If it works there too, it gains strength. If it breaks something that was right before, there is a mistake in the correction.
</details>

## Step 8: the verdict

Copy the conclusion template from the [case guide](README.md) and answer in your own words. Before you finish, check that:

- [ ] your timeline is in the real order, not the recorded one;
- [ ] you justified where the correction starts and where it ends;
- [ ] the recipe and the stock agree on all eight doughs;
- [ ] you compared each statement with the data;
- [ ] you said what remains open, without taking a side out of sympathy;
- [ ] you separated what happened from the intention of whoever did it.

All checked? Open the [annotated solution](solution.md) and find out how the story ends.

## Extra practice (optional)

**Extra 1 (review of Case 03).** List the ingredients that appear in `changes` and never appear in `stock`.

<details>
<summary>Show answer</summary>

```sql
SELECT DISTINCT ingredient
FROM changes
WHERE ingredient NOT IN (SELECT ingredient FROM stock)
ORDER BY ingredient;
```

| ingredient |
|---|
| milk |
| oil |
</details>

**Extra 2.** What was the first change of the week made by each employee?

<details>
<summary>Show answer</summary>

```sql
WITH numbered AS (
    SELECT employee_id, logged_at, ingredient,
           ROW_NUMBER() OVER (PARTITION BY employee_id ORDER BY logged_at) AS position
    FROM changes
)
SELECT e.name, n.logged_at, n.ingredient
FROM numbered AS n
JOIN employees AS e ON e.id = n.employee_id
WHERE n.position = 1
ORDER BY n.logged_at;
```

| name | logged_at | ingredient |
|---|---|---|
| Mirtes Azevedo | 2026-08-03 09:10 | cassava starch |
| Lia Monteiro | 2026-08-05 11:20 | salt |
| Jonas Prado | 2026-08-06 10:40 | milk |
</details>

**Extra 3.** What percentage of all the cheese used during the week did each dough consume? A `SUM` with `OVER ()`, with nothing inside, adds up every row.

<details>
<summary>Show answer</summary>

```sql
SELECT logged_at, -quantity AS grams,
       ROUND(100.0 * quantity / SUM(quantity) OVER (), 1) AS percentage
FROM stock
WHERE ingredient = 'cheese'
  AND quantity < 0
ORDER BY logged_at;
```

| logged_at | grams | percentage |
|---|---|---|
| 2026-08-03 13:00 | 350 | 8.9 |
| 2026-08-04 13:00 | 400 | 10.1 |
| 2026-08-05 13:00 | 400 | 10.1 |
| 2026-08-06 13:00 | 400 | 10.1 |
| 2026-08-07 13:00 | 400 | 10.1 |
| 2026-08-07 17:00 | 400 | 10.1 |
| 2026-08-08 07:05 | 800 | 20.3 |
| 2026-08-08 08:02 | 800 | 20.3 |

The `100.0`, with a decimal point, keeps SQLite from doing integer division and dropping the decimals.
</details>

## Command summary

| To | Use |
|---|---|
| Number the rows in each group | `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` |
| Get the value from the previous row | `LAG(column) OVER (...)` |
| Get the value from the next row | `LEAD(column) OVER (...)` |
| Calculate a running total | `SUM(column) OVER (ORDER BY ...)` |
| Calculate the grand total on every row | `SUM(column) OVER ()` |
| Convert a time into seconds | `strftime('%s', time)` |
| Add or subtract minutes | `strftime(format, time, '-10 minutes')` |
| Filter by the result of a window | One step in `WITH`, and the `WHERE` in the next |
