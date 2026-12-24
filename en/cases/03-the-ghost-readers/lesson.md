# Lesson for Case 03: who is who?

This lesson teaches the new commands in the case. You should already know `LEFT JOIN`, `HAVING` and `COUNT(DISTINCT ...)`. If you need a refresher, go back to the [lesson for Case 02](../02-the-till-that-wont-balance/lesson.md).

**How to study:**
- Keep this lesson and the [case guide](README.md) open side by side. The full missions are in the guide.
- Queries get longer from here on. Build them in parts: run one piece, check the result and only then add the next.
- Don't open `solution.md` or `generate_database.py` before the end: both give away the ending.

## Step 1: the report

Read the story, follow the "Getting started" section of the [case guide](README.md) and study the rule the report uses.

**Now in the case:** do **Mission 1**.

> **Investigator's question:** is there any row in the report that makes no sense?

## Step 2: a query inside another

A **subquery** is a query in parentheses, used by another query. It can return a single value:

```sql
SELECT COUNT(*) AS readers
FROM readers
WHERE birth_year > (SELECT AVG(birth_year) FROM readers);
```

| readers |
|---|
| 10 |

The database calculates the average first and then compares it with each row.

A subquery can also return a list, to use with `IN` or `NOT IN`. Here, the books that never appeared in the notebook:

```sql
SELECT title
FROM books
WHERE id NOT IN (SELECT book_id FROM notebook)
ORDER BY title
LIMIT 3;
```

| title |
|---|
| Nearly Every Morning |
| Paper Ships |
| Sand in the Shoes |

One warning: if the list contains a `NULL`, `NOT IN` returns no rows at all. That doesn't happen in this database, but it is worth remembering.

**Practice 1.** How many books never appeared in `system`?

<details>
<summary>Show answer</summary>

```sql
SELECT COUNT(*) AS books
FROM books
WHERE id NOT IN (SELECT book_id FROM system);
```

| books |
|---|
| 6 |
</details>

**Now in the case:** do **Mission 2**. Each table should show four names.

> **Investigator's question:** does "not in the registry" mean the same as "doesn't exist"?

## Step 3: cleaning up text

To the database, `'Bia'`, `'BIA'` and `' Bia'` are three different texts. These functions help you standardize them:

| Function | What it does | Example | Result |
|---|---|---|---|
| `TRIM(text)` | Removes spaces from the start and end | `TRIM('  Bia ')` | `Bia` |
| `LOWER(text)` | Converts to lowercase | `LOWER('BIA')` | `bia` |
| `REPLACE(text, a, b)` | Replaces `a` with `b` | `REPLACE('Bia-Sá', '-', ' ')` | `Bia Sá` |
| `LENGTH(text)` | Counts the characters | `LENGTH('Bia ')` | `4` |

The `||` operator joins texts: `'[' || ' Bia' || ']'` results in `[ Bia]`. It is a good trick for seeing spaces.

You can test functions without using any table, and put one inside another. The database works from the inside out:

```sql
SELECT REPLACE(LOWER(TRIM('  BIA_SOUZA ')), '_', ' ') AS clean;
```

| clean |
|---|
| bia souza |

> **Watch out:** SQLite's standard `LOWER` does not convert accented letters. `LOWER('ÉCLAIR')` returns `Éclair`. It causes no trouble in this case, but it often does with real data in languages that use accents.

**Practice 2.** Turn `' Souza,  BIA'` into `bia souza`. Notice the space at the start and the two spaces after the comma.

<details>
<summary>Show answer</summary>

```sql
SELECT REPLACE(REPLACE(LOWER(TRIM(' Souza,  BIA')), '  ', ' '), 'souza, bia', 'bia souza') AS clean;
```

| clean |
|---|
| bia souza |

The first `REPLACE` reduces the double space. The second fixes the inverted order.
</details>

**Now in the case:** do **Mission 3**.

> **Investigator's question:** could your cleanup rule merge things that should stay separate?

## Step 4: fixing dates

Texts are compared character by character, from left to right. In the `MM/DD/YYYY` format, that goes wrong when the year changes. Let's ask whether December 25, 2025 comes before January 5, 2026 (`1` means true):

```sql
SELECT '12/25/2025' < '01/05/2026' AS old_format,
       '2025-12-25' < '2026-01-05' AS iso_format;
```

| old_format | iso_format |
|---|---|
| 0 | 1 |

The old format answered no, which is wrong. With the year first, the comparison works.

`substr(text, start, length)` cuts out a piece. Counting starts at 1:

```sql
SELECT substr('12/25/2025', 1, 2) AS month,
       substr('12/25/2025', 4, 2) AS day,
       substr('12/25/2025', 7, 4) AS year;
```

