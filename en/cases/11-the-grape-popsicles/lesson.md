# Lesson for Case 11: your first charts in Power BI and Tableau

This lesson is for people who have never opened either tool. You learn a feature, practice it on **all** the popsicles, paid or not, and then use the feature in one of the case's missions.

**How to study:**
- Choose **one** tool and follow only its sections. If you like, do it again later in the other one: it is great practice.
- Keep the [case guide](README.md) open next to it. The missions and hints are there.
- Click without fear. **Ctrl+Z** undoes almost everything (on a Mac, **Command+Z**).
- Don't open `solution.md`, `generate_data.py` or the `images` folder before the end: they give away the ending.

> **Your screen may look a little different.** Both tools are updated often, and a button may change its name or place. The images in this lesson were made separately, just so you can compare the **shape** of the chart and the **numbers**. The colors and fonts won't be the same, and your chart may come without the numbers. To see a number, rest the mouse on the bar, point or square.

## The two tools in one table

Both do the same thing: you drag columns from the table, and they become charts. What changes is the names.

| Idea | In Power BI | In Tableau |
|---|---|---|
| Where the table's columns are | **Data** pane | **Data** pane |
| Where you build a chart | A **visual**, inside the report page | A **worksheet** just for it |
| Where you drop the columns | **X-axis**, **Y-axis**, **Legend**, **Values** | **Columns**, **Rows**, **Marks** card |
| Where you bring several charts together | The **page** itself | A **dashboard** |
| A filter the reader can click | **Slicer** | **Show Filter** |
| Saved file | `.pbix` | `.twbx` |

The biggest difference is in the second row. In Power BI, you put several charts on the same page from the start. In Tableau, you make one chart per worksheet and then bring them all together in a dashboard.

## Step 0: install and import

### In Power BI

