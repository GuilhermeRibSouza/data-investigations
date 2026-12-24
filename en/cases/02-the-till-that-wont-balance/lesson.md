# Lesson for Case 02: where did this number come from?

This lesson teaches the new commands in the case. You should already know `WHERE`, `JOIN` and `GROUP BY`. If you need a refresher, go back to the [lesson for Case 01](../01-the-warehouse-disappearance/lesson.md).

**How to study:**
- Keep this lesson and the [case guide](README.md) open side by side. The full missions and hints are in the guide.
- Type the queries instead of copying them.
- Don't open `solution.md` or `generate_database.py` before the end: both give away the ending.

## Step 1: the accounts

Read the story and follow the "Getting started" section of the [case guide](README.md).

A reminder: `JOIN` brings two tables together through a column they share. Here, `stalls.manager_id` and `statements.volunteer_id` point to `volunteers.id`.

**Now in the case:** do **Mission 1**. There are five stalls and seven statements.

> **Investigator's question:** which statements are about the party's money, and which are just comments?

## Step 2: adding up

`COUNT` counts rows. `SUM` adds up the values in a column:

```sql
SELECT COUNT(*) AS sales, SUM(amount) AS total
FROM sales
WHERE sold_at < '2026-06-20 17:00';
```

| sales | total |
|---|---|
| 51 | 752 |

You can also do math with columns of the same row, such as `column_a + column_b` or `column_a - column_b`. `SUM` works vertically, combining rows. `+` works horizontally, inside each row.

**Practice 1.** What is the total of the payments made with Pix?

<details>
<summary>Show answer</summary>

```sql
SELECT SUM(amount) AS total_pix
FROM payments
WHERE method = 'pix';
```

| total_pix |
|---|
| 2952 |
</details>

**Now in the case:** do **Mission 2**. The party's total should equal the amount received in the story.

## Step 3: redoing the math

`SUM` also works with `GROUP BY`, and a query can have more than one `JOIN`.

**Practice 2.** How much did each stall sell from 19:00 to 19:59? Show the stall's name.

<details>
<summary>Show answer</summary>

```sql
SELECT t.name, SUM(s.amount) AS total
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
WHERE s.sold_at BETWEEN '2026-06-20 19:00' AND '2026-06-20 19:59'
GROUP BY t.name
ORDER BY total DESC;
```

| name | total |
|---|---|
| Drinks | 206 |
| Pastel | 196 |
| Corn | 140 |
| Sweets | 90 |
| Fishing Game | 90 |
</details>

**Now in the case:** do **Mission 3**. The report query uses `LEFT JOIN`, which you will see in Step 5. For now, keep that line as it is.

Stop and write: where is the problem, and who would you investigate first?

> **Investigator's question:** you got the same total as the report. Does that prove it is right?

## Step 4: counting properly

### Counting without repeating

`COUNT(*)` counts every row. `COUNT(DISTINCT column)` counts only the different values:

```sql
SELECT COUNT(*) AS sales, COUNT(DISTINCT stall_id) AS stalls
FROM sales
WHERE sold_at < '2026-06-20 17:00';
```

| sales | stalls |
|---|---|
| 51 | 5 |

There were many sales, but from only a few different stalls.

**Practice 3.** In how many different hours of the day were there sales? Remember that `strftime('%H', sold_at)` extracts the hour.

<details>
<summary>Show answer</summary>

```sql
SELECT COUNT(DISTINCT strftime('%H', sold_at)) AS hours
FROM sales;
```

| hours |
|---|
| 6 |
</details>

**Now in the case:** do **Mission 4**.

### Filtering groups

`WHERE` filters rows **before** grouping. `HAVING` filters groups **after** counting or adding up:

```sql
SELECT t.name, COUNT(*) AS sales
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
GROUP BY t.name
HAVING COUNT(*) > 60;
```

| name | sales |
|---|---|
| Drinks | 85 |
| Pastel | 69 |

**Practice 4.** In which hours were there more than 50 sales?

<details>
<summary>Show answer</summary>

```sql
SELECT strftime('%H', sold_at) AS hour, COUNT(*) AS sales
FROM sales
GROUP BY hour
HAVING COUNT(*) > 50
ORDER BY hour;
```

| hour | sales |
|---|---|
| 16 | 51 |
| 18 | 56 |
| 20 | 62 |
</details>

**Now in the case:** do **Mission 5**.

<details>
<summary>Open only after Mission 5: what does each row represent?</summary>

Imagine a purchase of R$ 100 paid with two cards. In the purchases table, it is one row. In the payments table, it is two. When you join the tables, the result looks like this:

| purchase | purchase amount | payment amount |
|---|---|---|
| 1 | 100 | 70 |
| 1 | 100 | 30 |

If you add up the purchase amount, you get 200. Each row stopped representing a purchase and started representing a payment.

Before using `SUM` after a `JOIN`, complete the sentence: "each row in this result is a ___". If the answer doesn't match what you want to add up, the math will come out wrong.
</details>

> **Investigator's question:** does what you just found change your suspicion from Step 3?

## Step 5: looking for rows without a match

`JOIN` shows only the rows that have a match in both tables. `LEFT JOIN` keeps **all** the rows of the first table and fills in `NULL` when there is no match:

```sql
SELECT v.name, t.name AS stall
FROM volunteers AS v
LEFT JOIN stalls AS t ON t.manager_id = v.id
ORDER BY v.id
LIMIT 3;
```

| name | stall |
|---|---|
| Célia Duarte | NULL |
| Duda Martins | Pastel |
| Nando Alves | Drinks |

Célia isn't in charge of any stall, which is why `NULL` appears. To see only those without a match, filter with `IS NULL`:

