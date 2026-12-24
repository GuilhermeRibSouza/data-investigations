# Lesson for Case 13: comparing periods fairly

In this lesson, you link two tables of events to a calendar and learn to compare one period with another. The practice exercises use the **washes**. The socks are for the missions.

**How to study:**
- Choose **one** tool and follow only its sections.
- Keep the [case guide](README.md) open next to it. The missions and hints are there.
- The names of menus and buttons are in bold, as they appear in the English version of each tool.
- Don't open `solution.md`, `generate_data.py` or the `images` folder before the end: they give away the ending.

> **Stuck on a basic step?** Importing, saving, creating a measure and making a heat map are explained, click by click, in the [lesson for Case 12](../12-the-missing-pieces/lesson.md).

## Step 0: a calendar in the middle

Washes and socks are two **fact tables**: each one stores its own events. You can't link one directly to the other. On a single day there are several rows of washes and several of socks, and the tool wouldn't know which goes with which.

The way out is a table in which each day appears **only once**: the calendar, in `days`. Both link to it.

![Drawing of the three tables: the calendar in the center, linked to the washes and the socks by date](lesson-images/model.png)

The calendar has **every** day, even the ones when the laundromat didn't open. That matters: in a table that only has events, a day with nothing simply doesn't exist, and you don't notice the zero.

### In Power BI

1. In **Home > Get data > Text/CSV**, import `days.csv`, `washes.csv` and `socks.csv`, one at a time. If the program asks for an email address, click **Cancel**: you don't need an account. Save the file on your computer.
2. In **Model view**, drag `wash_date`, from `washes`, to `date`, in `days`. The **New relationship** window opens. Check that it says **Many to one** and click **Save**. The `1` should be on the calendar side.
3. Do the same with `missing_date`, from `socks`.
4. If there is a direct line between `washes` and `socks`, delete it.
5. Now tell the program that this is your date table. **Go back to the report view**, the first icon on the left. In the **Data** pane, click `days`. On the **Table tools** tab, click **Mark as date table**, turn the option on, choose the `date` column and save.

Item 5 makes the period calculations, in Step 3, work safely. Power BI only accepts it if the column has no repeated or missing days.

### In Tableau

1. Under **Connect > Text file**, open `days.csv` first. It will be the central table.
2. Drag `washes.csv` to the right of it. Below, there are two lists for choosing the fields (**Select a field**): choose `Date` in one and `Wash Date` in the other.
3. Drag `socks.csv` close to the **calendar**, not the washes, and link `Date` to `Missing Date`.
4. Check: both lines start from the calendar. Save with **File > Save As...**. Under **Save as type**, change `.twb` to `.twbx`. Remember: **Ctrl+S publishes to the internet**.

> **The golden rule:** to split by month, weekday or event, always use the columns of the **calendar**. If you use `wash_date` in a chart of socks, the result will be wrong.

## Step 1: the totals

Create the first calculation.

**In Power BI**, with the `washes` table selected, in **New measure**:

```dax
Total washes = SUM(washes[quantity])
```

**In Tableau**, in **Analysis > Create Calculated Field**, with the name `Total washes`:

```text
SUM([Quantity])
```

Make a column chart of `Total washes` by `year_month`. If the columns come sorted by height, sort by `year_month`, in ascending order, so that time runs from left to right. In Power BI, this is in the visual's three dots, under **Sort by**. Open the menu twice: the first time, choose `year_month`; the second, **Sort ascending**. In Tableau, the **T** button, on the bar at the top, shows the numbers on the chart.

**Practice 1.** Which month had the most washes? What seems to have changed in September 2026?

<details>
<summary>Show answer</summary>

December 2026, with 1,915 washes. In September 2026, business jumped. You will find out why in the next step.
</details>

➡️ **Back to the case:** do **Missions 1 and 2**.

## Step 2: a calculation with a condition

Sometimes you want to add up only one part: the washes of **one** machine, for example. A filter does it, but it changes the whole chart. When the condition is inside the calculation, you can show the part and the whole side by side.

### In Power BI

```dax
Washes on W5 = CALCULATE([Total washes], washes[machine] = "W5")
```

- The first part says **what** to calculate.
- The second says **under what condition**. Text goes in quotation marks.
- To require two conditions, add another one after a comma.

`CALCULATE` is the most important function in DAX. Read it like this: "calculate this, as if the filter were that".

> **Careful:** it **replaces** the filter on that column. In a chart split by `machine`, the `Washes on W5` measure shows the value for W5 in **every** bar. It isn't a bug: you always asked for W5. Split by another column, such as `year_month`.

