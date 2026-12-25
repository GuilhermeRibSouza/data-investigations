# The Case 16 dashboard

> Do Missions 1 to 7 first, in the [lesson](lesson.ipynb). These steps only show how to build the page.

The last cell of the lesson creates the file `dashboard.csv`. It has one row per minute, from 13:00 to 17:00 on April 8, and these columns:

| Column | What it contains |
|---|---|
| `moment` | The day and the time |
| `gate`, `greenhouse`, `henhouse` and `porch` | The light in each place, as a **percentage** of that place's highest value in the afternoon |

**Why a percentage?** The gate gets four times more light than the porch. In lux, the porch line would be squashed at the bottom. As percentages, the four can be compared.

**To download the file in Colab:** click the folder icon on the left. Hover over `dashboard.csv`, click the three dots and choose **Download**. On your computer, it is in the lesson's folder.

## In Power BI

1. In **Get data > Text/CSV**, open `dashboard.csv`. If the *Connect to data source* window appears, click **Next**. Then click **Load**.
2. Create a **Line chart**.
3. Drag `moment` to the **X-axis**. In its small arrow, choose `moment` instead of **Date Hierarchy**.
4. Drag the four place columns to the **Y-axis**, one by one. Check that all four went in.
5. The names show up as `Sum of henhouse`. Double-click each one, in the **Y-axis**, and type just the name of the place.
6. Name the axes: with the chart selected, open **Format your visual > Visual** and, in **X-axis** and **Y-axis**, look for **Title**. Close by, in **Values**, you can make the letters bigger.
7. For the page title, use **Insert > Text box**.
8. Save with **File > Save as** and **check the folder**: the program may suggest the one from the previous case.

## In Tableau

1. In **Connect > Text file**, open `dashboard.csv`. Go to a worksheet.
2. Drag `Moment` to **Columns**. In its small arrow, choose **Exact Date**.
3. Drag **Measure Values** to **Rows** and **Measure Names** to **Color**. Between one step and the other, the chart looks like a comb. That's normal.
4. On the **Measure Values** card, keep only the four place columns. Drag the row count, `CNT(dashboard.csv)`, out of it.
5. Name the axes: right-click them and choose **Edit Axis**. To make the letters bigger, use **Format**, in the same menu. If the times come out uneven, such as 1:07, go to **Edit Axis > Tick Marks** and fix the interval at 1 hour.
6. Create a **Dashboard**, with the size set to **Automatic**, and drag the worksheet into it. Use **Text** for the title. If the box takes up half the page, pull its edge until the chart grows back.

> **In Tableau Public, don't use Ctrl+S:** it publishes to the internet. Save with **File > Save As**, and **check two things**: the folder, which may be the one from the previous case, and the type, which has to be `.twbx`, not `.twb`.

> **Times in another format:** the axis may show `3:00 PM` instead of `15:00`. It's the same time.

## What to write on the page

Ellen will open this on the office computer, between one chore and the next. Use big letters and short texts. The page needs four things:

1. **A title with the answer**, not with the topic.
2. **The chart**, with the axes named.
3. **One sentence about Wes.**
4. **The source of what came from outside:** the name of the website and what it says. Your data doesn't contain that information, and Ellen needs to be able to check it.

➡️ Finished? Go back to the [case guide](README.md), write your conclusion and only then open the [solution](solution.md).
