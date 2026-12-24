# Solution to Case 04

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The queries below are one possible path. If yours is different and reaches the same result, it is also correct.

## Mission 1: the scene

```sql
SELECT c.logged_at, e.name, c.quantity
FROM changes AS c
JOIN employees AS e ON e.id = c.employee_id
WHERE c.ingredient = 'salt'
ORDER BY c.logged_at;
```

| logged_at | name | quantity |
|---|---|---|
| 2026-08-03 09:14 | Mirtes Azevedo | 25 |
| 2026-08-05 11:20 | Lia Monteiro | 22 |
| 2026-08-07 16:05 | Mirtes Azevedo | 20 |
| 2026-08-08 06:18 | Mirtes Azevedo | 80 |
| 2026-08-08 06:45 | Jonas Prado | 40 |
| 2026-08-08 07:48 | Lia Monteiro | 40 |

```sql
SELECT logged_at, quantity, purpose
FROM stock
WHERE ingredient = 'salt'
  AND logged_at = '2026-08-08 07:05';
```

| logged_at | quantity | purpose |
|---|---|---|
| 2026-08-08 07:05 | -80 | cheese bread |

The dough got 80 g of salt.

## Mission 2: the 07:05 recipe

```sql
WITH numbered AS (
    SELECT ingredient, quantity, employee_id, logged_at,
           ROW_NUMBER() OVER (PARTITION BY ingredient ORDER BY logged_at DESC) AS position
    FROM changes
    WHERE logged_at <= '2026-08-08 07:05'
)
SELECT n.ingredient, n.quantity, e.name, n.logged_at
FROM numbered AS n
JOIN employees AS e ON e.id = n.employee_id
WHERE n.position = 1
ORDER BY n.ingredient;
```

| ingredient | quantity | name | logged_at |
|---|---|---|---|
| cassava starch | 2000 | Jonas Prado | 2026-08-08 06:39 |
| cheese | 800 | Jonas Prado | 2026-08-08 06:41 |
| milk | 1000 | Jonas Prado | 2026-08-08 06:40 |
| oil | 240 | Jonas Prado | 2026-08-08 06:43 |
| salt | 40 | Jonas Prado | 2026-08-08 06:45 |

According to the history, the recipe called for 40 g of salt, and the scale measured 80 g. **The two sources can't both be right.**

Notice too that this contradiction doesn't fit the accusation: the value Jonas left is the correct one for a doubled recipe.

## Mission 3: before and after

```sql
WITH compared AS (
    SELECT logged_at, ingredient, employee_id, quantity,
           LAG(quantity) OVER (PARTITION BY ingredient ORDER BY logged_at) AS previous
    FROM changes
)
SELECT c.logged_at, e.name, c.ingredient, c.previous, c.quantity
FROM compared AS c
JOIN employees AS e ON e.id = c.employee_id
WHERE c.logged_at >= '2026-08-08 00:00'
ORDER BY c.logged_at;
```

| logged_at | name | ingredient | previous | quantity |
|---|---|---|---|---|
| 2026-08-08 06:18 | Mirtes Azevedo | salt | 20 | 80 |
| 2026-08-08 06:39 | Jonas Prado | cassava starch | 1000 | 2000 |
| 2026-08-08 06:40 | Jonas Prado | milk | 500 | 1000 |
| 2026-08-08 06:41 | Jonas Prado | cheese | 400 | 800 |
| 2026-08-08 06:43 | Jonas Prado | oil | 120 | 240 |
| 2026-08-08 06:45 | Jonas Prado | salt | 80 | 40 |
| 2026-08-08 07:48 | Lia Monteiro | salt | 40 | 40 |

All the other ingredients were doubled once. The salt, according to the history, was multiplied by four and then cut in half. Jonas and Mirtes say they **doubled** it, and neither of the two rows shows that.

The last row is Lia's fix: she entered 40 where the history already showed 40.

## Mission 4: can the scale be trusted?

```sql
SELECT logged_at, purpose, quantity,
       SUM(quantity) OVER (ORDER BY logged_at) AS balance
FROM stock
WHERE ingredient = 'salt'
ORDER BY logged_at;
```