### In Tableau

Create the field `Washes on W5`:

```text
SUM(IF [Machine] = "W5" THEN [Quantity] END)
```

- The `IF` looks at each row: if the machine is W5, it keeps the quantity; if not, it keeps nothing.
- The `SUM` adds up what was kept. Every `IF` finishes with `END`.
- If the table has one row for each thing, instead of a quantity, **count**: replace `SUM` with `COUNT` and, after `THEN`, put the column with the code.
- To require two conditions, join them with `AND`: `IF [Machine] = "W5" AND [Quantity] > 10 THEN ...`

> **Did you get a warning about nulls?** Those are the months in which no row meets the condition. Here, that is expected.

**Practice 2.** Show `Washes on W5` by `year_month`. In which month does it first appear? How many washes did it do in all?

<details>
<summary>Show answer</summary>

September 2026. W5 is a **new** machine, and it did 2,150 washes. It explains the jump in Practice 1.
</details>

## Step 3: the same period last year

The laundromat does more washes in January than in October. Is it growing? You can't tell: in winter, there are always more washes. This is called **seasonality**, a rise and fall that repeats every year.

To know whether something **changed**, compare January with the previous January.

### In Power BI

```dax
Washes last year = CALCULATE([Total washes], SAMEPERIODLASTYEAR(days[date]))
```

`SAMEPERIODLASTYEAR` takes the dates on the screen and goes back one year. That is why the calendar has to be complete.

Then, the change:

```dax
Change in washes = DIVIDE([Total washes] - [Washes last year], [Washes last year])
```

With the measure selected, click the **%** button, under **Measure tools**.

To check, create a **Table** visual with `year_month` and the three measures. Then, in the **Filters** pane, drag `period` to **Filters on this page** and select only `2026_27`. Without this filter, the first months are empty, because their previous year is not in the data, and the total row compares 18 months with 6.

### In Tableau

Here, the `period` column does the work. Create two fields:

```text
Washes 2025_26:  SUM(IF [Period] = "2025_26" THEN [Quantity] END)
Washes 2026_27:  SUM(IF [Period] = "2026_27" THEN [Quantity] END)
```

The name before the colon goes at the top of the window. The calculation goes in the large area. Then, the change:

```text
([Washes 2026_27] - [Washes 2025_26]) / [Washes 2025_26]
```

Name it `Change in washes`. In the **Data** pane, right-click it and choose **Default Properties > Number Format > Percentage**.

To check, put `Month` in **Rows**, double-click each of the three calculations and filter `Month` to keep only `01_Jan`, `02_Feb`, `09_Sep`, `10_Oct`, `11_Nov` and `12_Dec`. The other months exist in only one period. **Always place the column before the calculations.** In an empty worksheet, the double-clicks create dot charts. To see the total of the filtered months, take `Month` out of **Rows** afterwards.

### Both periods in one chart

In both tools, you can also **see** the comparison: a column chart with `month` on the axis and `period` splitting the colors. In Power BI, use the **Clustered column chart**, with `period` in **Legend**. In Tableau, put `Month` and then `Period` in **Columns**, and `Period` in **Color** as well.

Since `month` follows the calendar year, January and February are on the left, even though they come **after** December in each period. Read from September to December and then go back to January.

![Columns of washes by month, with both periods side by side: the second is taller in every month that can be compared](lesson-images/periods.png)

**Practice 3.** From September to February, in which month did washes grow the most compared with the previous year? By how much?

<details>
<summary>Show answer</summary>

September, with 30%. Every month grew between 23% and 30%. It makes sense: there were four machines, and now there are five.
</details>

> **Watch the day of the week.** January 9, 2027 was a Saturday. January 9, 2026 was a **Friday**. "The same day last year" almost never falls on the same day of the week. To compare Saturdays with Saturdays, don't use `SAMEPERIODLASTYEAR`: filter `weekday` and split by `period`.

> **To filter only some months,** use the `year_month` column in the same way: under **Filters on this page**, in Power BI, or under **Filters**, in Tableau. Select the months you want.

➡️ **Back to the case:** do **Mission 3**.

## Step 4: divide to compare

February had fewer washes than January. Did business fall? February also has fewer days. To compare, divide by the days when the laundromat was open.

**In Power BI:**

```dax
Washes per open day = DIVIDE([Total washes], DISTINCTCOUNT(washes[wash_date]))
```

**In Tableau**, with the same name, `Washes per open day`:

```text
SUM([Quantity]) / COUNTD([Wash Date])
```

