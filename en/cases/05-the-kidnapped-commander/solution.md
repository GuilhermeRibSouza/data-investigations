# Solution to Case 05

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The queries below are one possible path. In this case, there are many others. If yours reaches the same answers with independent evidence, it is also right.

## Question 1: when did he leave, and why does the gate show nobody?

### The interval

```sql
SELECT f.taken_at, p.name AS author, f.description
FROM photos AS f
JOIN people AS p ON p.id = f.author_id
WHERE f.taken_at >= '2026-10-18 00:00'
ORDER BY f.taken_at;
```

| taken_at | author | description |
|---|---|---|
| 2026-10-18 00:10 | Hugo Bastos | Party lights in the garden, with the Commander in the background |
| 2026-10-18 00:41 | Olga Teles | Garden flowers at night, with an empty pedestal in the corner |
| 2026-10-18 08:52 | Eunice Carvalho | Empty pedestal, close up |

The Commander vanished between **00:10 and 00:41**.

### Eunice's report

```sql
SELECT COUNT(*) AS passages
FROM access_log
WHERE reader = 'garden'
  AND logged_at BETWEEN '2026-10-18 00:00' AND '2026-10-18 00:59';
```

| passages |
|---|
| 0 |

The report is right about what the reader recorded. But Hugo and Olga photographed the garden during that interval, and the doorman says he went through it at midnight. **A record that contradicts three sources needs to be investigated.**

### The garden clock

Jurandir always does his rounds at the same pace. So his entry to the garden should always come the same number of minutes after his entry at the entrance. By numbering the rounds at each reader, you can compare them:

```sql
WITH rounds AS (
    SELECT reader, logged_at,
           ROW_NUMBER() OVER (PARTITION BY reader ORDER BY logged_at) AS round_number
    FROM access_log
    WHERE fob = 1
      AND direction = 'in'
)
SELECT (strftime('%s', g.logged_at) - strftime('%s', e.logged_at)) / 60 AS minutes,
       COUNT(*) AS rounds,
       MIN(e.logged_at) AS first_round,
       MAX(e.logged_at) AS last_round
FROM rounds AS e
JOIN rounds AS g ON g.round_number = e.round_number
WHERE e.reader = 'entrance'
  AND g.reader = 'garden'
GROUP BY minutes
ORDER BY first_round;
```

| minutes | rounds | first_round | last_round |
|---|---|---|---|
| 3 | 135 | 2026-09-21 00:00 | 2026-10-17 22:00 |
| 63 | 4 | 2026-10-18 00:00 | 2026-10-18 06:00 |

The difference is 3 minutes on every round, until midnight on Sunday. From then on, it becomes 63. **The garden clock jumped forward 60 minutes at midnight.** If you replace `'garden'` with `'office'` or `'workshop'`, the difference never changes: 6 and 10 minutes. The problem is only in the garden.

The correction rule is: **for the garden, from October 18 at 00:00 on, subtract one hour.** Saturday's records are right.

Three photos serve as independent proof, because phones have a different clock. Each one falls within its author's visit, once corrected: Hugo, from 00:07 to 00:16; Olga, from 00:37 to 00:52; and Eunice, from 08:50 to 08:54.

## Question 2: who had the fob?

### Who was in the garden

```sql
SELECT fob,
       MIN(CASE WHEN direction = 'in' THEN strftime('%H:%M', logged_at, '-1 hour') END) AS entered,
       MIN(CASE WHEN direction = 'out' THEN strftime('%H:%M', logged_at, '-1 hour') END) AS left_at
FROM access_log
WHERE reader = 'garden'
  AND logged_at BETWEEN '2026-10-18 01:00' AND '2026-10-18 01:59'
GROUP BY fob
ORDER BY entered;
```

| fob | entered | left_at |
|---|---|---|
| 1 | 00:03 | 00:04 |
| 16 | 00:07 | 00:16 |
| 31 | 00:12 | 00:21 |
| 17 | 00:24 | 00:33 |
| 27 | 00:37 | 00:52 |

