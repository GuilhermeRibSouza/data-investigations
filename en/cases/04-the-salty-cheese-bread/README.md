# Case 04: The salty cheese bread

**Level:** advanced · **Tool:** SQL (SQLite)

**You will practice:** `ROW_NUMBER`, `LAG`, `LEAD`, running totals with `SUM(...) OVER` and time calculations

**Before this case:** you need to know subqueries, `UNION ALL` and `WITH`. If you don't yet, start with [Case 03](../03-the-ghost-readers/README.md).

## The story

Saturday, August 8, 2026, the day of the neighborhood's best cheese bread contest. At 07:42, Lia, owner of the Sete Grãos Bakery, tastes the first batch and nearly cries: it is so salty that nobody could eat it.

The recipe is kept in a system, and anyone on the team can change it from the computer or the tablet. Lia opens the history. Before the dough was weighed, at 07:05, the last change to the salt was made by Jonas, the apprentice, who has just received an offer from the rival bakery.

**Your task:** reconstruct the morning, minute by minute, and explain how the salt got there.

> **Local vocabulary:** Brazilian cheese bread, or *pão de queijo*, is a small, chewy roll made with cassava starch and cheese.

## Getting started

1. Download the file [case04.db](case04.db).
2. Open it in [DB Browser for SQLite](https://sqlitebrowser.org/). Use a recent version, because the functions in this case don't exist in very old ones.
3. Run a test query:

```sql
SELECT * FROM employees;
```

If five people show up, you are all set.

The new commands are explained in [this case's lesson](lesson.md). If you already know them, this guide is all you need.

> Don't open `solution.md` or `generate_database.py` before you finish: both give away the ending.

## The data

Times are in the format `YYYY-MM-DD HH:MM`. All quantities are in grams, except milk and oil, which are in milliliters.

| Table | What it contains | Columns |
|---|---|---|
| `employees` | The team | `id`, `name`, `job` |
| `devices` | The devices connected to the system | `id`, `name` |
| `changes` | The history of the cheese bread recipe | `id`, `device_id`, `sequence`, `logged_at`, `employee_id`, `ingredient`, `quantity` (the new value) |
| `alarms` | The oven alarm, as noted by each device | `id`, `ring`, `device_id`, `sequence`, `logged_at` |
| `stock` | What goes in and out of the pantry, measured by the scale | `id`, `logged_at`, `ingredient`, `quantity` (negative when going out), `purpose` |
| `statements` | What people said | `id`, `employee_id`, `text` |

How it works:

- **`logged_at`** is the time shown on the device's own clock. In the stock, it is the time on the scale's clock.
- **`sequence`** is a counter on each device. With each change or alarm it goes up by 1, whatever time is recorded.
- **`ring`** identifies each time the oven alarm went off. The same ring reaches every device at the same instant.
- **The history is sorted by `logged_at`.** The most recent change to each ingredient is the one that counts.

## The missions

Missions 1 to 6 have one hint each. The last three have none.

### Mission 1: the scene (review)

Read the statements. Then show the changes to the salt with the name of the person who made each one. How much salt does the stock record for the 07:05 dough?

<details>
<summary>Hint</summary>

These are three simple queries. In the stock, filter by the ingredient and the time.
</details>

### Mission 2: the 07:05 recipe

According to the history, what was the value in force for **each** ingredient at 07:05 on Saturday, and who set it? Use a single query. Does the salt match the stock?

<details>
<summary>Hint</summary>

Number the changes to each ingredient, from the most recent to the oldest, with `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ... DESC)`. Then keep number 1.
</details>

### Mission 3: before and after

For each change made on Saturday, show the previous value next to the new one. What was done to the salt that was not done to the other ingredients?

<details>
<summary>Hint</summary>

`LAG(quantity) OVER (PARTITION BY ingredient ORDER BY logged_at)`. Calculate the `LAG` over the whole week and filter Saturday afterwards.
</details>

### Mission 4: can the scale be trusted?

Show the salt balance after each movement. Compare the final balance with what Lia found in the jar.

<details>
<summary>Hint</summary>

`SUM(quantity) OVER (ORDER BY logged_at)` adds up every row up to the current one.
</details>

### Mission 5: time doesn't go backwards

For each device, put the changes and alarms together in counter order and compare each time with the previous one. Find something impossible.

<details>
<summary>Hint</summary>

Combine the two tables with `UNION ALL`. Use `LAG(logged_at)`, separating by device and sorting by `sequence`.
</details>

### Mission 6: set the clocks

Use the alarm rings to measure the difference, in minutes, between the tablet and the oven. Is it always the same?

<details>
<summary>Hint</summary>

Join `alarms` with itself on `ring`. `strftime('%s', logged_at)` converts a time into seconds.
</details>

### Mission 7: the true order

Correct the times and redo Mission 3 for the salt. Justify which records you corrected and which ones you left as they were.

### Mission 8: the proof

A good correction has to explain **all** of the week's cheese bread doughs, not just Saturday's. Compare the salt used in each one with the value in force in the recipe at that moment.

### Mission 9: the timeline

Bring together in a single list, in the true order, everything that happened to the cheese bread salt on Saturday, with the alarm rings as a reference.

## Your conclusion

Copy the template and answer in your own words:

```text
What happened to the salt, in order:
Why the history told a different story:
Which records I corrected, by how much and why:
How I know my correction is right:
What each statement gets right, gets wrong or leaves open:
My confidence (low, medium or high) and why:
What the data does not show:
What the bakery should change:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, bakery and data are fictional.
