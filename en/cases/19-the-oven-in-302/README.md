# Case 19: The oven in 302

**Level:** advanced, in the three-tool stage · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** telling cause from coincidence, with fair comparisons, when the wrong explanation matches the data too

**Before this case:** solve Cases [17](../17-the-coxinhas-nobody-ordered/README.md) and [18](../18-the-sheets-that-smelled-of-smoke/README.md). They teach you to choose sources and to bring an official measurement into the database.

> **What is real and what isn't:** this case is fictional. The building, the people and the power outages were made up. But the **city exists**, and the dates are real. You can, and should, do research on them.

## The story

Thursday, December 15, 2022, in Salvador, Brazil. At Edifício Maresia, an old building with a good heart, the power went out **five times** in one month. Tonight there is a residents' meeting, with a single item on the agenda.

**Seu Valter**, the building manager, has already written the fine: 600 reais, the Brazilian currency, in the name of **Tainá**, from apartment 302. She arrived on November 14 and bakes cakes to sell, in an electric oven. Before her, no outages. After her, five. And, most of the time, the oven was on.

Tainá says the oven works almost every day, and that the power doesn't go out almost every day.

Both have good arguments, and **the numbers support them both**.

**Your task:** say whether the oven *caused* the outages or just *happened to be there* when they took place.

## What's new

In the previous cases, finding the right explanation was enough. Here, the wrong explanation matches the data too. You will have to **bring it down**.

To do that, you will learn to ask: *what about when the suspect wasn't there? And when it was, and nothing happened?*

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/19-the-oven-in-302/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the files. If it shows `All set!`, you can start.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. The files `managers-reply.md` and `edvaldos-table.csv` are for **Mission 6**, `official-load.csv` is for **Mission 7**, and `dashboard.md`, for **Mission 8**. Before that, they spoil the surprise.

## The data

The database [case19.db](case19.db) goes from November 7 to December 14, 2022. The times are Salvador's, the same as in Brasília, the capital, on a 24-hour clock.

| Table | What it contains |
|---|---|
| `outages` | 5 rows: `outage` (its number), `went_out` and `came_back`, with day and time |
| `consumption` | 10,944 rows, one every five minutes: `time` and `kw`, the building's **highest** consumption in those five minutes. The 8:40 reading covers up to 8:44 |
| `usage` | 61 rows: `equipment` (`oven in 302` or `water pump`), `turned_on` and `turned_off` |
| `log` | 8 rows: `day` and `entry`. What the doorman wrote down in the book |
| `statements` | 4 rows: `person`, `role` and `statement`. **Seu** and **Dona** are respectful ways to address older people |

How the building works:

- **The building** has 24 apartments and some 80 residents.
- **The main breaker** cuts the power to the whole building when consumption goes over **60 kW**. The doorman goes down and turns it back on.
- **kW** (kilowatt) measures how much power is being drawn **at that moment**. The oven in 302 draws 5 kW, and the water pump, 4 kW. For comparison: an electric shower, common in Brazil, draws some 5.5 kW, and a microwave, about 1.2 kW.
- **A `kw` equal to zero** means the building had no power.

## The missions

The [lesson](lesson.ipynb) teaches each feature before you need it. Set aside nine to ten hours, preferably over two or three days. A good time for a **break** is after Mission 4, before you leave the data.

> **Do you already suspect the answer?** Write down your guess. Then write down the strongest argument **against** it. That is the one you will have to beat.

### Mission 1: the accusation

With SQL, list the outages and how long each one lasted. For each one, say whether the oven was on at that moment. In how many was it on? Is that enough for the fine?

<details>
<summary>Hint</summary>

An outage is a moment, and the use of the oven is a period. Stage 1 shows how to link the two with `LEFT JOIN`.
</details>

### Mission 2: Seu Valter's calculation

Add up the hours the oven was on and the hours it was off, from November 7 to December 14. Then calculate how many outages there were per 100 hours in each situation. Before you go on, check: do the outages of the two groups add up to five? What does this calculation suggest?

<details>
<summary>Hint 1</summary>

The period has 38 full days. The hours off are the total minus the hours on.
</details>

<details>
<summary>Hint 2</summary>

A rate is outages divided by hours, times 100, as in Stage 2. Don't be alarmed by the result: it really is big.
</details>

### Mission 3: the minutes before the outage

With Python, draw the consumption around each outage. How many kW was the building drawing half an hour before, and how many at the moment of the outage? Did consumption go up little by little or all of a sudden? Does the oven, with its 5 kW, explain that rise?