Fob 1 is the doorman's round, before the 00:10 photo. That leaves four: 16, 17, 27 and 31.

### Whose is fob 17?

There are 72 handovers, and almost every fob has had several holders. The notebook has two more traps. The dates are in `DD/MM/YYYY`, which doesn't sort as text, and the names were written in various ways. This query handles both and uses `LEAD` to find the day each holding period ends:

```sql
WITH handovers AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           fob,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(given_to)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS name
    FROM fob_notebook
)
SELECT fob, name, date AS starts,
       LEAD(date) OVER (PARTITION BY fob ORDER BY date) AS ends
FROM handovers
WHERE fob IN (16, 17, 27, 30, 31)
ORDER BY fob, starts;
```

| fob | name | starts | ends |
|---|---|---|---|
| 16 | ingrid sales | 2026-09-22 | 2026-09-28 |
| 16 | renan coelho | 2026-09-28 | 2026-10-08 |
| 16 | renan coelho | 2026-10-08 | 2026-10-16 |
| 16 | hugo bastos | 2026-10-16 | NULL |
| 17 | valdir rocha | 2026-08-28 | 2026-09-26 |
| 17 | murilo dantas | 2026-09-26 | 2026-10-03 |
| 17 | beatriz moura | 2026-10-03 | NULL |
| 27 | olga teles | 2026-08-28 | NULL |
| 30 | valdir rocha | 2026-09-25 | NULL |
| 31 | ciro fontes | 2026-09-22 | 2026-10-11 |
| 31 | raquel nunes | 2026-10-11 | NULL |

On the night of the party, fob 17 was with **Beatriz Moura**, not with Valdir, who has used fob 30 since September 25. Between the two, it also belonged to Murilo. The four on the list are Hugo (16), Beatriz (17), Olga (27) and Raquel (31).

**The trap:** anyone who looks for the "most recent" handover without converting the date ends up with Valdir, because `'28/08/2026'` comes after `'03/10/2026'` when sorted as text. Anyone who joins the notebook to `people` without cleaning up the names also ends up with him, because the rows for `MURILO DANTAS` and `Moura, Beatriz` disappear from the result:

```sql
SELECT n.fob, p.name, n.date
FROM fob_notebook AS n
JOIN people AS p ON p.name = n.given_to
WHERE n.fob = 17;
```

| fob | name | date |
|---|---|---|
| 17 | Valdir Rocha | 28/08/2026 |

Neither mistake gives a warning, and both incriminate the same person.

### Who went up heavier?

The Commander weighs 14 kg, according to `inventory`. The elevator records the weight of each trip, and a month of data shows each person's normal weight. The average uses only the trips before the party:

```sql
WITH handovers AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           fob,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(given_to)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS name
    FROM fob_notebook
),
holdings AS (
    SELECT fob, name, date AS starts,
           LEAD(date) OVER (PARTITION BY fob ORDER BY date) AS ends
    FROM handovers
),
trips AS (
    SELECT e.logged_at, e.origin, e.destination, e.weight_kg, h.name
    FROM elevator AS e
    JOIN holdings AS h ON h.fob = e.fob
                      AND e.logged_at >= h.starts
                      AND (h.ends IS NULL OR e.logged_at < h.ends)
),
normal AS (
    SELECT name, AVG(weight_kg) AS average
    FROM trips
    WHERE logged_at < '2026-10-17 20:00'
    GROUP BY name
)
SELECT t.logged_at, t.name, t.origin, t.destination, t.weight_kg,
       ROUND(t.weight_kg - n.average, 1) AS extra
FROM trips AS t
JOIN normal AS n ON n.name = t.name
WHERE t.logged_at >= '2026-10-18 00:00'
ORDER BY t.logged_at;
```

