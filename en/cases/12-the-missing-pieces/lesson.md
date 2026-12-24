# Lesson for Case 12: link tables and create your own calculations

In this lesson, you link four tables and create your first **measures**. The practice exercises use the **time** the games spend on the tables. The missing pieces are for the missions.

**How to study:**
- Choose **one** tool and follow only its sections.
- Keep the [case guide](README.md) open next to it. The missions and hints are there.
- The names of menus and buttons are in bold, as they appear in the English version of each tool.
- Don't open `solution.md`, `generate_data.py` or the `images` folder before the end: they give away the ending.

> **Your screen may look a little different.** The images were made separately, so you can compare the **shape** and the **numbers**. If your chart doesn't show the numbers, rest the mouse on it.

## Step 0: import four tables

### In Power BI

1. Create a **Blank report**.
2. In **Home > Get data > Text/CSV**, open `loans.csv` and click **Load**. Some versions show a different screen:
   - if you get an invitation to the new import experience, decline with **No thanks**;
   - if the screen asks for the **File path**, click **Browse...**, choose the file and continue with **Next** and **Load**. Leave the rest as it is.
3. Repeat with `games.csv`, `tables.csv` and `servers.csv`.
4. Save with **File > Save as**. To keep it on your computer, click **Browse this device**.

The **Data** pane, on the right, should show four tables. Click the small arrow next to each one to see its columns.

**Check the headers.** It is common for `games` and `servers` to come with columns called `Column1`, `Column2` and `Column3`. Power BI didn't notice that the first row is the header. To fix it:

1. On the **Home** tab, click **Transform data**. Another window opens.
2. On the left, choose the table.
3. Click **Use First Row as Headers**. If the bar at the top only shows icons without names, click the small arrow at its right corner to expand it.
4. Repeat for the other table and click **Close & Apply**.

### In Tableau

1. Under **Connect > Text file**, open `loans.csv`. If you already have other work open, start with **File > New** and click **Connect to Data**.
2. It appears as a rectangle at the top of the data source page. On the left, under **Files**, are the others. **Don't drag any of them yet.** If `envelope.txt` appears in the list, leave it alone: it gives away the ending.
3. Save with **File > Save As...**. Under **Save as type**, change `.twb` to `.twbx`, which keeps the data together with your work.

> **Remember:** in Tableau Public, **Ctrl+S publishes to the internet**. To save only on your computer, use the menu, **File > Save**.

## Step 1: why link?

Look at one row of `loans`:

| loan | date | game | table | server | minutes |
|---|---|---|---|---|---|
| L0001 | 2027-01-05 | G04 | T6 | S4 | 73 |

Which game is `G04`? The answer is in `games`, in the row where `game_code` is also `G04`: **Islands and Ships**.

Why not write everything in a single table? Because the name "Islands and Ships" would have to be repeated in each of its 95 loans. If the name ever changed, you would have to correct every one of them.

- The table in the middle stores the **events**: each loan is a new row. It is called a **fact table**.
- The tables around it **describe** who, what and where. Each code appears only once. They are called **dimension tables**.

![Drawing of the four tables: the loans table in the center, linked to games, tables and servers by their codes](lesson-images/model.png)

With the central table in the middle and the others around it, the drawing looks like a star. That is why it is called a **star schema**.

> **Investigator's question:** look at the columns of `games`, `tables` and `servers`. Which of them could explain a lost piece?

## Step 2: create the relationships

### In Power BI: first, see the error

This step shows what happens when you **forget** to link. It is worth seeing once, so you can recognize it later.

1. On the left, click the third icon, **Model view**. Each table is a rectangle.
2. If there is already a line between two of them, Power BI tried to guess. Right-click the line and choose **Delete**.
3. Go back to the report, the first icon. Create a **Clustered bar chart** with `game_name`, from the `games` table, on the **Y-axis**, and `minutes`, from the `loans` table, on the **X-axis**.

![Bar chart in which all twelve games have exactly the same value](lesson-images/error.png)

**Every game with the same number.** Without the link, Power BI doesn't know which minutes belong to which game, so it repeats the total in every bar. If you ever see bars that are all equal, check the relationships.

### In Power BI: now, link them

1. In **Model view**, drag `game`, from `loans`, and drop it on `game_code`, in `games`.
2. If a window opens, check that both columns are selected and that the **Cardinality** is **Many to one**. Then click **Save**.
3. Do the same with `table` and `table_code`, and with `server` and `server_code`.

Each line has a **1** on one side and an **asterisk** on the other. Read it like this: **one** game appears in **many** loans. The `1` should be on the side of `games`, `tables` and `servers`.

Go back to the chart: now each bar has its own size.

### In Tableau

1. On the data source page, drag `games.csv` from the **Files** list to the right of `loans.csv`. Drop it when a line appears between the two.
2. Below, Tableau asks for the fields that link the tables. Choose `Game` on one side and `Game Code` on the other.
3. Do the same with `tables.csv` (`Table` and `Table Code`) and `servers.csv` (`Server` and `Server Code`). Drop each one close to `loans.csv`, not below `games.csv`. **All three lines must start from `loans.csv`.** If a table links to the wrong one, drag it closer to the central one.
4. Click the **Sheet 1** tab. In the **Data** pane, the columns appear grouped by table.

