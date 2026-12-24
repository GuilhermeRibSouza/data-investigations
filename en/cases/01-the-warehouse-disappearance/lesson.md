# Lesson for Case 01: learn SQL by investigating

This lesson is for people who have never used SQL. You learn a command, practice it on data that gives nothing away, and then use it in one of the case's missions.

If you already know SQL and only want the challenge, go straight to the [case guide](README.md).

**How to study:**
- Keep this lesson and the [case guide](README.md) open side by side. The full missions and hints are in the guide.
- Type the queries instead of copying them. Making mistakes and fixing them is part of the process.
- Write down your suspicions. Changing your mind is a good sign.
- Don't open `solution.md` or `generate_database.py` before the end: both give away the ending.

## Step 0: preparation

Read the story and follow the "Getting started" section of the [case guide](README.md). Come back here with `case01.db` open.

A database stores information in **tables**. Each **row** is a record, and each **column** is a type of information. In `employees`, each row is a person, and the columns are `id`, `name` and `job`.

The `id` is a number that identifies each row. It will matter in Step 2.

SQL is the language we use to ask the database questions. Each question is called a **query**.

> **Investigator's question:** read the list of tables in the guide. What questions can they answer? And which ones would go unanswered?

## Step 1: the scene

### Choosing columns and sorting

```sql
SELECT job, name
FROM employees
ORDER BY job
LIMIT 3;
```

| job | name |
|---|---|
| Buyer | Helena Prado |
| Cleaner | Neide Barbosa |
| Coordinator | Marta Figueiredo |

- `SELECT` says which columns you want. A `*` brings them all.
- `FROM` says which table.
- `ORDER BY` sorts the result. For the reverse order, add `DESC`.
- `LIMIT` shows only the first rows.
- The semicolon ends the query.

**Practice 1.** In `shifts`, show `employee_id`, `starts_at` and `ends_at` for the three shifts that started first.

<details>
<summary>Show answer</summary>

```sql
SELECT employee_id, starts_at, ends_at
FROM shifts
ORDER BY starts_at
LIMIT 3;
```

The first shift starts on March 9, at 06:00.
</details>

**Now in the case:** do **Mission 1**.

### Filtering rows

`WHERE` keeps only the rows that meet a condition:

```sql
SELECT name, job
FROM employees
WHERE job = 'Stock checker';
```

| name | job |
|---|---|
| Caio Menezes | Stock checker |
| Lívia Sampaio | Stock checker |

Text goes between single quotes, and `=` requires the exact text. To search for just a part of it, use `LIKE`. The `%` means "anything here":

```sql
SELECT name, job
FROM employees
WHERE job LIKE '%technician%';
```

| name | job |
|---|---|
| Tiago Nunes | IT technician |

**Practice 2.** Find the security guards using `LIKE` and only the fragment `guard`.

<details>
<summary>Show answer</summary>

```sql
SELECT name, job
FROM employees
WHERE job LIKE '%guard%';
```

There are two people: Jorge and Osvaldo.
</details>

### When a field is empty

`NULL` means there is **no information** in that field. It is not zero, and it is not blank text. You will come across a `NULL` in the next mission.

**Now in the case:** do **Mission 2**. The result should have one row.

> **Investigator's question:** does "there is no record" mean the same as "it didn't happen"?

## Step 2: the accounts

Many tables store only the person's number, in `employee_id`. The name is in `employees`. `JOIN` brings the two together:

```sql
SELECT e.name, s.starts_at, s.ends_at
FROM shifts AS s
JOIN employees AS e ON e.id = s.employee_id
ORDER BY s.starts_at
LIMIT 3;
```

| name | starts_at | ends_at |
|---|---|---|
| Jorge Antunes | 2026-03-09 06:00 | 2026-03-09 18:00 |
| Marta Figueiredo | 2026-03-09 07:00 | 2026-03-09 16:00 |
| Bruno Tavares | 2026-03-09 07:00 | 2026-03-09 16:00 |

