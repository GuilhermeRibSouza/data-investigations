# Solution to Case 03

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The queries below are one possible path. If yours is different and reaches the same result, it is also correct.

## Mission 1: read the report

```sql
SELECT o.id, b.title, o.reader, o.checked_out
FROM outstanding AS o
JOIN books AS b ON b.id = o.book_id
ORDER BY o.id;
```

```sql
SELECT COUNT(*) AS all_rows, COUNT(DISTINCT book_id) AS books
FROM outstanding;
```

| all_rows | books |
|---|---|
| 14 | 12 |

There are 14 outstanding loans, but only 12 books. Also, one checkout is dated September 2026, and the story takes place in June. The report is already showing signs that something is wrong with the report itself.

## Mission 2: find the ghosts

```sql
SELECT DISTINCT '[' || reader || ']' AS ghost
FROM notebook
WHERE reader NOT IN (SELECT name FROM readers);
```

| ghost |
|---|
| `[AURORA LINS]` |
| `[Lins, Aurora]` |
| `[ Aurora Lins]` |
| `[Aurora  Lins]` |

In `system`, the same query finds the same four names. The brackets reveal a space at the start of one name and a double space in the middle of another.

## Mission 3: take off the sheets

```sql
SELECT DISTINCT
       '[' || reader || ']' AS original,
       REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins') AS clean
FROM notebook
WHERE reader NOT IN (SELECT name FROM readers);
```

| original | clean |
|---|---|
| `[AURORA LINS]` | aurora lins |
| `[Lins, Aurora]` | aurora lins |
| `[ Aurora Lins]` | aurora lins |
| `[Aurora  Lins]` | aurora lins |

The four ghosts become a single name, and it is in the registry. Otávio didn't make anyone up: he copied what was written.

## Mission 4: check the dates

```sql
SELECT b.title, n.date AS in_notebook, o.checked_out AS in_report
FROM outstanding AS o
JOIN notebook AS n ON n.book_id = o.book_id
                  AND n.reader = o.reader
                  AND n.type = 'checkout'
JOIN books AS b ON b.id = o.book_id
WHERE substr(n.date, 7, 4) || '-' || substr(n.date, 4, 2) || '-' || substr(n.date, 1, 2)
      <> o.checked_out
ORDER BY o.id;
```

| title | in_notebook | in_report |
|---|---|---|
| Recipes for Rainy Days | 04/03/2026 | 2026-04-03 |
| Guava Paste Afternoons | 05/03/2026 | 2026-05-03 |
| The Case of the Vanished Cake | 09/03/2026 | 2026-09-03 |

The program read `04/03` as April 3, not as March 4. When the day is above 12, that swap is impossible, and it reads the date correctly. That is why the error affects only some of the dates and gives no warning.

With the checkout pushed forward, the return seems to have happened **before** it, and the report ignores it.

## Mission 5: bring the two worlds together

```sql
SELECT COUNT(*) AS all_rows
FROM (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           type, book_id,
           REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins') AS reader,
           phone
    FROM notebook
    UNION ALL
    SELECT date, type, book_id,
           REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins'),
           phone
    FROM system
) AS movements;
```

| all_rows |
|---|
| 215 |

## Mission 6: look for repeats

With `UNION`, there are 213 rows: two fewer. To see which ones:

```sql
SELECT date, type, book_id, reader, COUNT(*) AS times
FROM (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           type, book_id,
           REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins') AS reader,
           phone
    FROM notebook
    UNION ALL
    SELECT date, type, book_id,
           REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins'),
           phone
    FROM system
) AS movements
GROUP BY date, type, book_id, reader, phone
HAVING COUNT(*) > 1;
```

| date | type | book_id | reader | times |
|---|---|---|---|---|
| 2026-04-14 | checkout | 31 | aurora lins | 2 |
| 2026-04-16 | checkout | 6 | aurora lins | 2 |

These are two checkouts from the switchover week, written down in both the notebook and the system. That fits what Lúcia said. Before the cleanup, the repetition was hidden, because the names were different.

## Mission 7: redo the report