Tableau doesn't let you put tables together without saying how they are linked. That is why the equal-bars error is more common in Power BI.

**Practice 1.** Make a bar chart with the total `minutes` by `game_name`. Which game took up the tables for the longest time, in total?

<details>
<summary>Show answer</summary>

Chess. In Tableau, the bar for the game is `SUM(Minutes)`.
</details>

### To see a total

Sometimes you want just one number, without splitting it by anything.

- **In Power BI:** click an empty space, choose the **Card** visual and drag the column onto it. If the number comes abbreviated, such as `48K`, open **Format your visual > Callout**. Choose the field under **Cards**, open the **Value** section and change **Display units** to **None**.
- **In Tableau:** in a new worksheet, drag the column to **Text**, on the **Marks** card.

To **count** the loans, use the `loan` column:

- **In Power BI:** in its small arrow, inside the visual, choose **Count**.
- **In Tableau:** the screen fills up with all 1,210 codes. That is normal. In the field's small arrow, on the **Marks** card, choose **Measure > Count**.

> **In Tableau, is the chart too small, or are numbers missing?** On the bar at the top, change **Standard** to **Entire View**.

➡️ **Back to the case:** do **Missions 1 and 2**.

> **Stay organized:** create new pages (in Power BI) or worksheets (in Tableau) for the missions and give each one a name by double-clicking its tab.

## Step 3: your first calculation

In Case 11, you dragged a column and the tool counted or added it up. Now you will **write** the calculation and give it a name.

In Power BI, this is called a **measure**, and the language is called **DAX**. In Tableau, it is called a **calculated field**.

### In Power BI

1. In the **Data** pane, click the `loans` table. That is where the measure will be stored. The program opens the **Table tools** tab by itself.
2. On that tab, click **New measure**. The same button is on the **Home** tab. A formula bar appears at the top.
3. Delete whatever is written there, type the line below and press **Enter**:

```dax
Total loans = COUNTROWS(loans)
```

- Before the `=` comes the **name** you chose.
- `COUNTROWS` counts the rows of a table.

The measure appears in the **Data** pane, with a small calculator next to it. Drag it to charts as if it were a column.

### In Tableau

1. In a worksheet, choose **Analysis > Create Calculated Field**.
2. At the top of the window, name it `Total loans`.
3. In the large area, type the line below. If the window says the calculation is valid, click **OK**:

```text
COUNT([Loan])
```

- `COUNT` counts how many values there are.
- The square brackets mark the name of a column. Write it as it appears in the **Data** pane.

The new field is at the bottom of the **Data** pane, outside the tables. When you drop it on a chart, Tableau writes `AGG(Total loans)`. The `AGG` tells you that the calculation is already done.

### The same calculation, in any chart

Make a bar chart with the `Total loans` measure by `game_name`. Then replace `game_name` with `position`, from the `tables` table.

You didn't change the formula. The measure is recalculated for **each bar**, using only the rows of that bar. That is the great advantage of creating a measure.

**Practice 2.** Which game was borrowed the most? And which position in the café had the most loans?

<details>
<summary>Show answer</summary>

Chess, with 175, and the window table, with 268.
</details>

## Step 4: total or ratio?

Chess took up the tables for the longest time in total. So, is it the **slowest** game?

You can't tell. Maybe it is just the one borrowed the most. For a fair comparison, divide: **minutes per loan**.

### In Power BI

Create another measure in `loans`:

```dax
Minutes per loan = DIVIDE(SUM(loans[minutes]), [Total loans])
```

- `SUM(loans[minutes])` adds up the `minutes` column of the `loans` table.
- `[Total loans]` is the measure you already created. One measure can use another.
- `DIVIDE` divides the first part by the second. If the second is zero, it leaves a blank instead of showing an error.

> **Did the formula fail at the comma?** If your Power BI is set to use the separators of a country such as Brazil, replace the comma with a **semicolon**: `DIVIDE(SUM(loans[minutes]); [Total loans])`.

To show only one decimal place, click the measure in the **Data** pane. On the **Measure tools** tab, type `1` in the decimal places box.

### In Tableau

Create another calculated field, named `Minutes per loan`:

```text
SUM([Minutes]) / COUNT([Loan])
```

To show only one decimal place, right-click the field in the **Data** pane and choose **Default Properties > Number Format**. Then choose **Number (Custom)**, with one decimal place.

### Compare the two

Make two charts by `game_name`, side by side: one with the total `minutes` and another with `Minutes per loan`.

- **In Power BI:** copy the first one with **Ctrl+C** and paste it with **Ctrl+V**. The copy lands almost on top of the original, and it looks as if nothing happened. Drag it to the side and change the value.
- **In Tableau:** put both calculations in **Columns**, one next to the other. The same worksheet shows both charts.

In Power BI, sort each one by the largest bar. In Tableau, there is a single order for both: sort by one and then by the other.

