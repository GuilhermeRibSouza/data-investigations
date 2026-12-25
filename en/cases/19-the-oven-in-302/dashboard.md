# The dashboard for Case 19

> **Only read this after Mission 7.** This file tells the answer to Mission 5. It only shows how to put the page together, with what you found in the [lesson](lesson.ipynb).

The last cell of the lesson creates two files, with what you filled in during Missions 5 and 6:

| File | What it contains |
|---|---|
| `dashboard_minutes.csv` | One row every five minutes: `minute`, counted from the start of each match, one consumption column for each day in your `moments` dictionary, and the `comparison` column, with the average of the other matches |
| `dashboard_situations.csv` | One row for each situation in your comparison: `situation`, `occasions` and `outages` |

**Why count the minutes, and not the hours?** The matches kicked off at different times. Lined up by the minute, the jumps sit on top of each other.

**To download the files from Colab:** click the folder icon on the left. Hover over each file, click the three dots and choose **Download**. On your computer, they are in the lesson's folder.

## In Power BI

1. In **Get data > Text/CSV**, open `dashboard_minutes.csv`. If the *Connect to data source* window shows up first, give the file in *File path* and click **Next**. Then click **Load**. Repeat with `dashboard_situations.csv`. The two are not linked.
2. **First chart:** create a **Line chart**. Drag `minute` to the **X-axis**. If it shows up as a sum, open its little arrow and choose **Don't summarize**. Drag the columns of the days and `comparison` to the **Y-axis**.
3. In the **Y-axis**, double-click each name and write a clearer one, such as `Serbia, Nov 24`.
4. **The colors:** with the chart selected, open **Format your visual > Visual > Lines**. In **Series**, choose **one line at a time** and, further down, open the **Color** group. Use different shades of red for the days when the power went out, blue for the day when it didn't, and gray for `comparison`. Still in **Lines**, change the **Interpolation type** to **Linear**.
5. **The 60 kW limit:** open **Analytics**, with the magnifying glass icon, next to **Format your visual**. In **Y-Axis Constant Line**, add a line and type `60` in **Value**. It starts out light and half transparent: in **Line**, choose a dark color and lower the **Transparency**.
6. **Second chart:** click an empty part of the page and create a **Clustered bar chart**, with `situation` on the **Y-axis** and, on the **X-axis**, `occasions` and `outages`. Turn on the **Data labels**.
7. Name the axes in **Format your visual > Visual**, under the **Title** of each axis, which may be turned off. It starts with the column names: write yours in **Title text**. In **Values**, you make the letters bigger. The chart's title is in **Format your visual > General > Title**.
8. For the page title and the sentences, use **Insert > Text box**. If the box appears on top of a chart, drag it by the border. If you can't, use **General > Properties** and change the **Size** and the **Position**.
9. Save with **File > Save as**. If the *Save a copy* screen shows up, click **Browse this device**. **Check the folder**: the program may suggest the one from the previous case.

## In Tableau

1. In **Connect > Text file**, open `dashboard_minutes.csv`. The window may start in the folder of the previous case: check it. For `dashboard_situations.csv`, use **Data > New Data Source**. Don't link one to the other.
2. **First chart:** in a worksheet, choose the `dashboard_minutes` source at the top left. The program usually opens with the other one. Drag `Minute` to **Columns**. It comes in as a sum: in its little arrow, choose **Dimension** and check that **Continuous** is selected.
3. Drag **Measure Values** to **Rows** and **Measure Names** to **Color**. If the chart looks like a comb, this second step is missing.
4. In the **Measure Values** card, leave only the columns of the days and `Comparison`. Take out the row count, `CNT(dashboard_minutes.csv)`, and the sum of `Minute`, if it shows up: drag each one to the list of fields on the left. Dropping it on the chart doesn't work. To give the lines clearer names, click the field, in the list on the left, and press **F2**.
5. **The colors:** click **Color > Edit Colors**. Use different shades of red for the days when the power went out, blue for the day when it didn't, and gray for `Comparison`. The color list has few reds: double-click an item to choose the shade.
6. **The 60 kW limit:** in the **Analytics** tab, on the left, drag **Constant Line** to the chart and drop it on **Measure Values**. Type `60`. If you need to change it, right-click it and choose **Edit**. If the menu doesn't open, click the axis and use **Edit Reference Line**.
7. **Second chart:** create another worksheet and choose the `dashboard_situations` source. Drag `Situation` to **Rows**. Then drag `Occasions` and `Outages` to **Columns**: you get two charts, side by side. To see the numbers, click **Show Mark Labels**, the button with a **T**. If the bars come out small, change **Standard**, in the bar at the top, to **Entire View**.
8. The two axes need the **same scale**, or a small bar will look big. Right-click each one, choose **Edit Axis** and select **Custom**, which some versions call **Fixed**. Use the same start, `0`, and the same end. That is also where you change the axis name. The window has no OK button: close it with the **X**.
9. To make all the letters bigger at once, use **Format > Font**, in the top menu, and change the **Worksheet** option. To change a chart's title, double-click it. If the names of the situations are cut off, drag the line that separates them from the bars. In the dashboard, drag the border of the legend too.
10. Create a **Dashboard** and bring the two worksheets into it. In **Size**, open the list and choose **Automatic**. Use **Text** for the title and the sentences. If the box takes up half the page, click it first and only then drag the border.

> **In Tableau Public, don't use Ctrl+S:** it publishes to the internet. Save with **File > Save As**, and **check two things**: the folder, which may be the one from the previous case, and the type, which has to be `.twbx`, not `.twb`. Watch out for the option next to it too, *Save to Tableau Public As*: it publishes.

> **The lines that drop to zero** are not a mistake: that is the building in the dark. Say so on the page.

## What to write on the page

The residents will see this on the wall of the party room, in a meeting where everyone talks at the same time. Use big letters and short texts. The page needs five things:

1. **A title with the verdict**, not with the subject.
2. **The chart of the minutes**, with the 60 kW limit marked.
3. **The comparison chart**, with a sentence that answers Seu Valter's calculation.
4. **A recommendation** with a number.
5. **The outside source:** who measured the same effect in the country.

➡️ Finished? Go back to the [case guide](README.md), write your conclusion and only then open the [solution](solution.md).
