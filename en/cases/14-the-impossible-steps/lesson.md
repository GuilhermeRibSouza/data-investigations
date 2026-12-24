# Lesson for Case 14: clean, compare and investigate

In this lesson, you combine and clean files, create calculations that see **beyond** the filter, and build a path from the summary to the details. The practice exercises use the **meters** and the **neighborhoods**. The steps are for the missions.

**How to study:**
- Choose **one** tool and follow only its sections.
- Keep the [case guide](README.md) open next to it. The missions and hints are there.
- The names of menus and buttons are in bold, as they appear in the English version of each tool.
- Don't open `solution.md`, `generate_data.py` or the `images` folder before the end: they give away the ending.

> **Stuck on a basic step?** Linking tables and creating calculations are in the [lesson for Case 12](../12-the-missing-pieces/lesson.md). Conditions, filters and decimal places are in the [one for Case 13](../13-the-socks-without-a-pair/lesson.md).

## Step 0: look before you clean

Open the two app files in your tool, without changing anything, and look for what doesn't match.

- **In Power BI:** in **Home > Get data > Text/CSV**, choose the file and click **Transform Data** instead of Load. In some versions, the button is in the small arrow next to **Load**. The **Power Query Editor** opens: it is Power BI's cleaning workshop. Bring all four files into it. For the other three, use **New Source** or **Get data**, inside the editor.
- **In Tableau:** under **Connect > Text file**, open `old_app.csv`. Below, click **Update Now** if the table doesn't appear. The other files are on the left.

There are four problems:

| Problem | Example |
|---|---|
| Columns with different names | `participant` and `code` |
| Different units | `minutes` and `seconds` |
| The same code written in several ways | `P07`, `p07`, `P07` with a space |
| The same walk sent twice | Two records with the same person, date and time |

> **The order matters.** To the tool, `P07` and `p07` may be two people. If you remove the duplicates **before** fixing the codes, some of them escape. First standardize, then remove.

## Step 1: combine and standardize

### In Power BI

Everything happens in the Power Query Editor. Each step is recorded on the right, under **Applied Steps**. Made a mistake? Click the **X** on that step.

> **The editor has two versions, with slightly different buttons.** If you can't find **Transform > Trim**, look under **Transform column > Text transforms**. If the bar only shows icons, expand it with the small arrow at its right corner.

> **To count the rows** in here, use **Transform > Count Rows**. Write down the number and delete that step with the **X**; otherwise, the table turns into a single number.

**Check the headers** of all four queries. If any of them has `Column1`, use **Use First Row as Headers**.

**In the `new_app` query:**

1. Click the `seconds` column. On the **Transform** tab, choose **Standard > Divide** and type `60`.
2. Double-click the column name and change it to `minutes`.
3. Rename `code` to `participant`.

**To combine:**

1. Click the `old_app` query. On the **Home** tab, open the small arrow on **Append Queries** and choose **Append Queries as New**.
2. Choose `new_app` as the second table and click **OK**.
3. On the right, under **Name**, change it to `records`.

The columns are matched **by name**. That is why you renamed them first.

**In the `records` query:**

1. Right-click the header of `participant` and choose **Transform > Trim**, which removes the spaces at both ends.
2. Right-click again and choose **Transform > UPPERCASE**.
3. Rename the column to `person`.
4. In the header's small arrow, uncheck `TEST`. If it doesn't appear in the list, click **Load more**.

Finally, right-click `old_app` and uncheck **Enable load**. A warning about possible data loss appears: click **Continue**. Do the same with `new_app`. They keep feeding `records`, but they take up no space in the model. Click **Close & Apply**.

### In Tableau

1. Drag `new_app.csv` **below** `old_app.csv`, until **Union** appears. Drop it there, and not on **New Base Table**, which is just below. A **union** stacks the rows of two files. It keeps the name `old_app.csv`.
2. Since the names are different, `Participant` is empty in the rows from the new app, and `code` is empty in the rows from the old one. The same happens with `Minutes` and `seconds`. You solve this with calculated fields.
3. Go to a worksheet and create two fields, in **Analysis > Create Calculated Field**.

Name: `Clean person`

```text
UPPER(TRIM(IFNULL([Participant], [code])))
```

Name: `Duration`

```text
IFNULL([Minutes], [seconds] / 60)
```

- `code` and `seconds` only exist in the second file, and Tableau leaves them in **lowercase**. The formula needs the exact name, as it appears in the **Data** pane.
- `IFNULL` uses the first value. If it is empty, it uses the second.
- `TRIM` removes the spaces at both ends. `UPPER` puts everything in capital letters.

### Link the tables

There are three: the records in the center, the participants on one side and the days on the other.