| logged_at | name | origin | destination | weight_kg | extra |
|---|---|---|---|---|---|
| 2026-10-18 00:19 | hugo bastos | 0 | 2 | 79 | -6.5 |
| 2026-10-18 00:26 | raquel nunes | 0 | 1 | 63 | 3.2 |
| 2026-10-18 00:37 | beatriz moura | 0 | 5 | 74 | 12.7 |
| 2026-10-18 00:53 | olga teles | 0 | 6 | 71 | -6.4 |
| 2026-10-18 01:36 | valdir rocha | 0 | 3 | 108 | 18.1 |
| 2026-10-18 06:20 | beatriz moura | 5 | -1 | 76 | 14.7 |
| 2026-10-18 06:59 | valdir rocha | 3 | 0 | 89 | -0.9 |
| 2026-10-18 07:14 | beatriz moura | -1 | 5 | 62 | 0.7 |
| 2026-10-18 07:29 | ingrid sales | 2 | 0 | 57 | -3.4 |
| 2026-10-18 07:44 | ingrid sales | 0 | 2 | 57 | -3.4 |
| 2026-10-18 08:02 | théo lacerda | 4 | 0 | 47 | -3.7 |
| 2026-10-18 08:20 | théo lacerda | 0 | 4 | 48 | -2.7 |
| 2026-10-18 08:40 | zulmira teles | 6 | 0 | 55 | -1.6 |
| 2026-10-18 08:44 | zulmira teles | 0 | 6 | 55 | -1.6 |
| 2026-10-18 08:46 | hugo bastos | 2 | -1 | 78 | -7.5 |
| 2026-10-18 08:48 | eunice carvalho | 2 | 0 | 66 | -4.7 |
| 2026-10-18 09:01 | hugo bastos | -1 | 2 | 79 | -6.5 |
| 2026-10-18 09:07 | valdir rocha | 0 | 3 | 88 | -1.9 |

Beatriz leaves the garden at 00:33 and, at 00:37, goes up to the 5th floor with about 13 kg extra. Since the scale varies by 1 kg, that fits the Commander's 14 kg. The other three weren't carrying that much. Raquel has about 3 kg extra by the average, or 5 by the median, which fits the cake and the juice. The negative differences come from the average, which includes trips with company.

**Average or median?** A single trip with two people is enough to pull the average up. The **median**, the middle value when the weights are in order, barely moves:

```sql
WITH handovers AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           fob,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(given_to)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS name
    FROM fob_notebook
),
holdings AS (
    SELECT fob, name, date AS starts,
           LEAD(date) OVER (PARTITION BY fob ORDER BY date) AS ends
    FROM handovers
),
trips AS (
    SELECT e.logged_at, e.origin, e.destination, e.weight_kg, h.name
    FROM elevator AS e
    JOIN holdings AS h ON h.fob = e.fob
                      AND e.logged_at >= h.starts
                      AND (h.ends IS NULL OR e.logged_at < h.ends)
),
ranked AS (
    SELECT name, weight_kg,
           ROW_NUMBER() OVER (PARTITION BY name ORDER BY weight_kg) AS position,
           COUNT(*) OVER (PARTITION BY name) AS total
    FROM trips
    WHERE logged_at < '2026-10-17 20:00'
)
SELECT name,
       ROUND(AVG(weight_kg), 1) AS average,
       MAX(CASE WHEN position = (total + 1) / 2 THEN weight_kg END) AS median,
       MAX(weight_kg) AS highest
FROM ranked
WHERE name IN ('beatriz moura', 'hugo bastos', 'olga teles', 'raquel nunes',
               'valdir rocha', 'vicente amorim')
GROUP BY name
ORDER BY name;
```

| name | average | median | highest |
|---|---|---|---|
| beatriz moura | 61.3 | 61 | 65 |
| hugo bastos | 85.5 | 78 | 149 |
| olga teles | 77.4 | 72 | 133 |
| raquel nunes | 59.8 | 58 | 128 |
| valdir rocha | 89.9 | 88 | 159 |
| vicente amorim | 76.3 | 76 | 83 |