<details>
<summary>Hint</summary>

The `window` function, from Stage 3, cuts out a piece of the consumption. Use the time of each outage. If the outage was at an uneven minute, such as 8:43, it is in the previous reading, the 8:40 one.
</details>

### Mission 4: what repeats, and what stands out

Compare the five outages: day of the week, time, oven and consumption before them. One is different from the others. Which one, and what caused it? Read the `log` and the `statements`. What did someone say that the numbers don't show?

<details>
<summary>Hint 1</summary>

Look at the reading **right before** each outage. In four of them, consumption had already begun to go up. In one, it jumped out of nowhere, as if someone had turned on a single machine.
</details>

<details>
<summary>Hint 2</summary>

Dona Irene saw two outages from inside the kitchen. What was she doing? And why wasn't she the only one?
</details>

### Mission 5: what the data doesn't tell

Write what still needs explaining. Then research the four similar dates. If you find an explanation, don't stop at the day: does it also match the **time** of each outage? Confirm it in **two sources**.

<details>
<summary>Hint 1</summary>

Why would a whole building go to the kitchen in the same minute, on a Thursday afternoon?
</details>

<details>
<summary>Hint 2</summary>

It isn't something from Salvador. The four dates, on their own, may not bring up anything: add a word. What made all of Brazil stop between November and December 2022?
</details>

### Mission 6: Seu Valter's reply

You told him what you found out. Now open [Seu Valter's reply](managers-reply.md). It has **two** good arguments. To beat them, use [Edvaldo's table](edvaldos-table.csv) and build a fair comparison: the same kind of moment, **with** and **without** the oven, **with** and **without** the cause you found. The rules of the comparison are at the end of the reply. And if the oven didn't exist, would the power have gone out?

<details>
<summary>Hint 1</summary>

For each time in the table, answer three questions about the window of minutes: was the oven on? What was the highest consumption? Was there an outage?
</details>

<details>
<summary>Hint 2</summary>

Sometimes, two items in the table start at the same time. Put together the ones with the same `start`, so that you don't count the same outage twice.
</details>

<details>
<summary>Hint 3</summary>

A start for the code, with `starts` standing for your table without repetitions. Complete what is missing and then use `groupby`:

```python
rows = []
for start in starts["start"]:
    piece = window(start, before=0).loc[45:65]
    rows.append({
        "start": start,
        "highest_kw": piece.max(),
        "went_out": piece.min() == 0,
        # missing: was the oven on? was it the cause you found?
    })
```
</details>

<details>
<summary>Hint 4</summary>

To imagine the building without the oven, take 5 kW off the consumption at the moment of the outage. Is it still over 60? And, for the December 5 argument, reread the `log` and remember how many people live in the building.
</details>

### Mission 7: the whole country

If you are right, the effect can't exist only at Edifício Maresia. Download the electricity load of the Northeast, Salvador's region, as in Stage 7, and compare the days of the event with ordinary days, hour by hour. What changes? Why does the jump that brought the building down **not** appear in that file? Find a source that measured the country minute by minute.

<details>
<summary>Hint 1</summary>

Compare with the same day of the week and the same hour, without using the days of the event in the average.
</details>

<details>
<summary>Hint 2</summary>

What happens to a ten-minute jump when you take the average of the whole hour? Test it with the building itself.
</details>

<details>
<summary>Hint 3</summary>

Brazil's power grid is run by the **ONS**. Search for its name with the event and the word that sums up the 15 minutes that matter. In Portuguese, that word is `intervalo`.
</details>

### Mission 8: tell the residents

Make a page in Power BI or Tableau for tonight's meeting, with **two charts**: one lines up the days by the minute, and the other shows the Mission 6 comparison. Write the verdict on the fine and **one recommendation** so that it doesn't happen again. Follow the [dashboard steps](dashboard.md).

<details>
<summary>Hint</summary>

For the recommendation, do some math: how many fewer microwaves would leave the worst moment under 60 kW? And with some slack?
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
Why Seu Valter's accusation seemed right:
The outage that was different, and its cause:
What happened in the other four, and the sources:
My comparison, with and without the oven:
The weak point of that comparison (how many occasions are there in each group?):
If the oven didn't exist:
My answer to Seu Valter's two arguments:
What the official data confirms, and what it doesn't show:
Should Tainá pay the fine?
My recommendation to the residents:
What would make me change my mind:
My confidence (low, medium or high) and why:
```

Finished? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The building, the people and the power outages are fictional. Salvador is a real city, and nothing here describes residents or buildings there.
