# Case 17: The coxinhas nobody ordered

**Level:** beginner, in the three-tool stage · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** finding a real event outside the data and deciding which source to trust when they **don't agree**

**Before this case:** solve [Case 16](../16-the-rooster-that-crowed-at-three/README.md). It teaches you to use SQL inside Python and to search with the place, the day and the time.

> **What is real and what isn't:** this case is fictional. The snack shop, the people and the orders were made up. But the **city exists**, and the dates are real. You can, and should, do research on them.

## The story

March 2022, Belo Horizonte, Brazil. The snack shop owned by **Dona Cotinha** is closing the previous year's books. In October, the shop missed its goal by **100 coxinhas**. Without the goal, **Nina**, the attendant, didn't get her bonus.

Dona Cotinha already knows when the month went wrong. On Monday, October 4, 2021, she arrived in the evening and found **160 coxinhas in the warmer**. The message orders had stopped all of a sudden, in the middle of lunch. To her, the explanation is simple: Nina walked away from the shop's cell phone.

Nina swears she didn't. But five months have gone by, and nobody remembers what else happened that day.

**Your task:** find out what silenced the shop's cell phone and say whether Nina deserves the bonus.

> **A coxinha** (say "ko-SHEE-nya") is a fried Brazilian snack made of dough filled with chicken. **The warmer** is the heated display case where the snacks wait for customers. **Dona** is a respectful way to address an older woman.

## What's new

In Case 16, the sources agreed. Here, you will find serious pages that give **different times** for the same event, and the difference matters. You will learn to ask: *where did this source get that number?*

Besides, finding the event **doesn't close the case**. Dona Cotinha is going to answer back.

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/17-the-coxinhas-nobody-ordered/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the database. If it shows `All set!`, you can start.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. The file `owners-reply.md` is for **Mission 6**. Before that, it spoils the surprise.

## The data

The database [case17.db](case17.db) goes from September 13 to October 9, 2021. The shop opens from Monday to Saturday, from 10:00 to 20:00. The times are Belo Horizonte's, the same as in Brasília, the capital, on a 24-hour clock.

| Table | What it contains |
|---|---|
| `orders` | 5,446 rows: `number` (of the order), `day`, `time`, `channel`, `attendant`, `coxinhas` (the quantity) and `amount`, in reais, the Brazilian currency |
| `production` | 24 rows, one per day: `made`, `sold` and `left_over` |
| `log` | 14 rows: `day`, `time`, `source` and `entry`. What was written down in the shop's notebook |
| `statements` | 3 rows: `person`, `role` and `statement` |

How the shop works:

- **Orders** come in through three channels: `message`, on the shop's cell phone, `phone`, which is a landline, and `counter`.
- **Nina** looks after the cell phone and the landline. **Rui** looks after the counter and takes her place when she goes out.
- **A message order** only enters the system when Nina confirms it on the cell phone. The time recorded is the time of that confirmation, which usually goes out within a minute or two.
- **Each coxinha** costs 5 reais. They are made in the morning, based on the week's average. What is left over isn't sold the next day.

## The missions

The [lesson](lesson.ipynb) teaches each feature before you need it. Set aside six to seven hours, preferably over two days. A good time for a **break** is after Mission 4, before you leave the data.

> **Do you already suspect the answer?** Write down your guess and what the data would have to show for it to be right. In this case, knowing what happened is only half the way.

### Mission 1: the size of the damage

With SQL, compare the four **Mondays**: how many coxinhas were made, sold and left over. Did the shop make too many coxinhas on October 4, or did it sell too few?

<details>
<summary>Hint</summary>

The table is `production`. To keep only the Mondays, use `strftime`, from Stage 1 of the lesson.
</details>

### Mission 2: which channel stopped?

Still on the Mondays, count the orders and add up the coxinhas of **each channel**. What dropped, what stayed the same and what went up on October 4? Can you say that the shop had no customers that day?

<details>
<summary>Hint</summary>

`GROUP BY day, channel`. A `pivot_table`, with the days in the rows and the channels in the columns, makes it easier to compare.
</details>

### Mission 3: what time did it stop, and what time did it come back?

With Python, draw the message orders of the four Mondays, in time slots. Then find the **exact** time of the last order before the silence and of the first one after it. Is a silence that long normal at the shop?

<details>
<summary>Hint 1</summary>

`dt.floor` creates the slots, and `diff` measures the time between one order and the next. Both are in Stage 3.
</details>

<details>
<summary>Hint 2</summary>

Sort the message orders of October 4 and look for the largest `diff`. Its row has the return. The row above it has the stop.
</details>

### Mission 4: the suspects in the house

List the `log` entries of October 4. For each one, ask: did it happen **before** or **after** the messages stopped? Can it have been the cause? Then see who answered the phone that afternoon.

<details>
<summary>Hint</summary>

A cause can't come after the effect. For the phone, count the orders by `attendant`, from 12:39 to 19:03.
</details>

### Mission 5: what the data doesn't tell

Write what the data shows and what it **doesn't** explain. Then research what happened that day. Open at least **three sources** and write down, for each one, what time it says things began and ended.

<details>
<summary>Hint 1</summary>

Write what is missing in one sentence: "why did the cell phone messages stop, if the phone and the counter were working?" Use the day and the time in your search.
</details>

<details>
<summary>Hint 2</summary>

The place may get in the way this time. Not every event fits in a single city. Try without Belo Horizonte.
</details>

<details>
<summary>Hint 3</summary>

What do the messages Brazilians send on their cell phones travel through?
</details>

### Mission 6: Dona Cotinha's reply

You told her what you found out. Now open [Dona Cotinha's reply](owners-reply.md). She has a good argument. To answer it, find out **where each source got its time** and which of them measured the event, instead of just telling what happened.

<details>
<summary>Hint 1</summary>

"Around" is a warning: the source rounded. Look for someone whose job is to **measure** this kind of thing.
</details>

<details>
<summary>Hint 2</summary>

Companies that track internet traffic published analyses that week. Search for the name of the event with `outage`, `October 4 2021` and `UTC`.
</details>

<details>
<summary>Hint 3</summary>

Those companies' times are in UTC. Convert them with `tz_convert`, from Stage 6, before you compare them with the time of the last order. If the page has more than one time, read what **each one** marks: the start of the problem or a consequence of it.
</details>

### Mission 7: how much did it cost?

How many coxinhas did the shop fail to sell because of that day? Compare it with the other Mondays. Also give the lowest and the highest **possible** values: does the highest one fit in what the shop had to sell? Without that day, would the shop have reached its goal?

<details>
<summary>Hint</summary>

If you look only at the `message` channel, you will overstate the loss. Compare the day's total. And remember that nobody sells a coxinha that wasn't made. In the story, the shop was 100 coxinhas short of the goal.
</details>

### Mission 8: tell Dona Cotinha

Make a page in Power BI or Tableau with **two charts**: one shows when the messages stopped, and the other, where the customers went. Follow the [dashboard steps](dashboard.md).

<details>
<summary>Hint</summary>

She has already talked back to you once. What has to be on the page so that she can't do it again?
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
What the data shows, with times:
What the data, on its own, doesn't explain:
What happened on October 4, 2021:
The sources I opened and the time each one gives:
Which one I trusted for the time, and why:
My answer to Dona Cotinha's argument:
Which explanations I ruled out, and why:
How many coxinhas were lost (the likely, the lowest and the highest value):
Does Nina deserve the bonus?
My confidence (low, medium or high) and why:
```

Finished? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The snack shop, the people and the orders are fictional. Belo Horizonte is a real city, and nothing here describes residents or businesses there.