| logged_at | purpose | quantity | balance |
|---|---|---|---|
| 2026-08-03 08:02 | restock | 1000 | 1000 |
| 2026-08-03 08:30 | french bread | -60 | 940 |
| 2026-08-03 13:00 | cheese bread | -25 | 915 |
| 2026-08-04 05:40 | french bread | -60 | 855 |
| 2026-08-04 13:00 | cheese bread | -25 | 830 |
| 2026-08-05 05:40 | french bread | -60 | 770 |
| 2026-08-05 13:00 | cheese bread | -22 | 748 |
| 2026-08-06 05:40 | french bread | -60 | 688 |
| 2026-08-06 13:00 | cheese bread | -22 | 666 |
| 2026-08-07 05:40 | french bread | -60 | 606 |
| 2026-08-07 13:00 | cheese bread | -22 | 584 |
| 2026-08-07 17:00 | cheese bread | -20 | 564 |
| 2026-08-08 05:40 | french bread | -60 | 504 |
| 2026-08-08 07:05 | cheese bread | -80 | 424 |
| 2026-08-08 08:02 | cheese bread | -40 | 384 |

The final balance is 384 g, exactly what Lia weighed. If the dough had taken 40 g, there would be 424 g left. The scale deserves our trust, so the problem must be in the history.

## Mission 5: time doesn't go backwards

```sql
WITH events AS (
    SELECT device_id, sequence, logged_at, 'change' AS event FROM changes
    UNION ALL
    SELECT device_id, sequence, logged_at, 'alarm' FROM alarms
),
compared AS (
    SELECT device_id, sequence, event, logged_at,
           LAG(logged_at) OVER (PARTITION BY device_id ORDER BY sequence) AS previous
    FROM events
)
SELECT d.name, c.sequence, c.event, c.previous, c.logged_at
FROM compared AS c
JOIN devices AS d ON d.id = c.device_id
WHERE c.logged_at < c.previous;
```

| name | sequence | event | previous | logged_at |
|---|---|---|---|---|
| Kitchen tablet | 13 | alarm | 2026-08-08 07:37 | 2026-08-08 07:30 |

On the tablet, event 13 came after event 12 but recorded an **earlier** time. Its clock changed between the two. We still need to know which of the times is wrong, the one before or the one after.

## Mission 6: set the clocks

```sql
SELECT t.ring, t.sequence, o.logged_at AS oven, t.logged_at AS tablet,
       (strftime('%s', t.logged_at) - strftime('%s', o.logged_at)) / 60 AS difference_min
FROM alarms AS t
JOIN alarms AS o ON o.ring = t.ring AND o.device_id = 3
WHERE t.device_id = 2
ORDER BY t.ring;
```

| ring | sequence | oven | tablet | difference_min |
|---|---|---|---|---|
| 1 | 2 | 2026-08-07 13:30 | 2026-08-07 13:30 | 0 |
| 2 | 4 | 2026-08-07 16:30 | 2026-08-07 16:30 | 0 |
| 3 | 5 | 2026-08-08 05:30 | 2026-08-08 06:17 | 47 |
| 4 | 11 | 2026-08-08 06:10 | 2026-08-08 06:57 | 47 |
| 5 | 12 | 2026-08-08 06:50 | 2026-08-08 07:37 | 47 |
| 6 | 13 | 2026-08-08 07:30 | 2026-08-08 07:30 | 0 |
| 7 | 15 | 2026-08-08 08:10 | 2026-08-08 08:10 | 0 |

The tablet was right on Friday, 47 minutes fast early on Saturday and right again at 07:30.

What if the oven were the wrong one? Replacing the tablet with the other devices, the computer and the scale agree with the oven on every ring. It is three clocks against one.

## Mission 7: the true order

The error appears on the tablet from event 5 to event 12. Only those records should be corrected:

```sql
WITH corrected AS (
    SELECT ingredient, quantity, employee_id,
           CASE WHEN device_id = 2 AND sequence BETWEEN 5 AND 12
                THEN strftime('%Y-%m-%d %H:%M', logged_at, '-47 minutes')
                ELSE logged_at
           END AS real_time
    FROM changes
),
compared AS (
    SELECT real_time, employee_id, quantity,
           LAG(quantity) OVER (ORDER BY real_time) AS previous
    FROM corrected
    WHERE ingredient = 'salt'
)
SELECT c.real_time, e.name, c.previous, c.quantity
FROM compared AS c
JOIN employees AS e ON e.id = c.employee_id
WHERE c.real_time >= '2026-08-08 00:00'
ORDER BY c.real_time;
```

| real_time | name | previous | quantity |
|---|---|---|---|
| 2026-08-08 05:58 | Jonas Prado | 20 | 40 |
| 2026-08-08 06:18 | Mirtes Azevedo | 40 | 80 |
| 2026-08-08 07:48 | Lia Monteiro | 80 | 40 |