The conclusion is the same with both measures, but the median is safer here.

**What about Valdir's extra weight?** It is 18 kg by the average and 20 by the median. The speaker weighs 20 kg, and he said he took it. His fob didn't go through the garden gate on Sunday.

**The trap:** using the average per fob instead of per person.

```sql
SELECT ROUND(AVG(weight_kg), 1) AS average_of_fob_17
FROM elevator
WHERE fob = 17
  AND logged_at < '2026-10-17 20:00';
```

| average_of_fob_17 |
|---|
| 73.0 |

That average mixes Valdir, Murilo and Beatriz. With it, that night's 74 kg looks normal, and the best evidence in the case disappears.

### The weight confirms the notebook

The floor and the weight also show fob 17 changing hands, without relying on the handwritten names:

```sql
SELECT CASE WHEN logged_at < '2026-09-26' THEN '1: until Sep 25'
            WHEN logged_at < '2026-10-03' THEN '2: Sep 26 to Oct 2'
            ELSE '3: since Oct 3' END AS period,
       MAX(origin, destination) AS floor,
       MIN(weight_kg) AS lowest, MAX(weight_kg) AS highest, COUNT(*) AS trips
FROM elevator
WHERE fob = 17
  AND logged_at < '2026-10-17 20:00'
GROUP BY period, floor;
```

| period | floor | lowest | highest | trips |
|---|---|---|---|---|
| 1: until Sep 25 | 3 | 87 | 91 | 8 |
| 2: Sep 26 to Oct 2 | 3 | 81 | 153 | 12 |
| 3: since Oct 3 | 5 | 60 | 65 | 27 |

With two arguments, `MAX` returns the larger of them. Since October 3, fob 17 goes to the 5th floor with Beatriz's weight. Also, at 07:14, whoever is using it weighs 62 kg, within her normal range.

This satisfies the house rule: the notebook says whose fob it was, the gate says it was in the garden, and the elevator's scale supports both without relying on the names or on the garden clock.

### What if it was Vicente?

Vicente also lives on the 5th floor and weighs about 76 kg. On his own, with fob 17, he would explain the 74 and 76 kg trips **without any gnome**. It is the best alternative explanation, and it is worth facing:

- at 07:14, the person coming back from the workshop with fob 17 weighs 62 kg. Vicente would have had to pass the fob to someone with Beatriz's weight;
- Vicente's own fob goes up at 22:56 on Saturday and doesn't appear again;
- Beatriz herself says she went up at around half past midnight.

The data makes this version unlikely, but not impossible.

**And Wanda?** She lives on the same floor and weighs about 63 kg, almost the same as Beatriz. The elevator alone can't tell the two apart. What does is the notebook, which never gave fob 17 to Wanda. Her own fob, number 4, goes up at 23:17 on Saturday and doesn't appear again, and Beatriz herself says she went up at around half past midnight. That is why a single source isn't enough.

## Question 3: where is he now?

```sql
SELECT logged_at, 'elevator' AS source,
       origin || ' to ' || destination || ', ' || weight_kg || ' kg' AS record
FROM elevator
WHERE fob = 17
  AND logged_at >= '2026-10-18 00:00'
UNION ALL
SELECT logged_at, reader, direction
FROM access_log
WHERE fob = 17
  AND reader <> 'garden'
  AND logged_at >= '2026-10-18 00:00'
ORDER BY logged_at;
```

| logged_at | source | record |
|---|---|---|
| 2026-10-18 00:37 | elevator | 0 to 5, 74 kg |
| 2026-10-18 06:20 | elevator | 5 to -1, 76 kg |
| 2026-10-18 06:23 | workshop | in |
| 2026-10-18 07:10 | workshop | out |
| 2026-10-18 07:14 | elevator | -1 to 5, 62 kg |

At 06:20, Beatriz goes down to the basement with 76 kg. She spends 47 minutes in the workshop and comes back with 62 kg. **The extra weight stayed down there.**