![Drawing of the three tables: records in the center, linked to participants by code and to days by date](lesson-images/model.png)

- **In Power BI:** in **Model view**, link `person` with `person` and `date` with `day`. The program may have already made the first link by itself. Both are **Many to one**.
- **In Tableau:** go back to the data source page and drag `participants.csv` and `days.csv` to the right of the union. For the link with the days, choose `Date` and `Day`. For the one with the participants, open the list on the records side, choose **Create Relationship Calculation** and write the same formula as `Clean person`. On the other side, choose `Person`.

**Practice 1.** How many rows does the union have, with the tests? And without them?

<details>
<summary>Show answer</summary>

3,234 with the tests and 3,228 without them. In Power BI, the first number is the sum of the rows of the two files, which are in the guide. In Tableau, count `Record`. The tests appear with a **Null** `Name`, because `TEST` is not in the list of participants.
</details>

➡️ **Back to the case:** do **Missions 1 and 2**. In Tableau, remove the null name from the charts: right-click it and choose **Exclude**.

> **Write down the totals before you go on.** In the next step, the duplicates go away, and in Power BI the old numbers go with them. Keep the submissions and the steps of the top five.

## Step 2: remove the duplicates

What makes a walk unique? Not the `record`: each submission gets a new number. It is the combination of **person, date and start time**. Nobody starts two walks in the same minute.

### In Power BI

1. Go back to the editor, in **Home > Transform data**, and open the `records` query.
2. Click `person`. Holding **Ctrl**, click `date` and `start`. All three are selected.
3. Right-click one of them and choose **Remove Duplicates**.
4. Click **Close & Apply**.

If you select **all** the columns, nothing is removed, because the `record` is always different.

### In Tableau

Here, you don't delete the rows. You mark which ones count. Create the field `Valid`:

```text
[Clean person] <> "TEST"
AND [Record] = {FIXED [Clean person], [Date], [Start] : MIN([Record])}
```

The part between braces is new. Read it like this: "**for each** combination of person, date and start, find the smallest record number". If the walk was sent twice, only the first submission has that number.

Now create a field with the meters that count, `Unique meters`:

```text
IF [Valid] THEN [Meters] END
```

From here on, use `Unique meters` instead of `Meters`. For the steps and the duration, create fields in the same way. If you count the records in which `Valid` is false, the 6 tests are included along with the duplicates.

**Practice 2.** How many different walks are there? How many submissions were duplicates?

<details>
<summary>Show answer</summary>

3,124 walks, and 104 duplicate submissions. If you had removed the duplicates **before** fixing the codes, 54 of them would have escaped.
</details>

➡️ **Back to the case:** do **Mission 3**.

## Step 3: calculations that see beyond the filter

In a table by participant, each row only sees **that** participant. That is almost always what you want. But to say "this person did 5% of the total", the same row needs to see **two** numbers: theirs and everyone's.

### The share of the total

**In Power BI**, with `records` selected, click **New measure**, on the **Table tools** tab, and create one at a time:

```dax
Total meters = SUM(records[meters])
```

```dax
Share of meters = DIVIDE([Total meters], CALCULATE([Total meters], ALL(participants)))
```

`ALL(participants)` says to **ignore** any filter that comes from the `participants` table. In every row, the bottom part of the division is always the grand total.

**In Tableau:**

```text
SUM([Unique meters]) / MIN({SUM([Unique meters])})
```

A calculation between braces, without a "for each", applies to the **whole table**. It gives the same number in every row. The `MIN` is only there because Tableau requires a calculation on both sides of the division.

Show the result as a percentage. **In Power BI,** click the measure and the **%** button, under **Measure tools**. **In Tableau,** right-click the field and choose **Default Properties > Number Format > Percentage**.

### The share of the group

What if the comparison is with the person's **neighborhood**, and not with everyone?

**In Power BI:**

```dax
Neighborhood meters = CALCULATE([Total meters], ALLEXCEPT(participants, participants[neighborhood]))
```

`ALLEXCEPT` ignores every filter on the table **except** the one on the neighborhood. Put `neighborhood` **and** `name` in the table: without the neighborhood column in view, there is no filter to keep. For the share, divide: `Share of the neighborhood = DIVIDE([Total meters], [Neighborhood meters])`.

**In Tableau**, with the name `Neighborhood meters`:

```text
{FIXED [Neighborhood] : SUM([Unique meters])}
```

Read: "for each neighborhood, add up the meters". The result repeats for everyone in the neighborhood. In a chart, use it with **Minimum**, not with a sum, so that it isn't added up several times. For the share, create `SUM([Unique meters]) / MIN([Neighborhood meters])`.

