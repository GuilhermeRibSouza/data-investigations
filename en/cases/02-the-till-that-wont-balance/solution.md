# Solution to Case 02

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The queries below are one possible path. If yours is different and reaches the same result, it is also correct.

## Mission 1: listen to the neighbors

```sql
SELECT t.name AS stall, v.name AS manager
FROM stalls AS t
JOIN volunteers AS v ON v.id = t.manager_id;
```

| stall | manager |
|---|---|
| Pastel | Duda Martins |
| Drinks | Nando Alves |
| Corn | Ivone Reis |
| Sweets | Paulo Siqueira |
| Fishing Game | Tainá Lopes |

```sql
SELECT v.name, d.text
FROM statements AS d
JOIN volunteers AS v ON v.id = d.volunteer_id;
```

There are seven statements. The one about the bike stands out, but it says nothing about the till. Rafa's looks like a mere technical detail, and it is the most important one.

## Mission 2: how much came in?

```sql
SELECT t.name, c.cash_counted + c.pix_received AS received
FROM closings AS c
JOIN stalls AS t ON t.id = c.stall_id
ORDER BY received DESC;
```

| name | received |
|---|---|
| Pastel | 1590 |
| Drinks | 1366 |
| Corn | 726 |
| Sweets | 662 |
| Fishing Game | 634 |

```sql
SELECT SUM(cash_counted + pix_received) AS received
FROM closings;
```

| received |
|---|
| 4978 |

## Mission 3: redo the report

```sql
SELECT t.name, SUM(s.amount) AS reported
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
LEFT JOIN payments AS p ON p.sale_id = s.id
GROUP BY t.name
ORDER BY reported DESC;
```

| name | reported |
|---|---|
| Pastel | 1920 |
| Drinks | 1432 |
| Corn | 758 |
| Fishing Game | 684 |
| Sweets | 670 |

Subtracting what was received, the differences are: Pastel R$ 330, Drinks R$ 66, Fishing Game R$ 50, Corn R$ 32 and Sweets R$ 8. The total is R$ 486, the same as in the report.

Reaching the same number doesn't prove it is right. **We repeated the same query, so we repeated its mistakes too.**

## Mission 4: count the rows

```sql
SELECT COUNT(*) AS all_rows, COUNT(DISTINCT s.id) AS sales
FROM sales AS s
LEFT JOIN payments AS p ON p.sale_id = s.id;
```

| all_rows | sales |
|---|---|
| 316 | 301 |

There are 15 more rows than sales. Something was added up more than once.

## Mission 5: what is repeated?

```sql
SELECT s.id, t.name, s.amount, COUNT(*) AS payments
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
JOIN payments AS p ON p.sale_id = s.id
GROUP BY s.id, t.name, s.amount
HAVING COUNT(*) > 1
ORDER BY t.name, s.id;
```

| id | name | amount | payments |
|---|---|---|---|
| 200 | Corn | 16 | 2 |
| 275 | Corn | 14 | 2 |
| 35 | Drinks | 22 | 2 |
| 152 | Drinks | 18 | 2 |
| 219 | Fishing Game | 24 | 2 |
| 255 | Fishing Game | 26 | 2 |
| 30 | Pastel | 36 | 2 |
| 38 | Pastel | 38 | 2 |
| 44 | Pastel | 24 | 2 |
| 57 | Pastel | 28 | 2 |
| 75 | Pastel | 38 | 2 |
| 133 | Pastel | 40 | 2 |
| 209 | Pastel | 34 | 2 |
| 225 | Pastel | 32 | 2 |
| 242 | Pastel | 30 | 2 |

Fifteen sales were paid in two parts. When the tables were joined, each one became two rows, and the **full** amount was added twice. Nine of them are from the pastel stall.

Without the `JOIN`, the repetition disappears:

```sql
SELECT SUM(amount) AS without_repeats
FROM sales;
```

| without_repeats |
|---|
| 5044 |

The repetition added 5,464 − 5,044 = **R$ 420**.

**What if customers paid twice?** That hypothesis is worth ruling out. Compare the amount of each sale with the sum of its payments:

```sql
SELECT s.id, s.amount, SUM(p.amount) AS paid, COUNT(DISTINCT p.method) AS methods
FROM sales AS s
JOIN payments AS p ON p.sale_id = s.id
GROUP BY s.id, s.amount
HAVING COUNT(*) > 1
ORDER BY s.id;
```

The first three of the 15 rows:

| id | amount | paid | methods |
|---|---|---|---|
| 30 | 36 | 36 | 2 |
| 35 | 22 | 22 | 2 |
| 38 | 38 | 38 | 2 |

In all 15 sales, `paid` equals `amount`, and there is always one part in Pix and another in cash. Nobody was charged twice: the repetition exists only in the report query.

## Mission 6: sales without payment

```sql
SELECT s.id, t.name, s.amount, s.status
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
LEFT JOIN payments AS p ON p.sale_id = s.id
WHERE p.id IS NULL
ORDER BY s.id;
```