| month | day | year |
|---|---|---|
| 12 | 25 | 2025 |

**Practice 3.** Use `substr` and `||` to turn `'12/25/2025'` into `2025-12-25`.

<details>
<summary>Show answer</summary>

```sql
SELECT substr('12/25/2025', 7, 4) || '-' ||
       substr('12/25/2025', 1, 2) || '-' ||
       substr('12/25/2025', 4, 2) AS date;
```

| date |
|---|
| 2025-12-25 |
</details>

**Now in the case:** do **Mission 4**. The comparison should find three different dates.

> **Investigator's question:** why are only some of the dates wrong, and not all of them?

<details>
<summary>Open only after Mission 4: what if the day comes first?</summary>

In much of the world, including Brazil, dates are written as `DD/MM/YYYY`. The pieces are the same, but the day and the month trade places:

| Piece | In `MM/DD/YYYY` | In `DD/MM/YYYY` |
|---|---|---|
| Month | `substr(date, 1, 2)` | `substr(date, 4, 2)` |
| Day | `substr(date, 4, 2)` | `substr(date, 1, 2)` |
| Year | `substr(date, 7, 4)` | `substr(date, 7, 4)` |

This is how December 25, 2025, written with the day first, becomes an ISO date and a month-first date:

```sql
SELECT substr('25/12/2025', 7, 4) || '-' ||
       substr('25/12/2025', 4, 2) || '-' ||
       substr('25/12/2025', 1, 2) AS iso_date,
       substr('25/12/2025', 4, 2) || '/' ||
       substr('25/12/2025', 1, 2) || '/' ||
       substr('25/12/2025', 7, 4) AS month_first;
```

| iso_date | month_first |
|---|---|
| 2025-12-25 | 12/25/2025 |

To go from month first to day first, use the same expression: it swaps the first two pieces.

A date such as `03/04/2026` doesn't tell you which format it is in. Before converting, check the documentation or look for a value above 12: it can only be the day.

You will need this in Case 05.
</details>

## Step 5: stacking tables

`JOIN` places tables side by side. `UNION ALL` places one below the other. Both queries must have the same number of columns, in the same order:

```sql
SELECT 'notebook' AS source, COUNT(*) AS records FROM notebook
UNION ALL
SELECT 'system', COUNT(*) FROM system;
```

| source | records |
|---|---|
| notebook | 112 |
| system | 103 |

The result can also become a temporary table, inside `FROM`. It needs an alias:

```sql
SELECT type, COUNT(*) AS records
FROM (
    SELECT type FROM notebook
    UNION ALL
    SELECT type FROM system
) AS everything
GROUP BY type;
```

| type | records |
|---|---|
| checkout | 109 |
| return | 106 |

**Now in the case:** do **Mission 5**. The total should be the sum of the records in the two tables.

### `UNION` or `UNION ALL`?

`UNION ALL` keeps everything. `UNION` removes rows that are **completely identical**:

```sql
SELECT 'apple' AS fruit
UNION ALL
SELECT 'apple';
```

| fruit |
|---|
| apple |
| apple |

```sql
SELECT 'apple' AS fruit
UNION
SELECT 'apple';
```

| fruit |
|---|
| apple |

If even a single column is different, `UNION` keeps both rows. That is why the cleanup comes first.

**Practice 4.** How many different books were checked out or returned, counting both the notebook and the system? Use `UNION`.

<details>
<summary>Show answer</summary>

```sql
SELECT COUNT(*) AS books
FROM (
    SELECT book_id FROM notebook
    UNION
    SELECT book_id FROM system
) AS moved;
```

| books |
|---|
| 39 |
</details>

**Now in the case:** do **Mission 6**.

> **Investigator's question:** is a repeated row always a mistake? What shows that these are?

## Step 6: splitting into steps

Queries with many parentheses are hard to read. `WITH` gives each step a name, and the next step can use the previous one:

```sql
WITH checkouts AS (
    SELECT book_id FROM system WHERE type = 'checkout'
),
by_book AS (
    SELECT book_id, COUNT(*) AS times FROM checkouts GROUP BY book_id
)
SELECT b.title, k.times
FROM by_book AS k
JOIN books AS b ON b.id = k.book_id
ORDER BY k.times DESC, b.title
LIMIT 3;
```

| title | times |
|---|---|
| Letters to a Penguin | 3 |
| Nearly Every Morning | 3 |
| The Island of Umbrellas | 3 |

Commas separate the steps, and only the final query ends with a semicolon.

To check a step, replace the final query with `SELECT * FROM step_name;`.

### `LEFT JOIN` with more than one condition