> **`FIXED` doesn't care about ordinary filters.** If you filter one neighborhood, the calculation between braces keeps using all the data. To make it obey a filter, right-click the filter and choose **Add to Context**.

**Practice 3.** Which neighborhood added up the most meters, and what share of the total does it have? In Coqueiral, who walked the most, and what share of the **neighborhood** does that person have?

<details>
<summary>Show answer</summary>

Centro, with 25% of the total, almost tied with Praia. In Coqueiral, Davi Castro, with 27% of the neighborhood's meters.
</details>

### Each person compared with themselves

A person who walks a little and another who walks a lot can have the same **habit**. To see the habit, compare the person with themselves in two situations.

Example: do people walk more on weekends? Adding up isn't enough, because there are 40 weekdays and only 16 weekend days. Compare **per day**.

**In Power BI:**

```dax
Meters per day = DIVIDE([Total meters], COUNTROWS(days))
```

```dax
Meters per weekend day = CALCULATE([Meters per day], days[weekday] IN {"6 Sat", "7 Sun"})
```

```dax
Meters per workday = CALCULATE([Meters per day], NOT days[weekday] IN {"6 Sat", "7 Sun"})
```

`IN` means "is one of these".

**In Tableau**, create `Meters per weekend day`:

```text
SUM(IF [Weekday] IN ("6 Sat", "7 Sun") THEN [Unique meters] END)
/ MIN({COUNTD(IF [Weekday] IN ("6 Sat", "7 Sun") THEN [Date] END)})
```

The top part adds up the meters. The bottom part counts the different days, in the **whole** table. That way, a person who didn't walk on one Saturday is still divided by all 16 days. For `Meters per workday`, write `NOT` before the field, in both parts: `IF NOT [Weekday] IN ("6 Sat", "7 Sun") THEN ...`

Then divide one by the other. Above 1, the person walks more on weekends. Below 1, less. Show two decimal places: without them, 1.3 and 0.8 become "1" and "1".

**Practice 4.** In which neighborhood is the habit of walking more on weekends strongest? How many times more?

<details>
<summary>Show answer</summary>

Praia, with 1.6 times the meters of a workday. The weakest is Vila Nova, with 1.3.
</details>

➡️ **Back to the case:** do **Missions 4 and 5**. For the pace, you will need a calculation **in each row** of the records table:

- **In Power BI:** select `records` and click **New column**, not New measure. A **calculated column** stores one value for each row. Example: `speed = DIVIDE(records[meters], records[minutes])`.
- **In Tableau:** it is an ordinary calculated field, without `SUM`: `[Unique meters] / [Duration]`.

## Step 4: a limit you can move

How many walks are longer than 3 kilometers? And 5? Instead of creating one calculation for each limit, create **a parameter**: a number that whoever reads the dashboard can change with the mouse.

### In Power BI

1. On the **Modeling** tab, click **New parameter > Numeric range**.
2. Name: `Minimum distance`. Type: **Whole number**. Minimum `0`, maximum `10000`, increment `500`, default `0`.
3. Leave the option to add the slicer to the page checked and click **Create**.

A slider appears on the page, and a new table in the **Data** pane. Inside it, there is a measure with the chosen value. In English, it is called `Minimum distance Value`. In other languages, the name may be different: use the one that appears in **your** pane.

```dax
Long walks = COUNTROWS(FILTER(records, records[meters] >= [Minimum distance Value]))
```

`FILTER` goes through each row of `records` and keeps only the ones that meet the condition. `COUNTROWS` counts what is left.

```dax
Largest minus smallest =
VAR longwalks = FILTER(records, records[meters] >= [Minimum distance Value])
RETURN MAXX(longwalks, records[meters]) - MINX(longwalks, records[meters])
```

- `VAR` stores a result under a name, to use after `RETURN`.
- `MAXX` and `MINX` find the largest and the smallest value **within that list**.

### In Tableau

1. In the **Data** pane, open the small arrow at the top and choose **Create Parameter**.
2. Name: `Minimum distance`. Type: **Integer**. Allowable values: **Range**. Check all three boxes and fill them in: **Minimum** `0`, **Maximum** `10000` and **Step size** `500`.
3. Right-click it and choose **Show Parameter**. Change the value with the control's small arrows.

On its own, the parameter does nothing. It needs to be in a calculation. Create `Long walks`:

```text
COUNT(IF [Unique meters] >= [Minimum distance] THEN [Record] END)
```

And `Largest minus smallest`:

```text
MAX(IF [Unique meters] >= [Minimum distance] THEN [Unique meters] END)
- MIN(IF [Unique meters] >= [Minimum distance] THEN [Unique meters] END)
```

### Read with care

The difference between the largest and the smallest shows whether a person **varies**. But it is misleading when few walks are left: with only one, the difference is always **zero**. Show the two calculations together.

