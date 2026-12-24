# Solution to Case 01

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The queries below are one possible path. If yours is different and reaches the same result, it is also correct.

## Mission 1: meet the team

```sql
SELECT name, job
FROM employees
ORDER BY name;
```

There are 12 people.

## Mission 2: find the coffee maker

```sql
SELECT *
FROM deliveries
WHERE description LIKE '%coffee maker%';
```

It arrived on March 12 at 15:40, weighs 9.4 kg and went to shelf P-07. The `picked_up_at` field is `NULL`: **nobody recorded a pickup**. That is different from "nobody picked it up".

## Mission 3: listen to the people involved

```sql
SELECT e.name, e.job, s.text
FROM statements AS s
JOIN employees AS e ON e.id = s.employee_id;
```

There are seven statements. Lívia saw the box until 18:08, and Marta noticed it was missing at 07:30. Osvaldo saw Caio leave with a box, and Caio wouldn't say what it was.

## Mission 4: who entered the Storeroom?

```sql
SELECT e.name, a.logged_at
FROM access_log AS a
JOIN employees AS e ON e.id = a.employee_id
WHERE a.location = 'Storeroom'
  AND a.direction = 'in'
  AND a.logged_at BETWEEN '2026-03-12 18:08' AND '2026-03-13 07:30'
ORDER BY a.logged_at;
```

| name | logged_at |
|---|---|
| Rita Camargo | 2026-03-12 19:02 |
| Caio Menezes | 2026-03-12 20:10 |
| Rita Camargo | 2026-03-12 21:15 |
| Caio Menezes | 2026-03-12 23:05 |
| Marta Figueiredo | 2026-03-13 07:30 |

Caio was the last to enter before Marta, and he left the building with a box. It looks solved, but that hypothesis still has to be tested.

## Mission 5: what was in Caio's box?

```sql
SELECT d.description, d.weight_kg, d.shelf, d.picked_up_at
FROM deliveries AS d
JOIN employees AS e ON e.id = d.recipient_id
WHERE e.name = 'Caio Menezes';
```

A crochet kit for beginners, weighing 0.8 kg, picked up at 23:09, during his visit to the Storeroom (23:05 to 23:12). There is an innocent explanation for the box, and it fits someone carrying it "under his arm". A 9.4 kg coffee maker would fit much less well.

## Mission 6: look for the silence

```sql
SELECT date(logged_at) AS day, COUNT(*) AS records
FROM access_log
WHERE location = 'Storeroom'
  AND strftime('%H', logged_at) = '22'
GROUP BY day
ORDER BY day;
```

| day | records |
|---|---|
| 2026-03-09 | 4 |
| 2026-03-10 | 4 |
| 2026-03-11 | 4 |

March 12 doesn't even appear: `GROUP BY` only shows groups that have rows. You have to go looking for absences on purpose.

```sql
SELECT description, opened_at, closed_at
FROM tickets
WHERE location = 'Storeroom'
ORDER BY opened_at;
```

From 22:10 to 22:50 the reader was down, and the door opened without logging anything. **The list from Mission 4 was incomplete.** During the same period, Neide reported a leak over shelves P-06 to P-08.

## Mission 7: where was everyone?

People whose shift covered the whole outage:

```sql
SELECT e.name, e.job, s.starts_at, s.ends_at
FROM shifts AS s
JOIN employees AS e ON e.id = s.employee_id
WHERE s.starts_at <= '2026-03-12 22:10'
  AND s.ends_at >= '2026-03-12 22:50'
ORDER BY e.name;
```

They are Caio, Neide, Osvaldo and Tiago. Now, the records from the 22:00 hour:

```sql
SELECT e.name, a.location, a.direction, a.logged_at
FROM access_log AS a
JOIN employees AS e ON e.id = a.employee_id
WHERE a.logged_at BETWEEN '2026-03-12 22:00' AND '2026-03-12 22:59'
ORDER BY a.logged_at;
```

