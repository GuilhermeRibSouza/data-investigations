# Case 16: The rooster that crowed at three

**Level:** basic, in the three-tool stage · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** moving data from one tool to the next and, above all, looking **outside the data** for what it doesn't explain

**Before this case:** you need to know how to query tables with SQL, draw a chart in Python and build a dashboard. If you are missing any of these, go through Cases [01](../01-the-warehouse-disappearance/README.md), [08](../08-the-garden-that-drank-before-dawn/README.md) and [11](../11-the-grape-popsicles/README.md).

> **What is real and what isn't:** this case is fictional. The farm, the people, the company and the data were made up. But the **city exists**, and the dates are real. You can, and should, do research on them.

## The story

Tuesday, April 9, 2024. You work in Curitiba, in Brazil, on the support team of Porta do Poleiro ("Roost Door"), a company that sells automatic doors for henhouses. A complaint has come in from far away: a farm in **Bloomington, Indiana, in the United States**.

Yesterday, Monday, the door closed by itself in the middle of the afternoon, with **nine hens left outside**. Minutes later, it opened again. And the rooster crowed, as if it were morning.

The app has already given its verdict: "someone covered the sensor". Ellen Carver, the owner, was traveling. The only person on the farm was **Wes Tanner**, the 16-year-old farmhand. Ellen wants to take the technician's visit out of his pay. Wes says he didn't touch anything.

**Your task:** find out what happened in Bloomington that afternoon and say whether Wes tampered with the sensor.

## What's new

In the earlier cases, the answer was somewhere in the files. This time, **it isn't**. The data shows very well *what* happened, but it doesn't say *why*. You are five thousand miles away, and all you see is numbers. You will need to find out what was going on in that city, at that time.

It is also the first time you use the three tools together:

| Tool | What it does here |
|---|---|
| **SQL** | Fetches only what matters from the database and puts the facts in order |
| **Python** | Compares the measurements and draws what happened |
| **Power BI or Tableau** | Shows the answer to someone who wasn't part of the investigation |

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/16-the-rooster-that-crowed-at-three/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the database. If it shows `All set!`, you can start. SQL and Python live in the same lesson. The dashboard, at the end, has [steps of its own](dashboard.md).

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending.

## The data

The database [case16.db](case16.db) goes from Friday, April 5, to Monday, April 8, 2024. The times are Bloomington's, on a 24-hour clock: 15:06 is 3:06 p.m.

| Table | What it contains |
|---|---|
| `sensors` | 4 rows: `sensor`, `place` and `purpose`. These are the farm's light sensors |
| `light` | 14,416 rows: `day`, `time`, `sensor` and `lux`. One reading per minute, from 6:00 to 21:00 |
| `events` | 20 rows: `day`, `time`, `device`, `event` and `detail`. What the door, the app and the henhouse microphone recorded |
| `sales` | 116 rows: `day`, `time`, `product`, `quantity` and `amount`, in dollars. This is the stand at the gate, where Wes works from 10:00 to 18:00 |
| `statements` | 3 rows: `person`, `role` and `statement` |

How the farm works:

- **Lux** is the unit for light. A well-lit room has about 500 lux. Outdoors, on a sunny day, it's tens of thousands.
- **The door** obeys only sensor `S1`, in the henhouse. It closes after two readings in a row below 50 lux and opens after two readings of 50 or more.
- **The other sensors** are in different parts of the farm and don't talk to the door.
- **The app** sends an alert when the door closes during the day. The text of the alert is always the same.
- **The warranty** doesn't cover the technician's visit if a person covers the sensor.

## The missions

The [lesson](lesson.ipynb) teaches each feature before you need it. Set aside about four hours in total. A good time for a **break** is after Mission 5, before you leave the data.

> **Do you already suspect the answer?** Great: write down your guess and what the data would have to show for it to be right. Then investigate as if you didn't know. Here, proving matters more than guessing.

### Mission 1: the order of the facts

With SQL, list the events of April 8, in order. What time did the door close and open in the afternoon? How long did it stay closed? What is strange compared to the other days?

<details>
<summary>Hint</summary>

