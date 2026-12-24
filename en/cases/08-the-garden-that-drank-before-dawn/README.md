# Case 08: The garden that drank before dawn

**Level:** intermediate in Python · **Tool:** Python (pandas and matplotlib)

**You will practice:** `to_datetime`, `diff`, `loc`, `pivot_table`, `isin` and your first charts, line and bar

**Before this case:** you need to know how to filter, group and join tables with pandas. If you don't yet, start with [Case 07](../07-the-shrinking-tips/README.md).

## The story

Wednesday, December 2, 2026. On the notice board of the Horta das Palmeiras, next to the list of who is taking collard greens home, someone has pinned the water bill. Usage in November **doubled**: from 24.3 to 48.9 cubic meters.

Odete Farias thinks she knows why. Five times, before sunrise, she saw Anselmo Prado at the gate with two buckets. He never wanted to talk. When Célia Moura, the coordinator, asked what was in the buckets, Anselmo only said that it was his own business.

On Saturday, the members will vote on whether to lock the gate and keep a single key, with Célia. The garden has been open to the neighbors since its very first bed. Before the vote, Célia wants to know where the water went. The meter records a reading every hour, and nobody has looked at those numbers yet.

**Your task:** find out why usage doubled, measure how much each cause contributed and say whether Anselmo has anything to do with it.

> **Local vocabulary:** *horta* is Portuguese for vegetable garden. This one is a community garden, cared for by volunteers.

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/08-the-garden-that-drank-before-dawn/lesson.ipynb). It already comes with pandas and matplotlib. To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell of the lesson prepares the files. If it shows `All set!`, you can begin.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending.

## The data

The readings run from October 1 to November 30, 2026. Dates use the `MM/DD/YYYY` format, and times use the 24-hour clock: `17:00` is 5 p.m.

| File | What it contains | Columns |
|---|---|---|
| [bills.csv](bills.csv) | The usage billed each month | `month`, `cubic_meters` |
| [water_meter.csv](water_meter.csv) | One reading per hour | `date_time`, `reading` (in liters) |
| [rain.csv](rain.csv) | The rain on each day | `date`, `millimeters` |
| [timer.csv](timer.csv) | The device's automatic waterings | `watering`, `time`, `minutes`, `factory`, `garden` |
| [logbook.csv](logbook.csv) | The notebook the volunteers write in | `date`, `time`, `volunteer`, `note` |
| [statements.csv](statements.csv) | What people said | `name`, `role`, `text` |

How it works:

- **The water meter** never goes back to zero. It shows **everything** that has ever gone through it, like a car's odometer. The usage in one hour is the difference between two readings in a row. It has its own battery and doesn't depend on the power grid.
- **One cubic meter** is 1,000 liters, or about 264 gallons.
- **The timer** starts the automatic watering at the set times, rain or shine. The `factory` column shows how the device leaves the store, and `garden`, the setting chosen when it was installed.
- **The hose** is used between 5 and 6 p.m., only on days without rain.

## The missions

Solve each one in the notebook, in the cell set aside for it. Try before opening the hint.

### Mission 1: get to know the files

Load the six files. How many readings are there? Read the timer, the logbook and the statements. Write down the explanations given by Odete, Bento and Ivo, to test later.

<details>
<summary>Hint</summary>

To read a whole table, write just its name on the last line of the cell.
</details>

### Mission 2: from the meter to the usage

Turn `date_time` into real dates. Then create two columns in `water_meter`: `usage`, with the liters used since the previous reading, and `start`, with the moment that hour began. Keep in `hours` only the rows whose usage is known. Why is one row left out?

<details>
<summary>Hint 1</summary>

`diff()` calculates the difference between each row and the one before it. The date has hours and minutes: `format="%m/%d/%Y %H:%M"`.
</details>

<details>
<summary>Hint 2</summary>

The 7 a.m. reading closes the hour that began at 6 a.m. Subtract `pd.Timedelta(hours=1)`.
</details>

### Mission 3: check the bill

Add up the usage in October and in November and compare it with `bills.csv`. Did the water company charge correctly? Then make a bar chart with the bills for the five months.

<details>
<summary>Hint</summary>

Create the `month` column from `start`, with `.dt.month`. If a little water is left over in December, you used `date_time`.
</details>

### Mission 4: on what day did it change?

Add up the usage for each day and make a line chart. Did usage rise little by little or all at once? How many times? Find the dates.

<details>
<summary>Hint</summary>

Create the `day` column with `.dt.normalize()`. Use the chart to find the area and then `loc` to read the numbers for those days. Check which is the **first** day with high usage: it may come after the event that caused the change.
</details>

### Mission 5: at what times?

Split the days into phases, using the dates you found in Mission 4. The first high day already belongs to the new phase. Build a table with the hour in the rows, the phase in the columns and the average usage in the middle. Make the line chart. What changed in each phase?

<details>
<summary>Hint 1</summary>

Create the `phase` column with the same value for every row and then change the value of the right rows with `loc[condition, "phase"]`.
</details>

<details>
<summary>Hint 2</summary>

Look at two places in the chart: the peaks and the floor. At what times should the garden use nothing at all?
</details>

### Mission 6: what happened at that moment?

Find the **first** time the garden used water at the time of the new peak and the **last** hour in which usage was zero. Read the logbook around those two dates and go back to the timer, the statements and the rain. What caused each change?

<details>
<summary>Hint 1</summary>

Filter the rows and use `min()` or `max()` on the `start` column.
</details>

<details>
<summary>Hint 2</summary>

Tarsila thinks the puddle "must be from the rain". How many days before it did it last rain?
</details>

### Mission 7: test the other explanations

- **Anselmo:** compare the usage between 5 and 6 a.m. on the days he was seen and on the other days, within each phase. Two buckets hold 20 liters. Do they show up?
- **The rain:** did it rain less in November, as Bento says? Did the hose use more?
- **The meter:** does it count water that doesn't exist, as Ivo says? Look for a period when the garden was closed and see what it recorded.

<details>
<summary>Hint 1</summary>

Odete wrote down the five sightings in the logbook. `isin` marks the rows of `hours` that fall on those days.

Be careful with the average: on the day of a change, some of the hours still belong to the previous phase. Look at the lowest and highest values too.
</details>

<details>
<summary>Hint 2</summary>

Create a `day` column in `rain`, with real dates, and use `merge(..., on="day")` to join it to the 5 p.m. usage. Not everything that flows at 5 p.m. comes out of the hose: remember what you found in Mission 5.
</details>

### Mission 8: measure each cause

How many of November's liters came from each cause? And how much was normal use? Show the three parts in a bar chart.

Finally, think about what comes next. If nothing were done, how much would each cause use in December, a full month? Célia only has money for one repair before Christmas: which of the two problems should she spend it on?

This mission has no hint: you have already used everything you need. Just be careful not to count the same water twice.

## Your conclusion

Copy the template and answer in your own words:

```text
Why usage doubled:
Evidence, with dates and times:
How much each cause contributed in November:
What the data says about Anselmo:
Other explanations I tested, and what rules them out:
What the data does not show:
My confidence (low, medium or high) and why:
What the garden should fix first:
What I would tell the members about the gate:
```

Finished? Compare with the [annotated solution](solution.md) and find out what was in the buckets.

---

The characters, garden and data are fictional.