```sql
SELECT v.name
FROM volunteers AS v
LEFT JOIN stalls AS t ON t.manager_id = v.id
WHERE t.id IS NULL
ORDER BY v.name;
```

| name |
|---|
| Célia Duarte |
| Igor Vale |
| Lurdes Pinho |
| Rafa Moura |
| Zeca Brandão |

**Practice 5.** Which volunteers did not give a statement?

<details>
<summary>Show answer</summary>

```sql
SELECT v.name
FROM volunteers AS v
LEFT JOIN statements AS d ON d.volunteer_id = v.id
WHERE d.id IS NULL
ORDER BY v.name;
```

| name |
|---|
| Lurdes Pinho |
| Paulo Siqueira |
| Tainá Lopes |
</details>

**Now in the case:** do **Mission 6**. The result should have four rows.

> **Investigator's question:** should these sales be in the report total?

## Step 6: splitting into columns

`CASE` chooses a value according to a condition:

```sql
SELECT id, amount,
       CASE WHEN amount >= 20 THEN 'large' ELSE 'small' END AS size
FROM sales
ORDER BY id
LIMIT 4;
```

| id | amount | size |
|---|---|---|
| 1 | 20 | large |
| 2 | 16 | small |
| 3 | 8 | small |
| 4 | 10 | small |

Inside a `SUM`, it lets you add up only what matters. Anything that doesn't meet the condition counts as zero:

```sql
SELECT t.name,
       SUM(CASE WHEN s.sold_at < '2026-06-20 19:00' THEN 1 ELSE 0 END) AS before_19h,
       SUM(CASE WHEN s.sold_at >= '2026-06-20 19:00' THEN 1 ELSE 0 END) AS from_19h
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
GROUP BY t.name
ORDER BY t.name;
```

| name | before_19h | from_19h |
|---|---|---|
| Corn | 23 | 28 |
| Drinks | 46 | 39 |
| Fishing Game | 17 | 23 |
| Pastel | 31 | 38 |
| Sweets | 30 | 26 |

Here we added 1 per sale, which means we counted. To add up money, replace the `1` with `s.amount`.

**Practice 6.** Show, in a single row, the total amount of sales up to R$ 20 and of sales above R$ 20.

<details>
<summary>Show answer</summary>

```sql
SELECT SUM(CASE WHEN amount <= 20 THEN amount ELSE 0 END) AS up_to_20,
       SUM(CASE WHEN amount > 20 THEN amount ELSE 0 END) AS above_20
FROM sales;
```

| up_to_20 | above_20 |
|---|---|
| 2928 | 2116 |
</details>

**Now in the case:** do **Mission 7**.

## Step 7: the right math

You already have everything you need. Before writing the query, answer:

1. What should each row represent?
2. Which sales should be left out?
3. Can any table in the `JOIN` repeat the sales?

**Now in the case:** do **Missions 8 and 9**. Both should return five rows, one per stall.

> **Investigator's question:** does every difference need a culprit? And does it need an explanation?

## Step 8: the verdict

Copy the conclusion template from the [case guide](README.md) and answer in your own words. Before you finish, check that:

- [ ] the parts you found add up to exactly R$ 486;
- [ ] each part has a query that supports it;
- [ ] you explained why the pastel stall looked suspicious;
- [ ] you separated what is proven from what is only likely;
- [ ] you mentioned at least one thing the data does not show.

All checked? Open the [annotated solution](solution.md) and find out how the story ends.

## Extra practice (optional)

**Extra 1 (review of Case 01).** Which volunteers have the letter `z` in their name?

<details>
<summary>Show answer</summary>

```sql
SELECT name
FROM volunteers
WHERE name LIKE '%z%';
```

| name |
|---|
| Zeca Brandão |
</details>

**Extra 2.** Which stalls have an average sale above R$ 15? Use `AVG(amount)`, which calculates the average the same way `SUM` calculates the sum. To round, use `ROUND(..., 1)`.

<details>
<summary>Show answer</summary>

```sql
SELECT t.name, ROUND(AVG(s.amount), 1) AS average
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
GROUP BY t.name
HAVING AVG(s.amount) > 15
ORDER BY average DESC;
```

| name | average |
|---|---|
| Pastel | 23.5 |
| Drinks | 16.4 |
| Fishing Game | 15.8 |
</details>

**Extra 3.** How many stalls does each volunteer run, including those who run none? Compare `COUNT(*)` with `COUNT(t.id)`.

<details>
<summary>Show answer</summary>

```sql
SELECT v.name, COUNT(*) AS all_rows, COUNT(t.id) AS stalls
FROM volunteers AS v
LEFT JOIN stalls AS t ON t.manager_id = v.id
GROUP BY v.name
ORDER BY v.name
LIMIT 4;
```

| name | all_rows | stalls |
|---|---|---|
| Célia Duarte | 1 | 0 |
| Duda Martins | 1 | 1 |
| Igor Vale | 1 | 0 |
| Ivone Reis | 1 | 1 |

The `LIMIT` is only there to shorten the example. `COUNT(*)` counts the row even without a match, and `COUNT(t.id)` ignores `NULL`s. That is why only the second column is right.
</details>

## Command summary

| To | Use |
|---|---|
| Add up a column | `SUM(column)` |
| Calculate the average | `AVG(column)` |
| Count different values | `COUNT(DISTINCT column)` |
| Filter groups | `HAVING` |
| Keep rows without a match | `LEFT JOIN` |
| Find rows without a match | `LEFT JOIN` with `IS NULL` |
| Choose a value by condition | `CASE WHEN ... THEN ... ELSE ... END` |
| Add up only some of the rows | `SUM(CASE ...)` |