1. Install Power BI Desktop from [Microsoft's page](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop) and open it. If it invites you to sign in to an account, you can close the invitation: you don't need one in this course.
2. On the start screen, click **Blank report**.
3. On the **Home** tab, choose **Get data > Text/CSV**.
4. The program may offer a new screen for importing data (**Introducing the new Get Data experience**). Decline with **No thanks** to follow these steps. If you have already accepted, no problem: click **Browse...**, choose the file and then **Next**.
5. Open `popsicles.csv`. A preview of the table appears.
6. Click **Load**.
7. Save with **File > Save as**. To keep it on your computer, and not in the cloud, click **Browse this device**.

The white area in the middle is the page. On the right is the **Data** pane. Click the small arrow next to `popsicles` to see the columns.

**Check the total:** on the left, click the **Table view** icon. The bottom of the screen should show 1,572 rows. Then go back to the first icon, the report.

### In Tableau

1. Install Tableau Desktop Public Edition from [Tableau Public](https://public.tableau.com/app/discover) and open it.
2. On the start screen, under **Connect**, choose **Text file** and open `popsicles.csv`.
3. The data source page appears, with a preview.
4. **Check the total:** the same page should show 10 fields and 1,572 rows.
5. At the bottom, click the **Sheet 1** tab.
6. Save with **File > Save As...**. Under **Save as type**, choose the one that ends in `.twbx`, which keeps the data together with the charts.

The columns appear in the **Data** pane, on the left. Tableau may show the names with a capital letter, such as `Flavor`. They are the same columns.

> **Careful: in Tableau Public, don't use Ctrl+S to save.** In the version we tested, that shortcut is for **Save to Tableau Public**, which **publishes your work on the internet**, where anyone can see it. To keep it only on your computer, always use the menu, **File > Save**. The data in this course is made up, but never publish a company's real data.

> **If the screen feels cramped:** the **Show Me** panel, on the right, suggests ready-made charts. We won't use it. Click its name to close it.

### Check the types

Each column has a **type**, and the icon next to the name helps you recognize it:

| Type | Example | Used for | Icon in Power BI | Icon in Tableau |
|---|---|---|---|---|
| **Text** | `flavor` | Splitting into groups | None | `Abc` |
| **Number** | `price` | Doing math | Σ | `#` |
| **Date** | `date`, `week` | Showing time passing | Calendar | Calendar |

If `date` or `week` came in as text, fix it:

- **In Power BI:** click the column in the **Data** pane. On the **Column tools** tab, change the **Data type** to **Date**.
- **In Tableau:** click the icon to the left of the column name and choose **Date**.

> **Investigator's question:** what is one row of this table? A day, a person or a popsicle? The answer changes what you can count.

## Step 1: a single number

Before any chart, find out how big the subject is. Let's **count** the popsicles.

### In Power BI

1. Click an empty spot on the page.
2. In the **Visualizations** pane, click the **Card** icon, which has the number 123. The name of each icon appears when you rest the mouse on it.
3. Drag `popsicle` from the **Data** pane to the **Value** field, in the **Visualizations** pane. Don't drop it on the card itself: it may turn into a list of codes.
4. The card shows a code, such as `P0001`. Click the small arrow next to `popsicle`, in the **Value** field, and choose **Count**. The **Count (Distinct)** option counts different values. Here it would give the same result, because no code is repeated.

> **It will almost always be like this.** Since `popsicle` is text, Power BI may show the first code (**First**) instead of counting. In the next charts, always check and change it to **Count**.

**Does the card show 1.572K or 2K?** Power BI shortens large numbers. To see the whole number:

1. With the card selected, click **Format your visual**, the brush icon in the **Visualizations** pane.
2. On the **Visual** tab, open **Callout**.
3. In the **Cards** list, change **All** to the name of your field. Otherwise, the next option doesn't appear.
4. Under **Value**, change **Display units** to **None**.

### In Tableau

1. In the **Data** pane, look for the field `popsicles.csv (Count)`. Tableau creates it on its own, to count the rows of the table. Once dropped, it appears as `CNT`.
2. Drag that field to **Text**, on the **Marks** card.

The result should be **1,572**.

### Count or add up?

Counting answers "how many popsicles?". Adding up `price` answers "how much money?". To add up:

- **In Power BI:** create another card and drag `price` to the **Value** field. Power BI already adds up numbers. Change the display units, as above, to read the whole total.
- **In Tableau:** create a new worksheet, with the first icon next to the tabs at the bottom. Drag `Price` to **Text**. Tableau shows `SUM(Price)`.

**Exercise 1.** How much are all the popsicles that left the freezer worth together, paid or not?

<details>
<summary>See the answer</summary>

$6,288. You can check it in your head: 1,572 popsicles at $4.
</details>

## Step 2: filter

A **filter** keeps only the rows that matter. Let's look only at the `lime` flavor.

### In Power BI

1. Click the card with the count, to select it.
2. In the **Filters** pane, drag `flavor` to **Filters on this visual**. If the pane is closed, click its small arrow.
3. Select only `lime`.
4. To remove the filter later, click the **X** on the `flavor` box.

There are three places to drop a filter: it can apply only to **this visual**, to the whole page or to every page.

### In Tableau

1. In the worksheet with the count, drag `Flavor` to the **Filters** box.
2. Select only `lime` and click **OK**.
3. To change the flavor, click the small arrow on `Flavor`, in the **Filters** box, and choose **Edit Filter**. The arrows only appear when you move the mouse over the field.
4. To remove the filter, drag `Flavor` out of the box.

The filter applies only to that worksheet. To make it apply to others, click the small arrow on the field, in the **Filters** box, and use **Apply to Worksheets**.

**Exercise 2.** How many lime popsicles left the freezer? And strawberry?

<details>
<summary>See the answer</summary>

340 lime and 223 strawberry.
</details>

Finished? Remove the filter. Leaving a forgotten filter on is one of the most common mistakes in both tools. **When a number looks strange, check the filters first.**

➡️ **Back to the case:** do **Mission 1**.

> **A page for each thing:** to keep the exercises apart from the investigation, create new pages (in Power BI) or worksheets (in Tableau) for the missions. The button is at the bottom, next to the tabs. Give each one a name, such as `Mission 1`: double-click the tab and type. You will need to find them later.

## Step 3: lines, to see time pass

Use lines when the question is "**when** did it change?". Let's count the popsicles in each week.

### In Power BI

1. Click an empty spot and choose **Line chart**. It starts out small: drag a corner to make it bigger.
2. Drag `week` to the **X-axis**.
3. Power BI usually groups dates by year, quarter, month and day. Click the small arrow on `week`, in the **X-axis**, and choose `week` instead of **Date Hierarchy**.
4. **Only then**, drag `popsicle` to the **Y-axis** and check that it is counting.
5. The axis may start at 140. To start at zero, go to **Format your visual > Y-axis > Range** and type `0` under **Minimum**.

### In Tableau

1. Create a worksheet and drag `Week` to **Columns**. Tableau shows only the year.
2. Click the small arrow on that field and choose **Exact Date**.
3. Drag `popsicles.csv (Count)` to **Rows**.

Both should look like this. Your line may be curved and may not have the points or the numbers:

![Line chart with all the popsicles per week, always between 141 and 181](lesson-images/lines.png)

> **Look at the axis.** If it doesn't start at zero, a small difference looks huge. Overall, the weakest week had 141 popsicles, and the strongest, 181. With the axis starting at 140, the second looks dozens of times bigger than the first.

> **The axis may show other dates.** The tools choose which dates to write, and they are not always Mondays. To find the date of a point, rest the mouse on it. **Count the points too:** there are ten weeks. If a point is missing after a filter, the total that week was zero.

**Exercise 3.** How many popsicles left the freezer in the week of October 26?

<details>
<summary>See the answer</summary>

141. Rest the mouse on a point to see the date and the number.
</details>

➡️ **Back to the case:** do **Mission 2**.

## Step 4: bars, to compare groups

Use bars when the question is "**which** one is the biggest?". Let's compare the hours.

### In Power BI

1. Click an empty spot and choose **Clustered bar chart**. "Clustered" means that the bars sit side by side, not stacked. Check the name by resting the mouse on the icon.
2. Drag `hour` to the **Y-axis** and `popsicle` to the **X-axis**.
3. The chart comes with the biggest bar on top. To put the hours in clock order, you need **two trips** to the same menu. Click the three dots on the chart, **More options**, and choose **Sort by > `hour`**.
4. Go back to the menu and choose **Sort ascending**.

### In Tableau

1. In a new worksheet, drag `Hour` to **Rows** and `popsicles.csv (Count)` to **Columns**.
2. The hours already come in clock order. If you want the biggest bar on top, click the sort descending button on the toolbar.
3. If the bars come out thin, open the **Standard** list, on the same toolbar, and choose **Entire View**.

![Bar chart with the popsicles per hour: 15h and 16h are the busiest](lesson-images/bars.png)

> **When should you sort?** Flavors have no order of their own, so the biggest bar comes first. Hours and days of the week do: keep the order of the clock and the calendar.

**Exercise 4.** Which are the two hours when the most popsicles leave?

<details>
<summary>See the answer</summary>

`15h`, or 3 p.m. (323), and `16h`, or 4 p.m. (282).
</details>

## Step 5: a filter on a single chart, and colors

### Two charts, one filter

Sometimes you want the same chart with and without a filter, side by side.

- **In Power BI:** click the chart, copy it with **Ctrl+C** and paste it with **Ctrl+V**. The copy lands almost on top of the original: drag it to the side. Then drop the filter in **Filters on this visual** only on the copy. When you click a bar in one chart, the others on the page react. Click the same bar again to go back to normal.
- **In Tableau:** right-click the worksheet's tab and choose **Duplicate**. Then put the filter only on the copy.

➡️ **Back to the case:** do **Mission 3**.

### Color as a second question

The height of the column answers one question, and the color can answer another. Let's look at the flavors of each day.

**In Power BI**

1. Choose **Stacked column chart**.
2. Drag `day` to the **X-axis**, `popsicle` to the **Y-axis** and `flavor` to the **Legend**.
3. If the days come out of order, use the two trips to the menu from Step 4: sort by `day` and then ascending.
4. The mouse only shows the piece for **one** flavor. To see the height of the whole column, turn on **Format your visual > Total labels**. To see the number for each piece, turn on **Data labels**.

**In Tableau**

1. In a new worksheet, drag `Day` to **Columns** and `popsicles.csv (Count)` to **Rows**.
2. Drag `Flavor` to **Color**, on the **Marks** card.
3. The mouse only shows the piece for **one** flavor. To find the height of the whole column, remove `Flavor` from **Color** for a moment, read the number and undo with **Ctrl+Z**.
4. To change the colors, click **Color** and then **Edit Colors**. In Mission 4, a strong color for `no` helps a lot.

The order of the flavors inside the column may be the reverse of the image. What matters is the height:

![Stacked column chart: Saturday has many more popsicles than the other days, with all five flavors](lesson-images/columns.png)

**Exercise 5.** How many popsicles left on Saturdays? Is that more or less than twice as many as on Mondays?

<details>
<summary>See the answer</summary>

605 on Saturdays and 185 on Mondays: more than **three times** as many.
</details>

➡️ **Back to the case:** do **Mission 4**, with `paid` in place of `flavor`.

## Step 6: a heat map, to cross two questions

"On which day?" and "at what time?" are two questions. A **heat map** answers both: it is a table where the color shows the size of the number.

### In Power BI

1. Choose the **Matrix** visual. Watch out for the icon next to it, **Table**, which looks very similar.
2. Drag `hour` to **Rows**, `day` to **Columns** and `popsicle` to **Values**.
3. If codes appear, click the small arrow on `popsicle`, under **Values**, and choose **Count**.
4. In the same arrow, choose **Conditional formatting > Background color**.
5. Under **Format style**, choose **Gradient**. The window may open on **Rules**, which doesn't work here.
6. Choose the colors: white for the **Minimum** and dark blue for the **Maximum**. Click **OK**. Otherwise, Power BI uses two light colors, and no square stands out.

### In Tableau

1. In a new worksheet, drag `Day` to **Columns** and `Hour` to **Rows**.
2. Drag `popsicles.csv (Count)` to **Color**, on the **Marks** card.
3. If the squares don't appear, change **Automatic** to **Square**, in the menu on the **Marks** card.
4. To see the numbers, drag the count again, this time to **Label**.

![Heat map with all the popsicles: Saturdays are darker, especially at 15h](lesson-images/map.png)

**Exercise 6.** Which is the darkest square, and how many popsicles does it have?

<details>
<summary>See the answer</summary>

Saturday at `15h`, or 3 p.m., with 101.
</details>

> **An empty square is an answer too.** When you filter, some combinations disappear from the map. That means zero, not an error.

➡️ **Back to the case:** do **Mission 5**.

## Step 7: a dashboard that responds to clicks

A **dashboard** brings the charts together and lets the reader explore. Let's build one with the flavors and a clickable filter for `day`.

### In Power BI

1. On a new page, create a bar chart with `flavor` and the count of `popsicle`.
2. Click an empty spot and choose **Slicer**.
3. Drag `day` to its **Field**. If a day is hidden, make the box bigger.
4. Click a day. The chart changes right away. To select more than one, hold **Ctrl** while you click.
5. To **remove** just one day, select all the others with **Ctrl**.

### In Tableau

1. In a new worksheet, make the bar chart with `Flavor` and the count.
2. In the **Data** pane, click the small arrow on `Day` and choose **Show Filter**. A list of checkboxes appears next to the chart.
3. At the bottom, click the **New Dashboard** icon.
4. In the **Sheets** list, on the left, drag yours to the center. The filter comes along. If the list is long, scroll to the end.
5. If the names in the filter are cut off, make the dashboard bigger: under **Size**, on the left, choose **Automatic**.
6. Check and uncheck the days.

**Exercise 7.** On Mondays only, which flavor is the most popular? And the second?

<details>
<summary>See the answer</summary>

Coconut, followed by grape.
</details>

➡️ **Back to the case:** do **Mission 6**.

## Step 8: the final proof

For **Mission 7**, you only need to combine what you already know: columns, color and **three** filters.

- **`paid`:** only `no`.
- **`day`:** only `2 Tue` and `4 Thu`.
- **`date`:** from November 9 on.
  - **In Power BI**, build the axis first, as explained just below. The `date` filter appears on its own in the **Filters** pane: click it, change the type to **Advanced filtering**, choose **is on or after**, enter the date and click **Apply filter**.
  - **In Tableau**, when you drop `Date` in **Filters**, choose **Range of Dates** and click **Next**. Then choose **Starting date** and pick the day on the calendar.

> **Careful with the date.** If your program uses the format of another country, it may ask for the **day before the month**. When in doubt, pick the date on the calendar.

On the axis, use `date` with each day separate:

- **In Power BI**, choose `date` instead of **Date Hierarchy**, as in Step 3.
- **In Tableau**, choose **Exact Date** and then **Discrete**, in the same small arrow.

Color by `lifeguard`: in the **Legend** in Power BI or in **Color** in Tableau. **In Tableau**, also change **Automatic** to **Bar**, on the **Marks** card. Otherwise, it draws lines, and an isolated day becomes a dot that is hard to see. If the axis doesn't show every date, rest the mouse on each column.

➡️ **Back to the case:** do **Missions 7 and 8**.

## Which chart should I use?

| The question is... | Use |
|---|---|
| How much, in total? | Card |
| When did it change? | Lines |
| Which one is the biggest? | Bars |
| How is the total divided? | Stacked columns, with color |
| In which combination of two things? | Heat map |
| What if I look at only one part? | Filter |

## Before you open the solution

- you did all eight missions and wrote your conclusion;
- you checked the filters before trusting a number;
- you can say which chart answers each question;
- you separated what the charts show from what you imagine.

All good? Write your conclusion using the template in the [guide](README.md) and open the annotated solution.