**Practice 3.** Which game takes the longest per loan? Where does it rank in total minutes? Why?

<details>
<summary>Show answer</summary>

City Puzzle, with 98.3 minutes per loan. In the total, it is only 6th, because it went out just 35 times. Chess takes 47.6 minutes on average, but it went out 175 times.

![Two bar charts: Chess leads in total minutes, but City Puzzle leads in minutes per loan](lesson-images/total-and-ratio.png)
</details>

> **The total answers "how much?". The ratio answers "how often?" or "on average?".** Whoever shows up more often almost always has the largest total, whatever the subject. Before comparing people, places or products, ask: did they all have the same opportunities?

### Careful: the average of averages

Put the `Minutes per loan` measure in a card, without splitting it by game (in Tableau, in a new worksheet, drag it to **Text**). The result is **39.4**.

Now, if you add up the twelve game averages and divide by 12, you get **42.0**. Which one is right?

The **first**. In the average of averages, City Puzzle, with 35 loans, weighs the same as Chess, with 175. The measure gets it right: it adds up **everything** and only then divides. So create the calculation as a measure, instead of averaging numbers that are already averages.

➡️ **Back to the case:** do **Missions 3, 4 and 5**.

## Step 5: the measure in a heat map

In Case 11, the map counted rows. Now the color can show **your** measure. Let's cross `position` and `piece_size`, which are in different tables. The relationships take care of that.

### In Power BI

1. Choose the **Matrix** visual.
2. Drag `position` to **Rows**, `piece_size` to **Columns** and `Minutes per loan` to **Values**.
3. In the measure's small arrow, under **Values**, choose **Conditional formatting > Background color**.
4. Under **Format style**, choose **Gradient**, with white for the **Minimum** and a medium blue for the **Maximum**. A very dark blue hides the numbers. Click **OK**.

> **Did you change the measure and lose the color?** The color belongs to the measure you formatted. With another measure in **Values**, repeat steps 3 and 4.

### In Tableau

1. In a new worksheet, drag `Piece Size` to **Columns** and `Position` to **Rows**.
2. Drag `Minutes per loan` to **Color**, on the **Marks** card.
3. Drag the measure again, this time to **Label**.
4. The squares disappear and only the numbers are left. To bring them back, change **Automatic** to **Square**, on the **Marks** card.

**Practice 4.** At every table, the games of one size take longer. Which size?

<details>
<summary>Show answer</summary>

The ones with **small** pieces. Here, a whole **column** is darker: the size matters, and the table hardly does.

![Heat map of minutes per loan, by table position and piece size: small pieces take longer at every table](lesson-images/map.png)

The order of the rows and columns may be different on your screen.
</details>

➡️ **Back to the case:** do **Mission 6**.

## Step 6: just one period

To look at one period, filter the `date` column.

### In Power BI

1. On a new page, create two cards: one with the `Total loans` measure and another with `Minutes per loan`.
2. Create a **Slicer** and drag `date` to its **Field**. If year, quarter and month appear, click the field's small arrow and choose `date` instead of **Date Hierarchy**.
3. Choose the start and the end. The screen depends on the version:
   - **if you see a bar and the message "No filters applied"**, click the calendar icon. Under **Manual**, click the first day, then the last one, and then **Apply**. Without that, nothing changes;
   - **if you see two dates and a bar**, change the two dates.
4. Check that the cards changed.

> **The card abbreviates large numbers.** `1K` or `1.21K` may be 1,210. To see the whole number, change the **Display units**, as in Step 2.

### In Tableau

1. In a new worksheet, drag `Total loans` to **Text** and then `Minutes per loan` to **Text** too. The two numbers appear together.
2. Drag `Date` to **Filters**. Choose **Range of Dates** and click **Next**.
3. Click each date to open the calendar. Choose the start and the end and click **OK**.
4. To change the period later, click the small arrow on `Date`, under **Filters**, and choose **Edit Filter**.

> **Watch the order.** Depending on your computer's settings, the program may show the **month before the day** or the other way around. When in doubt, choose from the calendar. And check that **both** days, the first and the last, were included.

**Practice 5.** How many loans were there from January 5 to January 31?

<details>
<summary>Show answer</summary>

384.
</details>

➡️ **Back to the case:** do **Missions 7 and 8**.

## What you learned, in both tools

| Idea | In Power BI | In Tableau |
|---|---|---|
| Link tables | Drag in **Model view** | Drag on the data source page |
| A calculation with a name | **Measure** | **Calculated field** |
| Count | `COUNTROWS(loans)` | `COUNT([Loan])` |
| Add up | `SUM(loans[minutes])` | `SUM([Minutes])` |
| Divide | `DIVIDE(a, b)` | `a / b` |
| Use another calculation | `[Total loans]` | `[Total loans]` |

## Before you open the solution

- all three lines start from the loans table;
- you can say why the total and the ratio tell different stories;
- you checked the filters before trusting a number;
- you wrote your advice **before** opening the envelope.

All good? Write your conclusion using the template in the [guide](README.md) and open the annotated solution.