`WHERE` for the day and `ORDER BY` for the time. Then repeat the query without the day filter, only for the `door`.
</details>

### Mission 2: where was Wes?

With SQL, count the sales of each day. Then list the ones from April 8 between 14:45 and 15:30. Do the sales prove that Wes was at the gate when the door closed?

<details>
<summary>Hint</summary>

`GROUP BY` for the count and `BETWEEN` for the interval. Look for the **gap** between one sale and the next. Then look at the whole day: are there other gaps that long?
</details>

### Mission 3: one sensor or all of them?

With SQL, see the light that **each of the four sensors** recorded at 15:06 on April 8, with the name of the place. Compare it with the same minute on the other days. What does this say about the idea that someone covered the sensor?

<details>
<summary>Hint</summary>

The name of the place is in `sensors`: use `JOIN`. To compare the days, filter only the time and sort by place and day. That way, the four days of each place stay together.
</details>

### Mission 4: suddenly or little by little?

With Python, draw the henhouse light from 13:00 to 17:00 on April 8, next to April 6. Did the light drop suddenly or little by little? What time did it start to drop, and what time was it back to normal? The line shakes, so an approximate time is enough.

<details>
<summary>Hint</summary>

One column for each day, with `pivot_table`, and the time in the rows. How long before the door closes does the April 8 line move away from the April 6 line?
</details>

### Mission 5: what does a covered sensor look like?

On the morning of April 6, Ellen covered the henhouse sensor with a cloth to clean it. That is your known case. Test two explanations for April 8:

- **Part A, the cloth:** find the record in `events` and draw the light of the four sensors in that half hour. Make the same chart for the afternoon of April 8. Are they the same thing? And the rooster, what did it do after each one?
- **Part B, the cloud:** April 5 and 7 had clouds. What was the henhouse's lowest value on each of them, from 10:00 to 17:00? Would a cloud explain April 8?

<details>
<summary>Hint</summary>

**Part A:** now it's one column for each **place**, as in the Stage 5 example. Change only the day and the times in the query.

**Part B:** in SQL, `MIN(lux)` with `GROUP BY day` does it. Remember to filter sensor `S1`.
</details>

### Mission 6: what the data doesn't tell

First, write two sentences: what the data shows and what it **can't** explain. Then leave the data and research what happened in Bloomington that afternoon. Confirm it in **two sources** and write down the times. At least one should be good for times, such as an official agency.

<details>
<summary>Hint 1</summary>

Your search needs three parts: the place, the day and the time. Include the state, because there is more than one Bloomington.
</details>

<details>
<summary>Hint 2</summary>

Start with only the city and the date, without any theory. Once you know what happened, do **another** search, just for the times: put together the name of the event, the city and the word `times`.
</details>

<details>
<summary>Hint 3</summary>

Ask yourself: what turns off the light on a whole farm, little by little, under a clear sky?
</details>

### Mission 7: go back and test

Finding a good story isn't enough. If it is the cause, the times in your sources have to **match the light curve**. First, write your **prediction**: what time should the light start to drop, disappear and come back? Only then mark those times on the Mission 4 chart. Do they match the start of the drop, the darkness and the return?

<details>
<summary>Hint</summary>

`plt.axvline` draws an upright line on the chart, as in Stage 7 of the lesson. In `get_loc`, use the **same table** as the chart. And check that the sources use Bloomington time.
</details>

### Mission 8: tell Ellen

Make a page in Power BI or Tableau that explains to Ellen what happened, with just one chart. Follow the [dashboard steps](dashboard.md). It should answer three questions: what happened, how you know and what that says about Wes.

<details>
<summary>Hint</summary>

Which of your charts would convince, on its own, someone who believes the app's alert? And don't forget to cite the source of what came from outside.
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
What the data shows, with times:
What the data, on its own, doesn't explain:
What I searched for, and with which words:
What happened in Bloomington, and my two sources:
How I tested whether it really was the cause:
Which explanations I ruled out, and why:
What I would tell Ellen about Wes:
What the company should change in the app:
My confidence (low, medium or high) and why:
```

Finished? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The farm, the people, the company and the data are fictional. Bloomington is a real city, and nothing here describes residents or businesses there.
