# Preparation for Case 05: investigating without a map

This case brings no new commands. What changes is that nobody will tell you which query to write. This page helps you get organized and **gives no clues about the solution**.

## How to investigate without a list of missions

1. **Get to know the sources.** Look at a few rows of each table. What is a row? Who recorded it, a person or a machine?
2. **Write small questions.** "Who did it?" is too big. "Who came through here during this interval?" is small enough to turn into a query.
3. **Write down what you are assuming.** Every query assumes something, such as "the clock is right" or "this name belongs to this person". Test each assumption.
4. **Look for what contradicts your idea.** If it survives, it gets stronger.
5. **Confirm it by another path.** Two queries on the same table can repeat the same mistake. Prefer different sources.

An investigation notebook helps:

| Question | Query | What I found | What this assumes | How I can check |
|---|---|---|---|---|
| | | | | |

## Which tool should you use?

| I need to... | Use | Review it in |
|---|---|---|
| Filter by text or interval | `LIKE`, `BETWEEN` | [Case 01](../01-the-warehouse-disappearance/lesson.md) |
| Join tables and summarize by group | `JOIN`, `GROUP BY` | [Case 01](../01-the-warehouse-disappearance/lesson.md) |
| Know whether a `JOIN` repeated rows | `COUNT(*)` and `COUNT(DISTINCT ...)` | [Case 02](../02-the-till-that-wont-balance/lesson.md) |
| Find rows without a match | `LEFT JOIN` and `IS NULL` | [Case 02](../02-the-till-that-wont-balance/lesson.md) |
| Separate values by a condition | `CASE` | [Case 02](../02-the-till-that-wont-balance/lesson.md) |
| Standardize names | `TRIM`, `LOWER`, `REPLACE` | [Case 03](../03-the-ghost-readers/lesson.md) |
| Rewrite dates | `substr` and `\|\|` | [Case 03](../03-the-ghost-readers/lesson.md) |
| Stack tables | `UNION ALL` | [Case 03](../03-the-ghost-readers/lesson.md) |
| Split the problem into steps | `WITH` | [Case 03](../03-the-ghost-readers/lesson.md) |
| Number the rows in a group | `ROW_NUMBER` | [Case 04](../04-the-salty-cheese-bread/lesson.md) |
| Compare with the previous or next row | `LAG`, `LEAD` | [Case 04](../04-the-salty-cheese-bread/lesson.md) |
| Do time calculations | `strftime` | [Case 04](../04-the-salty-cheese-bread/lesson.md) |

## Warm-up (optional)

Three exercises on `case05.db`, unrelated to the mystery.

**1.** How many elevator trips ended on each floor?

<details>
<summary>Show answer</summary>

```sql
SELECT destination, COUNT(*) AS trips
FROM elevator
GROUP BY destination
ORDER BY destination;
```

| destination | trips |
|---|---|
| -1 | 27 |
| 0 | 455 |
| 1 | 74 |
| 2 | 70 |
| 3 | 74 |
| 4 | 108 |
| 5 | 75 |
| 6 | 80 |
</details>

**2.** On which days were there more than three print jobs?

<details>
<summary>Show answer</summary>

```sql
SELECT substr(logged_at, 1, 10) AS day, COUNT(*) AS jobs
FROM print_jobs
GROUP BY day
HAVING COUNT(*) > 3
ORDER BY day;
```

| day | jobs |
|---|---|
| 2026-09-30 | 4 |
| 2026-10-01 | 5 |
| 2026-10-06 | 4 |
</details>

**3.** What was the largest print job of each week? Count the weeks from September 21, 2026 and, in case of a tie, keep the earliest.

<details>
<summary>Show answer</summary>

```sql
WITH numbered AS (
    SELECT logged_at, pages,
           (strftime('%s', logged_at) - strftime('%s', '2026-09-21')) / 604800 + 1 AS week
    FROM print_jobs
),
ranked AS (
    SELECT week, logged_at, pages,
           ROW_NUMBER() OVER (PARTITION BY week ORDER BY pages DESC, logged_at) AS position
    FROM numbered
)
SELECT week, logged_at, pages
FROM ranked
WHERE position = 1
ORDER BY week;
```

| week | logged_at | pages |
|---|---|---|
| 1 | 2026-09-22 15:21 | 9 |
| 2 | 2026-09-30 16:22 | 9 |
| 3 | 2026-10-06 15:18 | 9 |
| 4 | 2026-10-12 18:28 | 9 |

A week has 604,800 seconds. In SQLite, dividing one integer by another drops the remainder.
</details>

## Before opening the solution

- [ ] you answered Eunice's five questions;
- [ ] you tested what you were assuming;
- [ ] each accusation has at least two independent pieces of evidence;
- [ ] you looked for another explanation for each piece of evidence;
- [ ] you separated what the data shows from what you imagine;
- [ ] you said what remains open.

All checked? Go back to the [case guide](README.md), write your conclusion and open the [annotated solution](solution.md).
