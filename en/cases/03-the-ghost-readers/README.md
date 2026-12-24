# Case 03: The ghost readers

**Level:** intermediate · **Tool:** SQL (SQLite)

**You will practice:** subqueries, `TRIM`, `LOWER`, `REPLACE`, `substr`, `UNION`, `UNION ALL` and `WITH`

**Before this case:** you need to know `LEFT JOIN`, `HAVING` and `COUNT(DISTINCT ...)`. If you don't yet, start with [Case 02](../02-the-till-that-wont-balance/README.md).

## The story

Monday, June 15, 2026. The neighborhood library has retired its old loan notebook and now uses a system. Lúcia, the coordinator, printed the first report of outstanding loans and got a fright: **14 loans not returned, in the names of four readers who don't exist in the registry.**

The notebook was typed up by Otávio, a volunteer who collects old books. The joke is already going around the shelves: he must have made up the readers to grow his own collection. Otávio didn't find it funny.

**Your task:** find out who the ghosts are and explain each of the 14 outstanding loans.

## Getting started

1. Download the file [case03.db](case03.db).
2. Open it in [DB Browser for SQLite](https://sqlitebrowser.org/).
3. Run a test query:

```sql
SELECT * FROM outstanding;
```

If you get 14 rows, you are all set.

The new commands are explained in [this case's lesson](lesson.md). If you already know them, this guide is all you need.

> Don't open `solution.md` or `generate_database.py` before you finish: both give away the ending.

## The data

The library has a single copy of each book, and loans last 14 days.

| Table | What it contains | Columns |
|---|---|---|
| `readers` | The official registry | `id`, `name`, `birth_year`, `phone`, `address` |
| `books` | The collection | `id`, `title` |
| `notebook` | The old records, as they were written | `id`, `date` (`MM/DD/YYYY`), `type` (`checkout` or `return`), `book_id`, `reader`, `phone` |
| `system` | The new records | `id`, `date` (`YYYY-MM-DD`), `type`, `book_id`, `reader`, `phone` |
| `outstanding` | The report of outstanding loans | `id`, `book_id`, `reader`, `checked_out` (`YYYY-MM-DD`) |
| `statements` | What people said | `id`, `name`, `role`, `text` |

In `notebook` and `system`, the person is identified by the name written at the desk, not by an `id`. The notebook's dates have the month first: `03/16/2026` is March 16.

### How the report decides

The program reads the notebook and the system. To it, a checkout is outstanding when there is no return with:

- the same book;
- the reader's name spelled **exactly** the same;
- a date equal to or later than the checkout date.

## The missions

From this case on, each mission has at most one hint. The last two have none.

### Mission 1: read the report (review)

Show the outstanding loans with the title of each book. There are 14 rows, but how many different books? Read the statements too.

<details>
<summary>Hint</summary>

Use `COUNT(*)` and `COUNT(DISTINCT ...)`, as in Case 02. While you are at it, take a careful look at the checkout dates.
</details>

### Mission 2: find the ghosts

List the names that appear in `notebook` and are not in `readers`. Do the same with `system`.

<details>
<summary>Hint</summary>

`WHERE reader NOT IN (SELECT ... FROM readers)`. To see spaces, show the name between brackets: `'[' || reader || ']'`.
</details>

### Mission 3: take off the sheets

Write an expression that turns the four names into one, always in the same way.

<details>
<summary>Hint</summary>

Put one function inside another: first `TRIM`, then `LOWER` and, finally, one `REPLACE` for each problem that remains.
</details>

### Mission 4: check the dates

Convert the notebook's dates to `YYYY-MM-DD`. Then compare the notebook's checkouts with the dates shown in the report. Which ones are different, and why?

<details>
<summary>Hint</summary>

Cut out the year, month and day with `substr` and join them with `||`. To compare, join `outstanding` and `notebook` by book and reader, for checkouts only.
</details>

### Mission 5: bring the two worlds together

Build a single list with every record from the notebook and the system, with names and dates already standardized. How many rows does it have?

<details>
<summary>Hint</summary>

These are two queries with the same columns, in the same order, combined with `UNION ALL`.
</details>

### Mission 6: look for repeats

Replace `UNION ALL` with `UNION`. What happens to the total? Find out which records cause the difference.

<details>
<summary>Hint</summary>

Use the `UNION ALL` list as if it were a table, inside `FROM`. Then group by every column and filter with `HAVING`.
</details>

### Mission 7: redo the report

Apply the report's rule to the clean list without repeats. Organize the query into steps using `WITH`. How many outstanding loans are left?

<details>
<summary>Hint</summary>

Three steps: `movements`, `checkouts` and `returns`. At the end, a `LEFT JOIN` with the rule's three conditions in the `ON`.
</details>

### Mission 8: make the call

Lúcia has the phone in her hand. Who should she contact, and what is the address?

### Mission 9: explain everything

Classify the 14 outstanding loans by cause, so that each one appears in a single group and the total is 14. Support each group with a query.

## Your conclusion

Copy the template and answer in your own words:

```text
Who the ghost readers are:
The 14 outstanding loans, separated by cause:
Who the library should contact, and about which book:
How I can be sure it is that person:
What the data does not show:
What I would say to Otávio:
What the library should change:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, library, books and data are fictional.