| name | location | direction | logged_at |
|---|---|---|---|
| Rita Camargo | Front Desk | out | 2026-03-12 22:02 |
| Caio Menezes | Break Room | in | 2026-03-12 22:05 |
| Tiago Nunes | Office | in | 2026-03-12 22:12 |
| Neide Barbosa | Maintenance Room | in | 2026-03-12 22:33 |
| Neide Barbosa | Maintenance Room | out | 2026-03-12 22:41 |
| Tiago Nunes | Office | out | 2026-03-12 22:48 |
| Caio Menezes | Break Room | out | 2026-03-12 22:52 |

According to the records, Caio was in the Break Room during the whole outage, and Tiago was in the Office for almost all of it. Osvaldo has no records inside the building, so the data doesn't say whether he left the front desk. Neide was in the Maintenance Room shortly after reporting the leak.

## Mission 8: is this normal?

```sql
SELECT date(logged_at) AS day, COUNT(*) AS visits
FROM access_log
WHERE employee_id = 8
  AND location = 'Maintenance Room'
  AND direction = 'in'
GROUP BY day
ORDER BY day;
```

| day | visits |
|---|---|
| 2026-03-09 | 2 |
| 2026-03-10 | 2 |
| 2026-03-11 | 2 |
| 2026-03-12 | 3 |

Neide usually goes to that room at the beginning and at the end of her shift. On the night of the case there was an extra visit, at 22:33.

**Extra clue:** her routine in the Storeroom also helps.

```sql
SELECT date(logged_at) AS day, time(logged_at) AS entered
FROM access_log
WHERE employee_id = 8
  AND location = 'Storeroom'
  AND direction = 'in'
ORDER BY logged_at;
```

| day | entered |
|---|---|
| 2026-03-09 | 22:14:00 |
| 2026-03-10 | 22:12:00 |
| 2026-03-11 | 22:13:00 |

On the three previous nights, Neide entered the Storeroom at around 22:15. On March 12 there is no record, but the reader outage covers exactly that time, and she was the one who opened the leak ticket at 22:18. She was probably there, as usual.

## Mission 9: what was under the leak?

```sql
SELECT description, shelf, received_at
FROM deliveries
WHERE shelf IN ('P-06', 'P-07', 'P-08')
  AND picked_up_at IS NULL;
```

Only the coffee maker. Remember that you compare `NULL` with `IS NULL`, not with `= NULL`.

## Model conclusion

> **What probably happened:** there was no theft. Neide found a leak over P-07 and took the box to the Maintenance Room so it wouldn't get wet. Since the box had no label, she didn't know it was the coffee maker.
>
> **Evidence:** the leak ticket at 22:18; her habit of entering the Storeroom at around 22:15; the out-of-routine visit to the Maintenance Room at 22:33; the coffee maker being the only item still waiting on the affected shelves; Neide's statement that she saw "a cardboard box".
>
> **Confidence:** medium to high. The clues fit together, but they are indirect.
>
> **What the data does not show:** no record says that Neide carried the box. The reader was down, and Osvaldo can't be ruled out from the access log alone. The crochet kit explains Caio's box, but it doesn't prove what was inside it.
>
> **Next step:** ask Neide about the box and look in the Maintenance Room before accusing anyone.

## Epilogue

The coffee maker was in the Maintenance Room, nice and dry, behind the buckets. Neide had left a note on the shelf, but the damp loosened the tape and it fell behind P-07.

Marta served the first cup of coffee to Neide. Caio, relieved, said he was learning to crochet so he could make a gift, and was embarrassed to talk about it. The following week, the coffee maker got its own little cozy.

## What to take from this case

- **The last record doesn't point to the culprit.** It only shows the last event the system was able to see.
- **No record doesn't mean nothing happened.** Before trusting a list, ask whether it is complete.
- **Compare with what is normal.** The 22:33 visit only stands out because we know the routine.
- **Separate fact from interpretation.** "Neide entered the room at 22:33" is a fact. "Neide took the box" is a hypothesis.