Did anyone take it out of the workshop later?

```sql
SELECT logged_at, fob, direction
FROM access_log
WHERE reader = 'workshop'
  AND logged_at > '2026-10-18 07:10';
```

| logged_at | fob | direction |
|---|---|---|
| 2026-10-18 08:48 | 16 | in |
| 2026-10-18 08:57 | 16 | out |

Only Hugo (16) went in, and he came up with his usual weight. At 10:00, the Commander is probably in the **workshop**. Hugo also said there was something covered with a cloth on the workbench.

One caveat remains: the stairs also reach the basement and have no reader. If someone took the Commander out that way, with Hugo or with Beatriz, the data doesn't show it.

Anyone who stopped at the 00:37 trip would search apartment 504 and find nothing.

## Question 4: who printed the note?

The note is a single sheet and was found at 08:40. Compare each print job with the fob that was in the office at that minute:

```sql
WITH handovers AS (
    SELECT substr(date, 7, 4) || '-' || substr(date, 4, 2) || '-' || substr(date, 1, 2) AS date,
           fob,
           REPLACE(REPLACE(REPLACE(LOWER(TRIM(given_to)), '  ', ' '),
                   'moura, beatriz', 'beatriz moura'),
                   'rocha, valdir', 'valdir rocha') AS name
    FROM fob_notebook
),
holdings AS (
    SELECT fob, name, date AS starts,
           LEAD(date) OVER (PARTITION BY fob ORDER BY date) AS ends
    FROM handovers
),
visits AS (
    SELECT fob, direction, logged_at AS entered,
           LEAD(logged_at) OVER (PARTITION BY fob ORDER BY logged_at) AS left_at
    FROM access_log
    WHERE reader = 'office'
)
SELECT j.logged_at, j.pages, LOWER(TRIM(j.username)) AS username, h.name AS in_the_office
FROM print_jobs AS j
JOIN visits AS v ON v.direction = 'in'
                AND j.logged_at BETWEEN v.entered AND v.left_at
JOIN holdings AS h ON h.fob = v.fob
                  AND j.logged_at >= h.starts
                  AND (h.ends IS NULL OR j.logged_at < h.ends)
WHERE LOWER(TRIM(j.username)) <> h.name;
```

| logged_at | pages | username | in_the_office |
|---|---|---|---|
| 2026-10-18 08:11 | 1 | valdir rocha | théo lacerda |

Of the period's 47 print jobs, 46 match the person who was in the office. The note is the only exception: Valdir's username, the fob of **Théo Lacerda**, who is 13.

And where was Valdir's fob at 08:11?

```sql
SELECT logged_at, direction
FROM access_log
WHERE reader = 'entrance'
  AND fob = 30
  AND logged_at >= '2026-10-18 00:00';
```

| logged_at | direction |
|---|---|
| 2026-10-18 07:02 | out |
| 2026-10-18 09:05 | in |

Outside the building, from 07:02 to 09:05, as he said.

There is one more sign: Théo went down in the elevator at 08:02 and back up at 08:20, and the note was found there at 08:40. In his statement, he says he saw the empty pedestal, but he doesn't say that he went down or that he was in the office.

**It probably isn't the same person.** Théo's fob didn't go through the garden on Sunday, and Beatriz's didn't go through the office. Théo learned of the disappearance through the window.

**Could the two have planned it together?** No table records conversations, so the data doesn't rule it out. Nothing suggests it either.

## Question 5: what is left against Valdir?

| Against him | After the investigation |
|---|---|
| He complained about the gnome at three residents' meetings | **Still true**, but it doesn't show that he did anything |
| The note was printed under his username | There is no password, and his fob was outside the building |
| Fob 17 used to be his | It stopped being his on September 25 and had been with Beatriz since October 3 |
| He went up at 01:36 with about 20 kg extra | That is the weight of the speaker, which he mentioned himself |
| Fob 17 leaves the garden at 01:33, by the wrong clock, 3 minutes before Valdir goes up | The exit was at 00:33 |