Now the story makes sense: Jonas doubled from 20 to 40, and Mirtes doubled from 40 to 80. At 07:05, the recipe called for 80 g.

**The trap:** anyone who subtracts 47 minutes from every tablet record moves Lia's fix from 07:48 to 07:01. In that case, the recipe for the 07:05 dough would go back to 40 g, and the contradiction would remain.

## Mission 8: the proof

```sql
WITH corrected AS (
    SELECT ingredient, quantity, employee_id,
           CASE WHEN device_id = 2 AND sequence BETWEEN 5 AND 12
                THEN strftime('%Y-%m-%d %H:%M', logged_at, '-47 minutes')
                ELSE logged_at
           END AS real_time
    FROM changes
),
doughs AS (
    SELECT s.logged_at, -s.quantity AS used, c.quantity AS recipe,
           ROW_NUMBER() OVER (PARTITION BY s.id ORDER BY c.real_time DESC) AS position
    FROM stock AS s
    JOIN corrected AS c ON c.ingredient = 'salt'
                       AND c.real_time <= s.logged_at
    WHERE s.ingredient = 'salt'
      AND s.purpose = 'cheese bread'
)
SELECT logged_at, recipe, used, recipe - used AS difference
FROM doughs
WHERE position = 1
ORDER BY logged_at;
```

| logged_at | recipe | used | difference |
|---|---|---|---|
| 2026-08-03 13:00 | 25 | 25 | 0 |
| 2026-08-04 13:00 | 25 | 25 | 0 |
| 2026-08-05 13:00 | 22 | 22 | 0 |
| 2026-08-06 13:00 | 22 | 22 | 0 |
| 2026-08-07 13:00 | 22 | 22 | 0 |
| 2026-08-07 17:00 | 20 | 20 | 0 |
| 2026-08-08 07:05 | 80 | 80 | 0 |
| 2026-08-08 08:02 | 40 | 40 | 0 |

All eight doughs match. Repeating the query with the other versions of the times:

| Times used | Doughs that don't match |
|---|---|
| As recorded | 1 (Saturday, 07:05) |
| Whole tablet minus 47 minutes | 1 (Saturday, 07:05) |
| Only events 5 to 12 corrected | 0 |

## Another path: proof without a clock

You can prove who made a change first without using **any** corrected time. The same alarm ring reaches every device at the same instant, and the counter shows whether each change came before or after it:

```sql
SELECT e.name, c.quantity AS salt,
       MAX(CASE WHEN a.sequence < c.sequence THEN a.ring END) AS after_ring,
       MIN(CASE WHEN a.sequence > c.sequence THEN a.ring END) AS before_ring
FROM changes AS c
JOIN employees AS e ON e.id = c.employee_id
JOIN alarms AS a ON a.device_id = c.device_id
WHERE c.ingredient = 'salt'
  AND c.logged_at >= '2026-08-08 00:00'
GROUP BY c.id, e.name, c.quantity
ORDER BY after_ring;
```

| name | salt | after_ring | before_ring |
|---|---|---|---|
| Jonas Prado | 40 | 3 | 4 |
| Mirtes Azevedo | 80 | 4 | 5 |
| Lia Monteiro | 40 | 6 | 7 |

A `CASE` without `ELSE` returns `NULL`, which `MAX` and `MIN` ignore.

Jonas changed the salt **before** ring 4, and Mirtes changed it **after**. The order is settled, even for someone who never found the 47 minutes. What this path doesn't give is the exact time, only the interval.

It depends on the counters being complete. It is worth checking that no number is missing or repeated, and that is the case on all four devices.

## Mission 9: the timeline

```sql
WITH corrected AS (
    SELECT ingredient, quantity, employee_id,
           CASE WHEN device_id = 2 AND sequence BETWEEN 5 AND 12
                THEN strftime('%Y-%m-%d %H:%M', logged_at, '-47 minutes')
                ELSE logged_at
           END AS real_time
    FROM changes
),
timeline AS (
    SELECT logged_at AS real_time, 'Oven alarm, ring ' || ring AS fact
    FROM alarms
    WHERE device_id = 3
    UNION ALL
    SELECT c.real_time, e.name || ' changes the salt to ' || c.quantity || ' g'
    FROM corrected AS c
    JOIN employees AS e ON e.id = c.employee_id
    WHERE c.ingredient = 'salt'
    UNION ALL
    SELECT logged_at, 'Dough weighed with ' || (-quantity) || ' g of salt'
    FROM stock
    WHERE ingredient = 'salt'
      AND purpose = 'cheese bread'
)
SELECT real_time, fact
FROM timeline
WHERE real_time >= '2026-08-08 00:00'
ORDER BY real_time;
```