- `AS s` and `AS e` create aliases, so you don't have to repeat the table name.
- `ON` says how the rows match: the person's `id` equals the shift's `employee_id`.
- `e.name` means "the `name` column of the table with the alias `e`".

**Practice 3.** Show the start and end of all of Helena Prado's shifts, with her name on every row.

<details>
<summary>Show answer</summary>

```sql
SELECT e.name, s.starts_at, s.ends_at
FROM shifts AS s
JOIN employees AS e ON e.id = s.employee_id
WHERE e.name = 'Helena Prado'
ORDER BY s.starts_at;
```

There are five shifts, one per day.
</details>

**Now in the case:** do **Mission 3**. There are seven statements. Write down the last moment the box was seen and the time it was noticed missing.

> **Investigator's question:** in each statement, what did the person see, and what is just their impression?

## Step 3: the suspect

`AND` requires every condition to be true. `BETWEEN` filters an interval, including its start and end:

```sql
SELECT employee_id, direction, logged_at
FROM access_log
WHERE location = 'Front Desk'
  AND logged_at BETWEEN '2026-03-10 06:00' AND '2026-03-10 07:30'
ORDER BY logged_at;
```

| employee_id | direction | logged_at |
|---|---|---|
| 9 | out | 2026-03-10 06:04 |
| 4 | in | 2026-03-10 06:55 |
| 1 | in | 2026-03-10 06:57 |
| 2 | in | 2026-03-10 07:00 |

Comparing dates like this works because they are written as year, month, day and time.

**Practice 4.** Who **entered** the Dock on March 10? Show the name and the time.

<details>
<summary>Show answer</summary>

```sql
SELECT e.name, a.logged_at
FROM access_log AS a
JOIN employees AS e ON e.id = a.employee_id
WHERE a.location = 'Dock'
  AND a.direction = 'in'
  AND a.logged_at BETWEEN '2026-03-10 00:00' AND '2026-03-10 23:59'
ORDER BY a.logged_at;
```

The query should return five rows.
</details>

**Now in the case:** do **Mission 4**, using the two times you wrote down. The result should have five rows.

Stop and write: who is your main suspect, and why?

Then do **Mission 5**.

> **Investigator's question:** what other explanation would fit what you just saw? Did your suspicion get stronger or weaker?

## Step 4: the silence

Sometimes a count shows more than a list. `COUNT(*)` counts rows, and `GROUP BY` makes one count for each group:

```sql
SELECT location, COUNT(*) AS records
FROM access_log
WHERE logged_at BETWEEN '2026-03-10 00:00' AND '2026-03-10 23:59'
GROUP BY location
ORDER BY location;
```

| location | records |
|---|---|
| Break Room | 28 |
| Dock | 10 |
| Front Desk | 24 |
| Maintenance Room | 4 |
| Office | 30 |
| Storeroom | 18 |

To group by day or filter by hour, extract that part of the time:

| Function | Result for `'2026-03-10 14:35'` |
|---|---|
| `date(logged_at)` | `2026-03-10` |
| `strftime('%H', logged_at)` | `14` |

The result of `strftime` is text, so compare it using quotes: `= '14'`.

**Practice 5.** Count the Front Desk records for each day.

<details>
<summary>Show answer</summary>

```sql
SELECT date(logged_at) AS day, COUNT(*) AS records
FROM access_log
WHERE location = 'Front Desk'
GROUP BY day
ORDER BY day;
```

March 13 has far fewer records. The reason is simple: the data was extracted at 09:00 in the morning. Before interpreting a number, check what period it covers.
</details>

**Now in the case:** do **Mission 6**. Compare the days that appear with the days you expected to see.

> **Investigator's question:** go back to the list from Mission 4. Is it complete?

## Step 5: the reconstruction

### Who was there at a given moment?

A shift includes a moment when it starts before that moment and ends after it. `<=` means "less than or equal to", and `>=` means "greater than or equal to":