No evidence links Valdir to the disappearance. Three of these points existed only because of a wrong clock, a badly sorted date and a username without a password.

## The timeline

| Real time | What the data shows | Source |
|---|---|---|
| 00:10 | The Commander is in the garden | Hugo's photo |
| 00:24 | Beatriz's fob enters the garden | Gate, corrected |
| 00:33 | Beatriz's fob leaves | Gate, corrected |
| 00:37 | Goes up to the 5th floor with about 13 kg extra | Elevator |
| 00:41 | The pedestal is empty | Olga's photo |
| 06:20 | Goes down to the basement with about 15 kg extra | Elevator |
| 06:23 to 07:10 | Stays in the workshop | Workshop reader |
| 07:14 | Goes up with the usual weight | Elevator |
| 08:05 to 08:16 | Théo's fob is in the office | Office reader |
| 08:11 | One sheet is printed under Valdir's username | Printer |
| 08:40 | Zulmira finds the note | Statement |

## Model conclusion

> **What happened:** between 00:24 and 00:33, someone with Beatriz's fob was in the garden and then went up to the 5th floor with extra weight consistent with the Commander's. At 06:20, that weight went down to the workshop and didn't come back.
>
> **The gate:** the clock on the garden reader jumped forward one hour at midnight on Sunday. The passages exist, but they appear between 01:00 and 02:00.
>
> **The note:** it was probably printed by Théo, under Valdir's username. Nothing links him to the disappearance.
>
> **Valdir:** no evidence points to him.
>
> **Confidence:** high on the time and the fob. High that Beatriz took the Commander, because notebook, gate and weight agree. Medium to high that he is in the workshop. High that the note didn't come from Valdir's hands, and medium to high that it was Théo.
>
> **What the data does not show:** who was holding each fob, whether Beatriz and Théo planned anything together, what was in the elevator car, the text of each print job, whether someone slipped into the garden on another person's fob, whether anyone used the stairs and, above all, **why** Beatriz took him. A similar weight doesn't prove that it is the same object.
>
> **What I would say at the meeting:** nothing, for now. First, I would go down to the workshop and talk in private with Beatriz and with Théo's guardians.
>
> **What to change:** fix the garden clock, record fob swaps in the system and put a password on the printer.

## Epilogue

At 10:20, Eunice opened the workshop. On the workbench, drying, stood Commander Alcides: red hat freshly painted, rosy cheeks and, around his neck, a little sign saying "30 years".

The clue was in `inventory`. He arrived in the garden on October 18, 1996. Beatriz wanted to return him as good as new on his anniversary, and the surprise was planned for the 11:00 meeting.

Théo confessed before the second question. When he saw the empty pedestal through the window, he thought it was a business opportunity. He apologized to Valdir, who spent half an hour pretending to be angry.

And the clock? The garden reader is old and was still following **daylight saving time**, which Brazil abolished in 2019. Every year, on the third Sunday in October, it moved itself forward one hour, and nobody had noticed.

At 18:00, there were 30 brigadeiros on the ground-floor stairs. Nobody knows who left them there. But the elevator recorded a trip from the 3rd floor.

## What to take from this case

- **"Nobody went through" can mean "nobody went through on this clock".** Compare the sources before accepting an impossible mystery.
- **Ask whose it was, not just whose it is.** Owners, prices and jobs change. Use what was valid on the date of the event.
- **Averages can hide mixtures.** Check that the group contains only one thing and that a few extreme values aren't distorting it.
- **Face the best alternative explanation.** A conclusion is worth more when you say why the others are less likely.
- **Different mistakes can point to the same innocent person.** Two wrong queries that agree are not two pieces of evidence.
- **A case can have more than one author.** Don't force every fact into a single story.
- **Data shows what happened, and rarely why.** The "kidnapping" was a gift.

Congratulations: you have finished the five SQL cases. The next stop is Python.