`ON` accepts several conditions with `AND`. In a `LEFT JOIN`, where you put them matters. In the `ON`, they define what counts as a match, and rows without a match stay in the result. In the `WHERE`, they remove rows after the join, including those left without a match.

**Practice 5.** With `WITH` and `LEFT JOIN`, how many books in the collection had no **checkout** in `system`?

<details>
<summary>Show answer</summary>

```sql
WITH idle AS (
    SELECT b.id
    FROM books AS b
    LEFT JOIN system AS s ON s.book_id = b.id
                         AND s.type = 'checkout'
    WHERE s.id IS NULL
)
SELECT COUNT(*) AS books
FROM idle;
```

| books |
|---|
| 7 |

The number can be higher than in Practice 1, because a book checked out in the notebook days may have been returned in the system.
</details>

**Now in the case:** do **Mission 7**. Check each step before writing the next one.

> **Investigator's question:** what does your final list allow you to claim? And what does it still not tell you?

## Step 7: the call

**Now in the case:** do **Mission 8**. It has no hint, and you already know every command you need.

<details>
<summary>Open only after Mission 8: what identifies someone?</summary>

A name describes a person, but it doesn't identify them. For that, databases use a **key**: a value that never repeats, such as the `id`.

Before treating a column as a key, confirm that it doesn't repeat:

```sql
SELECT COUNT(*) AS all_rows,
       COUNT(DISTINCT name) AS names,
       COUNT(DISTINCT phone) AS phones
FROM readers;
```

| all_rows | names | phones |
|---|---|---|
| 20 | 19 | 20 |

There are 20 readers and 20 phone numbers, but only 19 names. Joining tables by name, in this database, would mix up two people and also repeat rows, as in Case 02.

Go back to your answer to Mission 3. The cleanup was right, but it answered "is it the same name?", not "is it the same person?".
</details>

## Step 8: the verdict

**Now in the case:** do **Mission 9** and write your conclusion using the template in the [case guide](README.md). Before you finish, check that:

- [ ] the groups add up to 14, and no outstanding loan appears in two of them;
- [ ] each group has a query that supports it;
- [ ] you can say who has the book, using a piece of data that doesn't repeat;
- [ ] you wrote down the cleanup rules you applied;
- [ ] you mentioned at least one thing the data does not show;
- [ ] you said what the evidence shows about Otávio.

All checked? Open the [annotated solution](solution.md) and find out how the story ends.

## Extra practice (optional)

**Extra 1 (review of Case 02).** In a single row, count how many readers were born before 1980 and how many in 1980 or later.

<details>
<summary>Show answer</summary>

```sql
SELECT SUM(CASE WHEN birth_year < 1980 THEN 1 ELSE 0 END) AS before_1980,
       SUM(CASE WHEN birth_year >= 1980 THEN 1 ELSE 0 END) AS from_1980
FROM readers;
```

| before_1980 | from_1980 |
|---|---|
| 10 | 10 |
</details>

**Extra 2.** Which titles in the collection have more characters than the average? Show the three longest.

<details>
<summary>Show answer</summary>

```sql
SELECT title, LENGTH(title) AS length
FROM books
WHERE LENGTH(title) > (SELECT AVG(LENGTH(title)) FROM books)
ORDER BY length DESC, title
LIMIT 3;
```

| title | length |
|---|---|
| Tales from the Bottom of the Drawer | 35 |
| A Dictionary of Misplaced Words | 31 |
| A Little Treatise on Laziness | 29 |
</details>

**Extra 3.** How many checkouts were there in each month, counting both the notebook and the system? Use `WITH` and cut the year and month out of the dates.

<details>
<summary>Show answer</summary>

```sql
WITH checkouts AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 1, 2) AS month
    FROM notebook
    WHERE type = 'checkout'
    UNION ALL
    SELECT substr(date, 1, 7)
    FROM system
    WHERE type = 'checkout'
)
SELECT month, COUNT(*) AS checkouts
FROM checkouts
GROUP BY month
ORDER BY month;
```

| month | checkouts |
|---|---|
| 2026-02 | 28 |
| 2026-03 | 24 |
| 2026-04 | 20 |
| 2026-05 | 30 |
| 2026-06 | 7 |

The April total includes checkouts that you already know how to question.
</details>

## Command summary

| To | Use |
|---|---|
| Compare with the result of another query | `(SELECT ...)` |
| Find what is not in a list | `NOT IN (SELECT ...)` |
| Remove spaces from the ends | `TRIM` |
| Convert to lowercase | `LOWER` |
| Replace part of a text | `REPLACE` |
| Cut out part of a text | `substr(text, start, length)` |
| Join texts | `\|\|` |
| Stack results | `UNION ALL` |
| Stack without repeats | `UNION` |
| Name the steps | `WITH ... AS (...)` |
