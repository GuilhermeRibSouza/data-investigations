# Case 11: The grape popsicles

**Level:** basic, no Power BI or Tableau knowledge required · **Tool:** Power BI or Tableau

**You will practice:** importing a table, cards, line charts, bar charts, colors, heat maps, filters and dashboards

**Before this case:** you don't need to know either tool. If you haven't done the SQL and Python cases yet, you can also start here.

## The story

Monday, December 14, 2026. At the neighborhood swim club, the popsicle freezer runs on the honor system. Each person takes one, logs it on the tablet next to the freezer and pays $4. If someone forgets, the log shows it as not paid.

There was always a forgetful person or two. But for the last five weeks, the numbers haven't added up.

Rui, the director, did a quick sum: most of the unpaid popsicles left during **Nina's** shifts. She is the lifeguard on Tuesdays and Thursdays. He thinks she lets her friends take them for free, and he wants to replace her at tomorrow's meeting. Nina says she hasn't noticed anything strange. She asked for only one thing: that someone look at the data first.

**Your task:** find out who is taking the popsicles, and why.

## Why visualize?

In a table with more than a thousand rows, nobody can see a pattern. In a chart, a jump, a tall bar or a dark square shows up right away. In this case, each chart answers one question, and five or six are enough to solve everything.

## Getting started

Choose **one** of the tools. The lesson has step-by-step instructions for both, and the result is the same.

| | Power BI Desktop | Tableau Desktop Public Edition |
|---|---|---|
| **Works on** | Windows | Windows and Mac |
| **Price** | Free | Free, for non-commercial use |
| **Where to get it** | [Microsoft's page](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop) | [Tableau Public's page](https://public.tableau.com/app/discover) |

1. Download the files [popsicles.csv](popsicles.csv) and [wall.txt](wall.txt). On each file's GitHub page, use the download button.
2. Open the [lesson](lesson.md) and start from Step 0.
3. When you import the table, check the total: it has **1,572 rows**. The lesson shows you how.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. And keep `wall.txt` closed until the last mission.

## The data

The log runs from October 5 to December 12, 2026. In [popsicles.csv](popsicles.csv), each row is **one popsicle** that left the freezer:

| Column | What it contains |
|---|---|
| `popsicle` | The log code, such as `P0001` |
| `date` | The day it left |
| `week` | The Monday of that week |
| `day` | The day of the week. The number in front, as in `1 Mon`, keeps the days in order |
| `hour` | The hour, on the 24-hour clock: `09h` runs from 9:00 to 9:59 a.m., and `15h` from 3:00 to 3:59 p.m. |
| `flavor` | The flavor |
| `price` | The price, in dollars |
| `paid` | `yes` or `no` |
| `activity` | What was scheduled in the pool at that hour. `open swim` means there was no class |
| `lifeguard` | Who was watching the pool that day |

How the club works:

- **The pool** is open Monday to Saturday, from 9 a.m. to 6 p.m.
- **Classes** last 45 minutes. Afterwards, students have time to stop by the freezer before the next hour.
- **The freezer** is in the hallway, far from the lifeguard's chair.
- **The tablet** logs the popsicle, but not the name of the person who took it.

What people said:

- **Rui, director:** "I added them up by person. Nina wins by a mile. As far as I'm concerned, it's settled."
- **Nina, lifeguard:** "I keep my eyes on the water, not on the freezer. I only missed one day: on Thursday, November 26, I went to the doctor, and Otto took my place."
- **Otto, lifeguard:** "I covered for Nina that day and didn't notice anything. It was a lively afternoon."
- **Telma, water aerobics teacher:** "My class is the most cheerful in the club. The only day we didn't have it was Tuesday, December 1, because I had the flu."
- **Beto, maintenance:** "I thought the pool wall looked empty, so I put up some posters that were in the storage room."

## The missions

The [lesson](lesson.md) teaches each feature before you need it. Try the mission before opening the hint.

### Mission 1: the size of the problem

How many popsicles left the freezer? How many were **not paid for**? How much money is that?

<details>
<summary>Hint</summary>

You need three cards. For the last two, filter `paid` and keep only `no`. In the first, count the popsicles. In the last, add up the `price` column.
</details>

### Mission 2: when did it start?

Make a line chart of the **unpaid** popsicles in each week. In which week did everything change? Who said they did something different? Write down the week: you will need it at the end.

<details>
<summary>Hint</summary>

It is the same chart as in Step 3 of the lesson, with the filter `paid` = `no`.
</details>

### Mission 3: which flavor?

Make two bar charts by flavor: one with all the popsicles and another with only the unpaid ones. Is the favorite flavor the same in both?

<details>
<summary>Hint</summary>

Apply the filter to only one of the charts. Step 5 of the lesson shows how.
</details>

### Mission 4: which day is misleading?

Make a column chart by day of the week and color each column by `paid`. On which day do the most popsicles leave? On which days is the problem?

<details>
<summary>Hint</summary>

Look at the height of the columns and then only at the color for `no`. These are two different questions.
</details>

### Mission 5: at what time?

Make a heat map of the unpaid popsicles, with the hours in the rows and the days in the columns. Where are the dark squares? What is going on in the pool at that hour?

<details>
<summary>Hint 1</summary>

It is the map from Step 6 of the lesson, with the filter `paid` = `no`.
</details>

<details>
<summary>Hint 2</summary>

The map doesn't show the activity. Also make a bar chart of the unpaid popsicles by `activity`.
</details>

### Mission 6: was it Nina?

Build a dashboard with a chart of the unpaid popsicles by `lifeguard` and a clickable filter for `activity`.

1. With every activity included, is Rui's sum right?
2. Remove the activity you found in Mission 5. What is left for each person?

<details>
<summary>Hint</summary>

Step 7 of the lesson shows how to create the clickable filter. Keep every activity selected except one. In Power BI, that means clicking the other four while holding **Ctrl**.
</details>

### Mission 7: the two days that decide it

Nina and the class under suspicion are almost always at the club on the same day. To separate them, look for the days when **only one of them** was there. The statements say which days those are.

How many unpaid popsicles were there on each of those days? What does that show?

<details>
<summary>Hint</summary>

Make a column chart of the unpaid popsicles by `date`, only for Tuesdays and Thursdays from November 9 on, and color it by `lifeguard`.
</details>

### Mission 8: why?

Now open [wall.txt](wall.txt). Does it explain why it started that week, why that flavor, and why that class doesn't think it did anything wrong?

Before you conclude, separate the two: what do the charts **show**, and what are you **assuming**?

## Your conclusion

Copy the template and answer in your own words:

```text
What probably happened:
The chart that convinced me most, and why:
The chart that almost misled me:
What I would tell Rui about Nina, with numbers:
What the data does not show:
My confidence (low, medium or high) and why:
What the club should do tomorrow:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, club and data are fictional.