```sql
SELECT e.name, s.starts_at, s.ends_at
FROM shifts AS s
JOIN employees AS e ON e.id = s.employee_id
WHERE s.starts_at <= '2026-03-10 06:30'
  AND s.ends_at >= '2026-03-10 06:30';
```

| name | starts_at | ends_at |
|---|---|---|
| Jorge Antunes | 2026-03-10 06:00 | 2026-03-10 18:00 |

For a whole period, compare `starts_at` with the beginning of the period and `ends_at` with its end.

**Practice 6.** Who was on shift on March 10, at 15:00?

<details>
<summary>Show answer</summary>

```sql
SELECT e.name, s.starts_at, s.ends_at
FROM shifts AS s
JOIN employees AS e ON e.id = s.employee_id
WHERE s.starts_at <= '2026-03-10 15:00'
  AND s.ends_at >= '2026-03-10 15:00'
ORDER BY e.name;
```

There are ten people.
</details>

**Now in the case:** do **Mission 7** with the period you found in Mission 6. For people's movements, look at the whole 22:00 hour and every location.

Build a timeline with what you found, including the tickets.

### Is this unusual?

You can only call something strange when you know what normal looks like. Compare the same person and the same place across several days.

**Practice 7.** How many times a day did Rita Camargo enter the Storeroom on March 9, 10 and 11?

<details>
<summary>Show answer</summary>

```sql
SELECT date(a.logged_at) AS day, COUNT(*) AS visits
FROM access_log AS a
JOIN employees AS e ON e.id = a.employee_id
WHERE e.name = 'Rita Camargo'
  AND a.location = 'Storeroom'
  AND a.direction = 'in'
  AND a.logged_at BETWEEN '2026-03-09 00:00' AND '2026-03-11 23:59'
GROUP BY day
ORDER BY day;
```

| day | visits |
|---|---|
| 2026-03-09 | 3 |
| 2026-03-10 | 3 |
| 2026-03-11 | 3 |
</details>

**Now in the case:** do **Mission 8**.

> **Investigator's question:** does what you found break the routine? Is there an innocent reason for it?

## Step 6: the last piece

`IN` accepts several values at once:

```sql
SELECT name, job
FROM employees
WHERE job IN ('Buyer', 'Coordinator')
ORDER BY name;
```

| name | job |
|---|---|
| Helena Prado | Buyer |
| Marta Figueiredo | Coordinator |

To find empty fields, use `IS NULL`. For the ones that are filled in, use `IS NOT NULL`. Writing `= NULL` doesn't cause an error, but it doesn't find anything either.

**Practice 8.** How many tickets have not been closed yet? Use `COUNT(*)`.

<details>
<summary>Show answer</summary>

```sql
SELECT COUNT(*) AS still_open
FROM tickets
WHERE closed_at IS NULL;
```

There are two.
</details>

**Now in the case:** do **Mission 9**. The result should have one row.

> **Investigator's question:** do your clues prove what happened, or only suggest it?

## Step 7: the verdict

Copy the conclusion template from the [case guide](README.md) and answer in your own words. Before you finish, check that you:

- [ ] said who probably moved the box, and why;
- [ ] presented at least three pieces of evidence, each with its own query;
- [ ] explained why the first suspect looked guilty;
- [ ] separated what the data shows from what you deduced;
- [ ] mentioned at least one thing the data does not prove;
- [ ] proposed a next step before accusing anyone.

All checked? Open the [annotated solution](solution.md) and find out how the story ends.

## Command summary

| To | Use |
|---|---|
| Choose columns from a table | `SELECT ... FROM ...` |
| Filter rows | `WHERE` |
| Search for part of a text | `LIKE '%part%'` |
| Combine conditions | `AND` |
| Filter an interval | `BETWEEN ... AND ...` |
| Accept several values | `IN (..., ...)` |
| Find empty fields | `IS NULL` |
| Join tables | `JOIN ... ON ...` |
| Count by group | `COUNT(*)` with `GROUP BY` |
| Sort and limit | `ORDER BY` and `LIMIT` |