`DISTINCTCOUNT` and `COUNTD` count **different** values. There are five rows per day, one for each machine, but the day counts only once.

> **Did the result come without decimal places?** In a division, they matter: 2.6 and 3.4 become "3" and "3". In Power BI, type the number of decimal places in **Measure tools**. In Tableau, right-click the field in the **Data** pane and choose **Default Properties > Number Format > Number (Custom)**. Use two decimal places.

**Practice 4.** From January to February 2027, by what percentage did total washes fall? What about washes per open day?

<details>
<summary>Show answer</summary>

The total fell 9%, from 1,897 to 1,720. Per open day, the drop was only 3%, from 63.2 to 61.4. Almost all of the "drop" was just the shorter month.
</details>

The same idea works for any division. The two parts can even come from **different tables**: if both are linked to the calendar, the tool calculates each one for the same month and then divides.

➡️ **Back to the case:** do **Missions 4 and 5**.

## Step 5: was it the event or the day?

On Saturdays, from May to October, the town has a farmers market. Does the market bring people to the laundromat?

First, filter `period` and keep only `2025_26`. Then show `Washes per open day` by `event`. Market days have 56.1 washes, against 45.7 on days without an event. It looks like it does.

But the market is always on a **Saturday**, and Saturday is already a busy day. To know whether it was the market, compare **Saturday with Saturday**:

1. Filter `weekday` and keep only `6 Sat`.
2. Split by `event` again.

![Two charts: among all days, the market seems to bring business; among Saturdays, it doesn't](lesson-images/market.png)

Among Saturdays, the ones with a market have 56.1, and the ones without an event, 59.4. **The effect disappeared.** It was Saturday, not the market.

> **When something always happens on the same day, there are two suspects: the event and the day.** To tell them apart, look for the day **without** the event, or the event **on another day**.

### How many days were there?

Before trusting a comparison, see how many days there are in each group. Count the rows of the calendar:

- **In Power BI:** `Number of days = COUNTROWS(days)`
- **In Tableau:** `COUNT([Date])`

Since the calendar has every day, this calculation works even for days when **nothing** happened. A daily average made with it includes the zeros. Just remember to leave out the days when the laundromat was closed.

> **In Tableau, a filter can hide the zeros.** Filters on the columns of the **calendar** cause no problem. But if you filter a column of `washes` or `socks`, the days without any row of that kind **disappear**, and the count of days comes out wrong. Instead of the filter, put the condition **inside the calculation**, with `IF`, as in Step 2.

### Day by day

For a list with the dates, put `date` in the rows, next to `event` and `attendant`.

- **In Power BI:** use the **Table** visual. If year, quarter and month appear, click the field's small arrow and choose `date`.
- **In Tableau:** the date becomes `YEAR(Date)`. In its small arrow, choose **Exact Date** and then **Discrete**.

**Practice 5.** In the `2025_26` period, how many Saturdays had a market? And how many had no event?

<details>
<summary>Show answer</summary>

26 with a market and 25 without an event. Both groups are a good size.
</details>

### A reminder: the heat map

You will need it in the next mission.

- **In Power BI:** use the **Matrix** visual, with one column in **Rows**, another in **Columns** and the measure in **Values**. In the measure's small arrow, choose **Conditional formatting > Background color**. Change the colors: white for the **Minimum** and a medium blue for the **Maximum**. The default ones are too light.
- **In Tableau:** put one column in **Columns** and another in **Rows**. Drag the calculation to **Color** and then again to **Label**. Finally, change **Automatic** to **Square**.

> **Two maps, two scales.** In each map, the largest number gets the strongest color, even if it is small. To compare one map with another, look at the **numbers**, not just the color.

➡️ **Back to the case:** do **Missions 6, 7 and 8**.

> **Always check which filters are on.** It is common to forget one from the previous mission.

## What you learned, in both tools

| Idea | In Power BI | In Tableau |
|---|---|---|
| Bring two fact tables together | Link both to the calendar | Link both to the calendar |
| Calculation with a condition | `CALCULATE(calculation, condition)` | `SUM(IF condition THEN value END)` |
| Previous year | `SAMEPERIODLASTYEAR` | One calculation for each period |
| Count different values | `DISTINCTCOUNT` | `COUNTD` |
| Count days, including the zeros | `COUNTROWS(days)` | `COUNT([Date])` |

## Before you open the solution

- both tables are linked to the calendar, and not to each other;
- you compared winter with winter;
- you separated more business from more missing socks;
- you wrote your estimate **before** opening the program.

All good? Write your conclusion using the template in the [guide](README.md) and open the annotated solution.