```sql
WITH movements AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           type, book_id,
           REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins') AS reader,
           phone
    FROM notebook
    UNION
    SELECT date, type, book_id,
           REPLACE(REPLACE(LOWER(TRIM(reader)), '  ', ' '), 'lins, aurora', 'aurora lins'),
           phone
    FROM system
),
checkouts AS (
    SELECT * FROM movements WHERE type = 'checkout'
),
returns AS (
    SELECT * FROM movements WHERE type = 'return'
)
SELECT c.date, b.title, c.reader, c.phone
FROM checkouts AS c
JOIN books AS b ON b.id = c.book_id
LEFT JOIN returns AS r ON r.book_id = c.book_id
                      AND r.reader = c.reader
                      AND r.date >= c.date
WHERE r.date IS NULL;
```

| date | title | reader | phone |
|---|---|---|---|
| 2026-05-22 | Ghosts for Beginners | aurora lins | 99871-5566 |

Of the 14 outstanding loans, one is left. The name is Aurora Lins, and it looks as if the case is closed.

## Mission 8: make the call

```sql
SELECT id, name, birth_year, phone, address
FROM readers
WHERE name = 'Aurora Lins';
```

| id | name | birth_year | phone | address |
|---|---|---|---|---|
| 3 | Aurora Lins | 1948 | 3344-1020 | Rua das Palmeiras, 12 |
| 13 | Aurora Lins | 2009 | 99871-5566 | Rua do Sol, 48 |

**There are two Aurora Linses.** One was born in 1948 and the other in 2009. The clean name doesn't tell you which of them has the book, but the phone number written down at checkout does:

```sql
SELECT name, birth_year, phone, address
FROM readers
WHERE phone = '99871-5566';
```

| name | birth_year | phone | address |
|---|---|---|---|
| Aurora Lins | 2009 | 99871-5566 | Rua do Sol, 48 |

It is the younger Aurora, from Rua do Sol, 48. Anyone who stopped at Mission 7 and called the first Aurora on the list went after the wrong person: according to the records, she returned everything.

Be careful with the statement by "Aurora Lins", who says she returned every book. It only gives the name, so **there is no way to know which of the two was speaking**. It is the same trap, now in another table.

This also changes the answer to Mission 2: the four ghosts are not one reader but **two**, with their records mixed together.

```sql
SELECT phone, COUNT(*) AS records, COUNT(DISTINCT reader) AS spellings
FROM (
    SELECT reader, phone FROM notebook
    UNION ALL
    SELECT reader, phone FROM system
) AS everything
WHERE phone IN ('3344-1020', '99871-5566')
GROUP BY phone;
```

| phone | records | spellings |
|---|---|---|
| 3344-1020 | 28 | 5 |
| 99871-5566 | 11 | 3 |

## Mission 9: explain everything

| Cause | Outstanding loans | Where it comes from |
|---|---|---|
| Checkout written down twice | 2 | Mission 6 |
| Day and month swapped when read | 3 | Mission 4 |
| Truly not returned | 1 | Missions 7 and 8 |
| Returned under a different spelling of the name | 8 | Query below |
| **Total** | **14** | |

The last group could be calculated by subtraction, but it is better to confirm it:

```sql
WITH returns AS (
    SELECT book_id, reader FROM notebook WHERE type = 'return'
    UNION ALL
    SELECT book_id, reader FROM system WHERE type = 'return'
)
SELECT b.title, COUNT(*) AS loans
FROM outstanding AS o
JOIN returns AS r
  ON r.book_id = o.book_id
 AND r.reader <> o.reader
 AND REPLACE(REPLACE(LOWER(TRIM(r.reader)), '  ', ' '), 'lins, aurora', 'aurora lins')
   = REPLACE(REPLACE(LOWER(TRIM(o.reader)), '  ', ' '), 'lins, aurora', 'aurora lins')
JOIN books AS b ON b.id = o.book_id
GROUP BY b.title
ORDER BY b.title;
```

| title | loans |
|---|---|
| Dona Clara's Winter | 1 |
| How to Talk to Cats | 1 |
| Memoirs of a Kettle | 1 |
| The House of Seven Leaks | 2 |
| The Last Tram of the Night | 2 |
| The Mystery of the Left Glove | 1 |
| The Owl Who Wore Glasses | 1 |
| The Tuesday Society | 1 |

There are eight books. Two of them appear with two outstanding loans: these are the checkouts written down twice, which we already counted in the first group.

Another breakdown is also right, as long as it adds up to 14 and doesn't repeat any loan. For example: six due to spelling alone, four due to spelling and double entry, three due to swapped dates and one that is real.

