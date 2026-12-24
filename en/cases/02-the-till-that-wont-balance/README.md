# Case 02: The till that won't balance

**Level:** beginner · **Tool:** SQL (SQLite)

**You will practice:** `SUM`, `COUNT(DISTINCT ...)`, `HAVING`, `LEFT JOIN` and `CASE`

**Before this case:** you need to know `WHERE`, `JOIN` and `GROUP BY`. If you don't yet, start with [Case 01](../01-the-warehouse-disappearance/README.md).

## The story

Monday, June 22, 2026. The June festival on Acácias Street was a success, until Célia, the treasurer, opened the sales report:

| | Amount |
|---|---|
| Sold, according to the report | R$ 5,464 |
| Received, in cash and Pix | R$ 4,978 |
| **Difference** | **R$ 486** |

The biggest gap is at the pastel stall, run by Duda, who left the party early and showed up on Sunday with a new bike. The street's group chat is already talking.

**Your task:** explain where the R$ 486 comes from before anyone gets accused.

> **Local vocabulary:** a *pastel* is a crispy fried pastry with a filling. Pix is Brazil's instant payment system. R$ is the symbol for the real, the Brazilian currency.

## Getting started

1. Download the file [case02.db](case02.db).
2. Open it in [DB Browser for SQLite](https://sqlitebrowser.org/), the same program used in Case 01.
3. Run a test query:

```sql
SELECT * FROM stalls;
```

If five stalls show up, you are all set.

The new commands are explained in [this case's lesson](lesson.md). If you already know them, this guide is all you need.

> Don't open `solution.md` or `generate_database.py` before you finish: both give away the ending.

## The data

The party was on Saturday, June 20, 2026, from 16:00 to 22:00. Amounts are in reais, with no cents.

| Table | What it contains | Columns |
|---|---|---|
| `volunteers` | Who helped at the party | `id`, `name`, `role` |
| `stalls` | The stalls and the people in charge | `id`, `name`, `manager_id` |
| `sales` | Each recorded sale | `id`, `stall_id`, `sold_at`, `amount`, `status` (`completed` or `cancelled`) |
| `payments` | The payments for each sale | `id`, `sale_id`, `method` (`cash` or `pix`), `amount` |
| `closings` | What each stall actually received | `id`, `stall_id`, `cash_counted`, `pix_received` |
| `statements` | What people said | `id`, `volunteer_id`, `text` |

### The report query

This is how Rafa calculated the total sold:

```sql
SELECT SUM(s.amount) AS sold
FROM sales AS s
LEFT JOIN payments AS p ON p.sale_id = s.id;
```

## The missions

Try to solve each one before opening the hint.

### Mission 1: listen to the neighbors (review)

Show each stall with the name of the person in charge. Then show each statement with the name of the person who gave it.

<details>
<summary>Hint</summary>

These are two queries, each with a `JOIN` to `volunteers`. Check which column points to the person in each table.
</details>

### Mission 2: how much came in?

Show the total received by each stall, adding cash and Pix. Then calculate the total for the party and compare it with the amount in the story.

<details>
<summary>Hint</summary>

You can add two columns of the same row with `+`. To add up several rows, use `SUM(...)`.
</details>

### Mission 3: redo the report

Run the report query and confirm the total. Then adapt it to show the amount per stall. Which one has the biggest gap compared with what it received? Write down your suspicion.

<details>
<summary>Hint</summary>

Keep the `LEFT JOIN` as it is. Add a `JOIN` with `stalls` and group by the name.
</details>

### Mission 4: count the rows

In the report query, how many rows were added up? And how many different sales are in it?

<details>
<summary>Hint</summary>

Replace `SUM` with `COUNT(*)` and with `COUNT(DISTINCT s.id)`. Should the two numbers be equal?
</details>

### Mission 5: what is repeated?

Find the sales with more than one payment and show the stall and amount for each. Then find out how much the repetition added to the report.

<details>
<summary>Hint 1</summary>

Join `sales` and `payments`, group by sale and use `HAVING COUNT(*) > 1`.
</details>

<details>
<summary>Hint 2</summary>

Add up `amount` straight from the `sales` table, with no `JOIN` at all, and compare it with the report total.
</details>

### Mission 6: sales without payment

Are there any sales with no payment at all? What do they have in common?

<details>
<summary>Hint</summary>

`LEFT JOIN` keeps the sales even when they have no match in `payments`. In those cases, the `payments` columns are `NULL`.
</details>

### Mission 7: separate by status

In a single query, show for each stall the amount of completed sales in one column and of cancelled sales in another.

<details>
<summary>Hint</summary>

Use `SUM(CASE WHEN status = '...' THEN amount ELSE 0 END)`, once for each column.
</details>

### Mission 8: the correct report

Calculate the amount sold per stall without the repetitions and without the cancelled sales. Next to it, show the amount received and the difference.

<details>
<summary>Hint 1</summary>

You don't need the `payments` table. Filter the completed sales and add them up.
</details>

<details>
<summary>Hint 2</summary>

Each stall has only one closing, so joining `closings` does not repeat the sales. Include in `GROUP BY` the columns that are not inside `SUM`.
</details>

### Mission 9: what was left

There is still a small difference. Compare the recorded payments with each stall's closing. Is it in the cash or in the Pix?

<details>
<summary>Hint</summary>

Add up the payments per stall, with one column for each `method`, using `CASE`. Then compare with `closings`.
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
Where the R$ 486 comes from (each part and its amount):
Evidence that supports this:
Why the pastel stall looked the most suspicious:
My confidence in each part (low, medium or high) and why:
What the data does not show:
What I would say in the street's group chat:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, party and data are fictional.