**Practice 5.** Filter the **Praia** neighborhood (in Power BI, drag `neighborhood` to **Filters on this page**; in Tableau, to **Filters**) and set the limit to 3,000 meters. How many walks are left? Who has the most? And who has fewer than five?

<details>
<summary>Show answer</summary>

181 walks. Ângela Serra has 41. Raul Teles and Wanda Peixoto have fewer than five: for these two people, the difference doesn't say much.
</details>

➡️ **Back to the case:** do **Mission 6**.

## Step 5: from the summary to the details

A summary tells you **who** to look at. The details show **what** the person did. Let's connect the two.

### The details: one point for each walk

A **scatter plot** uses a number on each axis. In this practice, minutes on the horizontal and meters on the vertical. While you build it, filter `name` and keep only **Bruna Lins**. Remove that filter only after creating the connection.

- **In Power BI:** on a new page, called `Details`, create a **Scatter chart**. Put `minutes` on the **X-axis**, `meters` on the **Y-axis** and `record` in **Values**. The axes appear as **Sum**. Leave them that way: each point is just one record, so the sum is the value itself. Don't change it to "Don't summarize", which makes the chart fail.
- **In Tableau:** in a worksheet called `Details`, put `Duration` in **Columns**, `Unique meters` in **Rows** and `Record` in **Detail**, on the **Marks** card. If a warning about too many values appears, click **Add all members**. The warning about nulls comes from the duplicate submissions, which were left without a value: you can ignore it.

![Scatter plot for Bruna Lins: the more minutes, the more meters, with the points spread around a line](lesson-images/details.png)

Notice that the points are spread out. Even someone who always walks the same way varies a little.

### A date on the axis

- **In Tableau:** put `Date` on the axis and, in its small arrow, choose **Exact Date**. Tableau replaces the points with lines: on the **Marks** card, change **Automatic** to **Circle**.
- **In Power BI:** with one point for each record, the scatter chart doesn't accept dates. Use the **day number**. With `records` selected, in **New column**, create:

```dax
day_number = DATEDIFF(DATE(2027, 4, 5), records[date], DAY) + 1
```

`DATEDIFF` counts the days between two dates. Day 1 is April 5, the first of the challenge. To find the exact date of a point, also put a **Table** on the page, with `date`, `start` and the numbers.

### The connection

**In Power BI, with drill-through:**

1. On the `Details` page, click an empty space. In the **Visualizations** pane, look for **Drill through** and drag `name` there. A back button appears, with an arrow. In the editor, use **Ctrl+click** on it. If it covers a title, drag it away.
2. Go back to the summary: a bar chart by `name`.
3. **Right-click** a bar and choose **Drill through > Details**. The page opens with only that person.

**In Tableau, with an action:**

1. Create a worksheet called `Summary`, with a bar chart of `Unique meters` by `Name`.
2. Create a dashboard with the **New Dashboard** icon. On the left, under **Size**, choose **Automatic**. Drag `Summary` and `Details` onto it.
3. In the **Dashboard > Actions** menu, click **Add Action > Filter**.
4. For the source, keep only `Summary`. For the target, only `Details`. Under **Run action on**, choose **Select**. Under **Clearing the selection will**, choose **Exclude all values**: with nobody selected, the details are empty.
5. Click a bar in the summary: the details show only that person.

**Practice 6.** Open the details for **Bruna Lins**. How long was her longest walk in meters, and how much time did it take?

<details>
<summary>Show answer</summary>

11,129 meters, in 105 minutes. She is a triathlete.
</details>

➡️ **Back to the case:** do **Missions 7 and 8**.

> **To leave only some walks out of a calculation,** use a condition that describes them, as in Step 2 of Case 13. Describe the **behavior**, not just the person's name: their honest walks still count.

## What you learned, in both tools

| Idea | In Power BI | In Tableau |
|---|---|---|
| Stack files | Append Queries | Union |
| Standardize text | Trim and UPPERCASE | `TRIM` and `UPPER` |
| Count each walk once | Remove Duplicates | `{FIXED ... : MIN([Record])}` |
| Compare with the total | `ALL` | Calculation between braces |
| Compare with the group | `ALLEXCEPT` | `FIXED` |
| A limit that moves | Parameter and `FILTER` | Parameter and `IF` |
| From the summary to the details | Drill-through | Filter action |

## Before you open the solution

- you fixed the codes before removing the duplicates;
- you can say whether each calculation sees the person, the group or everyone;
- you checked how many walks are behind each comparison;
- you wrote your explanation **before** opening the evidence.

All good? Write your conclusion using the template in the [guide](README.md) and open the annotated solution.