| real_time | fact |
|---|---|
| 2026-08-08 05:30 | Oven alarm, ring 3 |
| 2026-08-08 05:58 | Jonas Prado changes the salt to 40 g |
| 2026-08-08 06:10 | Oven alarm, ring 4 |
| 2026-08-08 06:18 | Mirtes Azevedo changes the salt to 80 g |
| 2026-08-08 06:50 | Oven alarm, ring 5 |
| 2026-08-08 07:05 | Dough weighed with 80 g of salt |
| 2026-08-08 07:30 | Oven alarm, ring 6 |
| 2026-08-08 07:48 | Lia Monteiro changes the salt to 40 g |
| 2026-08-08 08:02 | Dough weighed with 40 g of salt |
| 2026-08-08 08:10 | Oven alarm, ring 7 |

## What the statements say

| Who | What the data shows |
|---|---|
| Jonas: doubled the recipe "shortly before 6" | **Confirmed** after the correction: from 05:52 to 05:58. By the original history, it would look like a lie |
| Mirtes: doubled the salt "shortly after the second alarm of the day" | **Confirmed:** alarm at 06:10 and change at 06:18 |
| Did Jonas tell Mirtes? | **Open:** he says yes, she says no, and no table records conversations |
| Nilo: weighed whatever the screen said | **Consistent:** in all eight doughs, the salt used matches the recipe |
| Nilo: the power went out on Friday night | **No record:** it may explain the tablet's clock, but it is only a hypothesis |
| Cida: Jonas got an offer from the rival | **Not evidence.** He doesn't deny it, and it says nothing about the salt |

### Be careful when telling the story

The open point tends to slip away when you write. Compare:

- ❌ "Mirtes doubled the salt **without knowing** it was already doubled."
- ✅ "Mirtes doubled the salt again. **We don't know** whether Jonas's warning reached her."

The first sentence looks neutral, but it adopts Mirtes's version and suggests that Jonas lied. Reread your conclusion and look for words such as "without knowing", "forgot", "pretended" or "on purpose". They all describe what someone was thinking, and no table records that.

## Model conclusion

> **What happened:** the recipe was doubled for the contest. Jonas changed the salt from 20 to 40 g at 05:58. At 06:18, Mirtes changed it from 40 to 80 g. The 07:05 dough followed the recipe and got twice the salt it needed.
>
> **Why the history was misleading:** the tablet was 47 minutes fast, so Jonas's change appeared at 06:45, after Mirtes's.
>
> **What I corrected:** only the tablet's events 5 to 12. The rings show the error in that stretch, and the clock goes back at event 13.
>
> **How I know it is right:** with the correction, the recipe and the stock agree on all eight of the week's doughs. With the other two versions, they don't. The balance in the jar confirms the scale.
>
> **Confidence:** high on the order of events and the quantities. Low on the reason the clock was wrong.
>
> **What the data does not show:** whether Jonas told Mirtes, why the tablet ran fast, and what each person intended. What we have is consistent with a communication failure, and no data points to sabotage.
>
> **What to change:** use a single clock for every record, show the previous value next to the new one, and warn people when someone changes something that has just been changed.

## Epilogue

The second dough was ready in time, with 40 g of salt, and Sete Grãos came in second place. The judges praised the "perfect amount of salt", and nobody on the team could keep a straight face.

Jonas turned down the rival's offer. As for the warning, he swears he gave it, Mirtes swears she didn't hear it, and the oven was running. Since then, there has been a board in the kitchen with a single question: "Already doubled?"

## What to take from this case

- **The most recent record may not be the last event.** The time depends on the clock that recorded it.
- **A contradiction is a clue.** When two reliable sources disagree, look for what lies between them.
- **Measure the error before correcting it.** Find out how big it is, where it starts and where it ends.
- **A shared event is worth more than a clock.** The alarm put the events in order without depending on anyone's time.
- **Correcting too much is also a mistake.** Subtracting 47 minutes from everything would create a new false story.
- **Test the correction on data you didn't use to create it.** The week's eight doughs are worth more than a single one.
