# Case 01: The warehouse disappearance

**Level:** basic · **Tool:** SQL (SQLite)

**You will practice:** `SELECT`, `WHERE`, `LIKE`, `ORDER BY`, `JOIN`, `BETWEEN`, `GROUP BY` and `NULL`

## The story

Friday, March 13, 2026, 07:30 in the morning. At the Boa Vista Warehouse, Marta goes to fetch the day's big surprise: the new coffee maker, which the whole team chipped in to buy.

Shelf P-07 is empty.

By 08:00, the hallway already has a suspect: Caio was seen leaving late at night with a box under his arm, and he won't say what was in it. Before the gossip turns into an accusation, Marta asks for your help.

**Your task:** find out what probably happened to the coffee maker, and say how much certainty the data allows.

## Getting started

1. Download the file [case01.db](case01.db).
2. Install [DB Browser for SQLite](https://sqlitebrowser.org/), which is free.
3. In the program, open `case01.db` and go to the tab where you execute SQL.
4. Run your first query:

```sql
SELECT * FROM employees;
```

If 12 people show up, you are all set.

> Don't open `solution.md` or `generate_database.py` before you finish: both give away the ending.

## The data

The data was extracted on March 13, 2026, at 09:00. Dates and times are text in the format `YYYY-MM-DD HH:MM`, such as `'2026-03-12 18:08'`.

| Table | What it contains | Columns |
|---|---|---|
| `employees` | Who works at the warehouse | `id`, `name`, `job` |
| `shifts` | Scheduled working hours | `id`, `employee_id`, `starts_at`, `ends_at` |
| `access_log` | Records from the badge readers | `id`, `employee_id`, `location`, `direction` (`in` or `out`), `logged_at` |
| `deliveries` | Items received and kept in the Storeroom | `id`, `description`, `recipient_id`, `weight_kg`, `shelf`, `received_at`, `picked_up_at` |
| `tickets` | Repair and support requests | `id`, `opened_by`, `location`, `description`, `opened_at`, `closed_at` |
| `statements` | What people said | `id`, `employee_id`, `text` |

The columns `employee_id`, `recipient_id` and `opened_by` point to `employees.id`. A `NULL` field has no information.

## The missions

Try to solve each one before opening the hint.

### Mission 1: meet the team

List everyone's name and job, in alphabetical order.

<details>
<summary>Hint</summary>

`SELECT` picks the columns, `FROM` names the table and `ORDER BY` sets the order.
</details>

### Mission 2: find the coffee maker

Locate the coffee maker in `deliveries`. When did it arrive? How much does it weigh? What does the `picked_up_at` field tell you, and what does it not tell you?

<details>
<summary>Hint</summary>

Use `WHERE description LIKE '%word%'` to search for part of a text.
</details>

### Mission 3: listen to the people involved

Show each statement next to the name and job of the person who gave it. During what period did the box disappear?

<details>
<summary>Hint</summary>

The name is in one table and the text is in another. Join them like this: `JOIN employees AS e ON e.id = s.employee_id`.
</details>

### Mission 4: who entered the Storeroom?

List the entries to the Storeroom between the last time the box was seen and the time Marta noticed it was missing. Who looks suspicious?

<details>
<summary>Hint</summary>

Combine three conditions with `AND`: the `location`, the `direction` and `logged_at BETWEEN '...' AND '...'`.
</details>

### Mission 5: what was in Caio's box?

Caio said he went to get "something of mine". Does the data back him up?

<details>
<summary>Hint</summary>

Look in `deliveries` for items addressed to him. Compare the pickup time and the weight with what you already know.
</details>

### Mission 6: look for the silence

Count how many records the Storeroom had **during the 22:00 hour** on each day. Does anything catch your attention? Then look for an explanation in `tickets`.

<details>
<summary>Hint 1</summary>

`date(logged_at)` returns the day, and `strftime('%H', logged_at) = '22'` filters the hour. Group with `GROUP BY`.
</details>

<details>
<summary>Hint 2</summary>

Notice the day that does **not** appear in the result.
</details>

### Mission 7: where was everyone?

Using what you found in Mission 6, see who was working during that period and where those people went.

<details>
<summary>Hint</summary>

A shift covers a period when it starts before the period and ends after it. To follow people's movements, check every location in `access_log`, not just the Storeroom.
</details>

### Mission 8: is this normal?

One of the movements in Mission 7 deserves attention. Count how many times a day that person usually goes to that place.

<details>
<summary>Hint</summary>

Which visit happened shortly after a ticket opened by the same person? Count only the `in` rows, grouped by day.
</details>

### Mission 9: the last piece

One of the tickets mentions some shelves. Which items not yet picked up were on them?

<details>
<summary>Hint</summary>

Use `shelf IN ('...', '...')`. To find empty fields, write `IS NULL`; `= NULL` doesn't work.
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
What probably happened:
Evidence that supports this:
My confidence (low, medium or high) and why:
What the data does not show:
What I would do before accusing anyone:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, company and data are fictional.