## Another path: comparing by phone

If you noticed that the phone number doesn't repeat in the registry, you can compare it instead of the name. That way, the cleanup from Mission 3 isn't even needed:

```sql
WITH movements AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           type, book_id, reader, phone
    FROM notebook
    UNION ALL
    SELECT date, type, book_id, reader, phone
    FROM system
)
SELECT c.date, c.book_id, c.reader, c.phone
FROM movements AS c
LEFT JOIN movements AS r ON r.type = 'return'
                        AND r.book_id = c.book_id
                        AND r.phone = c.phone
                        AND r.date >= c.date
WHERE c.type = 'checkout'
  AND r.date IS NULL;
```

| date | book_id | reader | phone |
|---|---|---|---|
| 2026-05-22 | 39 | AURORA LINS | 99871-5566 |

It is the same outstanding loan as in Mission 7, and the query already shows which Aurora it is. This path is safer, because it doesn't merge two people with the same name. It depends on the phone number having been written down correctly, and Tereza says it was always checked.

## How can you be sure of the cause?

A good explanation can **reproduce the error**. This query reads the month before the day whenever possible, as the program did, and compares names exactly as they were written:

```sql
WITH movements AS (
    SELECT CASE WHEN substr(date, 1, 2) <= '12'
                THEN substr(date, 7, 4) || '-' || substr(date, 1, 2) || '-' || substr(date, 4, 2)
                ELSE substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2)
           END AS date,
           type, book_id, reader, phone
    FROM notebook
    UNION ALL
    SELECT date, type, book_id, reader, phone
    FROM system
)
SELECT c.date, c.book_id, c.reader, c.phone
FROM movements AS c
LEFT JOIN movements AS r ON r.type = 'return'
                        AND r.book_id = c.book_id
                        AND r.reader = c.reader
                        AND r.date >= c.date
WHERE c.type = 'checkout'
  AND r.date IS NULL;
```

The result is the same 14 rows found in `outstanding`. Now fix one problem at a time. To fix the date, replace the `CASE` with the conversion from Mission 4. To fix the identity, replace `reader` with `phone` in the `ON`.

| Fix | Outstanding loans left |
|---|---|
| None | 14 |
| Dates only | 11 |
| Identity only | 4 |
| Both | 1 |

Neither fix is enough on its own.

## Model conclusion

> **Who the ghosts are:** two real readers, both named Aurora Lins. The name was written in four different ways at the desk.
>
> **The 14 outstanding loans:** eight books returned under a different spelling, three with day and month swapped when read, two checkouts written down twice and one book that really wasn't returned.
>
> **Who to contact:** the Aurora Lins born in 2009, from Rua do Sol, 48, about *Ghosts for Beginners*, checked out on May 22, 2026.
>
> **Confidence:** high that the other 13 outstanding loans are record-keeping errors. High that the checkout was made with the younger Aurora's phone number.
>
> **What the data does not show:** who was at the desk, which of the Auroras gave the statement, whether the book was returned without being recorded, and whether the other books are really on the shelf. It is worth checking the shelves before calling.
>
> **What I would say to Otávio:** no data points to him. The strange names were already in the notebook, and they appeared in the system too.
>
> **What to change:** record the reader's `id` instead of the name, and tell the program the date format before importing.

## Epilogue

Lúcia called Rua do Sol. On the other end, a 17-year-old voice apologized a thousand times: she was rereading *Ghosts for Beginners* for the third time. The other Aurora, born in 1948, is her grandmother. Neither of them ever knew that the library was mixing them up.

The book came back the same day, along with a sheet with two holes in it, a gift for Otávio. He wore the costume at Saturday's story hour.

## What to take from this case

- **The same name written differently can be the same person.** Standardize before comparing.
- **The same name written identically can be a different person.** Confirm with something that doesn't repeat, such as an `id` or a phone number.
- **A date without a declared format is a trap.** `04/03` can be read in two ways, and neither one causes an error.
- **Cleaning the data is part of the investigation.** Write down each rule you applied, because it can create new errors.
- **Reproduce the error to confirm the cause.** If your explanation generates the same wrong report, it is much stronger.
- **Be wary of an answer that comes early.** Having a single outstanding loan looked like the end, but we still had to find out whose it was.
