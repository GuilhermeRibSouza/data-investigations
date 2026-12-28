# Toolbox: SQL

Each item teaches one command, with a small story that has nothing to do with the case. Not all of them are useful here.

The examples run in your notebook. Paste this cell once, before any of them:

```python
rehearsal = sqlite3.connect(":memory:")
rehearsal.executescript("""
CREATE TABLE orders    (customer TEXT, time TEXT, loaves INTEGER);
CREATE TABLE collected (customer TEXT, time TEXT);
INSERT INTO orders    VALUES ('Ana',  '2025-05-03 08:00', 6), ('Bia',  '2025-05-03 08:05', 4),
                             ('Caio', '2025-05-03 08:10', 10), ('Ana',  '2025-05-04 08:00', 8);
INSERT INTO collected VALUES ('Ana',  '2025-05-03 08:20'), ('Bia',  '2025-05-03 09:40'),
                             ('Caio', '2025-05-02 08:15');
""")
```

They are a bakery's phone orders, and the orders collected at the counter.

<details>
<summary><b>Check whether a join lost or made up rows</b>: count before and after</summary>

Each clerk types the neighborhood their own way:

```python
rehearsal.executescript("""
CREATE TABLE neighborhoods (neighborhood TEXT, driver TEXT);
CREATE TABLE deliveries (neighborhood TEXT, day TEXT, loaves INTEGER);
INSERT INTO neighborhoods VALUES ('Center', 'Davi'), ('North', 'Elis');
INSERT INTO deliveries VALUES ('Center', '2025-05-03', 20), ('North', '2025-05-03', 12), ('North', '2025-05-03', 12),
                              ('CENTER', '2025-05-04', 25), ('North ', '2025-05-04', 9);
""")
pd.read_sql("""
SELECT (SELECT count(*) FROM deliveries)                                                        AS deliveries,
       (SELECT count(*) FROM deliveries d JOIN neighborhoods n ON n.neighborhood = d.neighborhood) AS joined,
       (SELECT count(*) FROM deliveries d JOIN neighborhoods n
        ON lower(n.neighborhood) = lower(trim(d.neighborhood)))                                 AS now_yes,
       (SELECT count(*) FROM (SELECT DISTINCT * FROM deliveries))                               AS without_repeats
""", rehearsal)
```

There are 5 deliveries, and only 3 join. No error shows up: `JOIN` silently throws away whatever doesn't find a match. `trim` takes the spaces off the ends, `lower` turns everything into lowercase, and all 5 come back. `DISTINCT` shows that one delivery went in twice. Before you delete a repeated row, ask whether two identical deliveries could really have happened.
</details>

<details>
<summary><b>Find what is blank</b>: <code>IS NULL</code></summary>

An empty field isn't zero, and it isn't equal to anything, not even to another empty one. `WHERE time = NULL` never returns any row: the right way is `WHERE time IS NULL`. And be careful with comparisons: `time > '08:00'` also leaves out whatever is blank, without telling you. Count the empty ones before you compare anything.
</details>

<details>
<summary><b>Compare a row with the previous one</b>: <code>LAG</code></summary>

How much did Ana's order change from one day to the next? `LAG` brings the value from the row before, inside the group you choose:

```python
pd.read_sql("""
SELECT customer, time, loaves,
       loaves - LAG(loaves) OVER (PARTITION BY customer ORDER BY time) AS change
FROM orders
""", rehearsal)
```

Each customer's first row is empty, because there is no previous one. The same command finds what is missing in a sequence: if the invoices are numbered, the difference between one and the previous one has to be 1. The full explanation is in [Case 04](../../04-the-salty-cheese-bread/README.md).
</details>

<details>
<summary><b>Get only the first, or the last, row of each group</b>: <code>ROW_NUMBER</code></summary>

What was each customer's last order? Number the rows inside the group and keep number 1:

```python
pd.read_sql("""
SELECT customer, time, loaves
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY customer ORDER BY time DESC) AS n FROM orders)
WHERE n = 1
""", rehearsal)
```

If you change `DESC` to `ASC`, you get the first one. When all you need is the date, `max(time)` with `GROUP BY` does the job.
</details>

<details>
<summary><b>Add up little by little, row by row</b>: <code>SUM</code> with <code>OVER</code></summary>

How many loaves had the bakery already sold after each order?

```python
pd.read_sql("SELECT time, loaves, SUM(loaves) OVER (ORDER BY time) AS so_far FROM orders", rehearsal)
```

That is how you build the balance of a stock or of an account.
</details>

<details>
<summary><b>Join a table with itself</b>: two aliases</summary>

Which pairs of customers ordered on the same day? The table goes in twice, with a different name each time:

```python
pd.read_sql("""
SELECT a.customer AS one, b.customer AS other, date(a.time) AS day
FROM orders a
JOIN orders b ON date(b.time) = date(a.time) AND a.customer < b.customer
""", rehearsal)
```

The `<` keeps the pair from appearing twice, and anyone from being paired with themselves.
</details>

<details>
<summary><b>Ask whether another table has a row with a certain condition</b>: <code>EXISTS</code></summary>

Who collected their bread within half an hour? The inner query is redone **for each row** of the outer one, and can use its columns:

```python
pd.read_sql("""
SELECT o.customer, o.time
FROM orders o
WHERE EXISTS (SELECT 1 FROM collected c
              WHERE c.customer = o.customer
                AND c.time > o.time
                AND c.time <= datetime(o.time, '+30 minutes'))
""", rehearsal)
```

Only Ana, on the 3rd. The `SELECT 1` doesn't matter: `EXISTS` only wants to know whether any row came back. With `NOT` in front, the answer is the opposite.

**Practice.** Remove the two time conditions and add the `NOT`. Why is nobody left?

<details>
<summary>See the answer</summary>

Because everyone collected bread **at some point**, on some day. Without saying when, the question becomes too broad.
</details>
</details>

<details>
<summary><b>Do math with time</b>: <code>datetime</code> and <code>julianday</code></summary>

```python
pd.read_sql("""
SELECT datetime('2025-05-03 23:30', '+45 minutes')                                    AS later,
       round((julianday('2025-05-04 00:15') - julianday('2025-05-03 23:30')) * 1440)  AS minutes,
       strftime('%w', '2025-05-03')                                                   AS day_of_week
""", rehearsal)
```

`julianday` counts in days, and that is why there is a `* 1440`. In `%w`, Sunday is 0 and Saturday is 6. The small hours belong to the new day on the calendar, and to the night before for whoever works through them: if that matters, subtract twelve hours before you take the date.
</details>