| id | name | amount | status |
|---|---|---|---|
| 117 | Pastel | 14 | cancelled |
| 199 | Sweets | 10 | cancelled |
| 300 | Drinks | 14 | cancelled |
| 301 | Pastel | 10 | cancelled |

All of them were cancelled. Nobody paid for them, but the report counted them: **R$ 48**.

## Mission 7: separate by status

```sql
SELECT t.name,
       SUM(CASE WHEN s.status = 'completed' THEN s.amount ELSE 0 END) AS completed,
       SUM(CASE WHEN s.status = 'cancelled' THEN s.amount ELSE 0 END) AS cancelled
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
GROUP BY t.name
ORDER BY t.name;
```

| name | completed | cancelled |
|---|---|---|
| Corn | 728 | 0 |
| Drinks | 1378 | 14 |
| Fishing Game | 634 | 0 |
| Pastel | 1596 | 24 |
| Sweets | 660 | 10 |

## Mission 8: the correct report

```sql
SELECT t.name,
       SUM(s.amount) AS sold,
       c.cash_counted + c.pix_received AS received,
       SUM(s.amount) - (c.cash_counted + c.pix_received) AS difference
FROM sales AS s
JOIN stalls AS t ON t.id = s.stall_id
JOIN closings AS c ON c.stall_id = t.id
WHERE s.status = 'completed'
GROUP BY t.name, c.cash_counted, c.pix_received
ORDER BY difference DESC;
```

| name | sold | received | difference |
|---|---|---|---|
| Drinks | 1378 | 1366 | 12 |
| Pastel | 1596 | 1590 | 6 |
| Corn | 728 | 726 | 2 |
| Fishing Game | 634 | 634 | 0 |
| Sweets | 660 | 662 | -2 |

The total difference drops from R$ 486 to **R$ 18**. The biggest one isn't even at the pastel stall anymore. For Sweets, the negative sign means there was R$ 2 too much.

## Mission 9: what was left

```sql
SELECT t.name,
       SUM(CASE WHEN p.method = 'cash' THEN p.amount ELSE 0 END) AS cash_recorded,
       c.cash_counted,
       SUM(CASE WHEN p.method = 'pix' THEN p.amount ELSE 0 END) AS pix_recorded,
       c.pix_received
FROM payments AS p
JOIN sales AS s ON s.id = p.sale_id
JOIN stalls AS t ON t.id = s.stall_id
JOIN closings AS c ON c.stall_id = t.id
GROUP BY t.name, c.cash_counted, c.pix_received
ORDER BY t.name;
```

| name | cash_recorded | cash_counted | pix_recorded | pix_received |
|---|---|---|---|---|
| Corn | 234 | 232 | 494 | 494 |
| Drinks | 596 | 584 | 782 | 782 |
| Fishing Game | 314 | 314 | 320 | 320 |
| Pastel | 600 | 594 | 996 | 996 |
| Sweets | 300 | 302 | 360 | 360 |

Pix matches at every stall. The difference is only in the cash, spread out in small amounts, and one stall even had extra. That fits mistakes with change, but it doesn't prove that is what they were.

At the pastel stall, R$ 6 was missing. Igor took over at 20:00, but there was a single closing, at the end of the party. So the data doesn't say whether the difference arose during Duda's time or Igor's.

## Model conclusion

> **Where the R$ 486 comes from:**
>
> | Part | Amount | Confidence |
> |---|---|---|
> | Sales paid in two parts and added twice | R$ 420 | High |
> | Cancelled sales included in the total | R$ 48 | High |
> | Difference in the cash, perhaps from mistakes with change | R$ 18 | Low as to the cause |
>
> **Evidence:** the report adds up 15 more rows than there are sales; 15 sales have two payments, which add up exactly to the amount of each sale; the four sales without payment are cancelled; Pix matches at every stall.
>
> **Why the pastel stall looked suspicious:** nine of the 15 repeated sales are from there. The orders were bigger, and Duda said that families combined Pix with cash.
>
> **What the data does not show:** the cause of the R$ 18, during whose shift at the pastel stall the R$ 6 went missing, and any sale that wasn't recorded. The bike doesn't appear in any table and isn't evidence of anything.
>
> **What I would say in the group chat:** "The report had a calculation error. The real difference is R$ 18, spread across the stalls, and it doesn't point to anyone."

## Epilogue

Rafa fixed the report, apologized to Duda and promised never to do math after midnight again. Zeca deleted the comment about the bike and, the following week, asked for a ride on it.

The R$ 18 was written down as an "unexplained difference". For the next party, Célia has already set aside a jar of small bills for change.

## What to take from this case

- **A ready-made number also needs investigating.** Ask how it was calculated.
- **A query without errors isn't necessarily a correct query.** The database answered exactly what was asked, but the question was wrong.
- **Before adding up, ask what each row represents.** After the `JOIN`, each row stopped being a sale and became a payment.
- **Count before and after the `JOIN`.** If the number of rows changed, find out why.
- **A small unexplained difference can stay unexplained.** It is better to record it than to invent a cause.
