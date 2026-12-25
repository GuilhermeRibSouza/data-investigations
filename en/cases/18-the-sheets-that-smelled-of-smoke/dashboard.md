# The Case 18 dashboard

> Do Missions 1 to 7 first, in the [lesson](lesson.ipynb). These steps only show how to build the page.

The last cell of the lesson creates three files:

| File | What it contains |
|---|---|
| `dashboard_laundry.csv` | One row per day: `day` and `smell`, the percentage of orders with a smoke complaint |
| `dashboard_air.csv` | One row per day: `day` and `air_index`, the official measurement for Queens |
| `dashboard_causes.csv` | One row per cause you gave in Mission 7: `cause` and `refund`, in dollars |

The first two come from different places, and the **day** is what unites them. You will link them inside the tool.

**To download the files in Colab:** click the folder icon on the left. Hover over each file, click the three dots and choose **Download**. On your computer, they are in the lesson's folder.

## In Power BI

1. In **Get data > Text/CSV**, open `dashboard_laundry.csv`. If the *Connect to data source* window appears first, give the file in *File path* and click **Next**. Then click **Load**. Repeat with the other two.
2. **The link:** open the **Model view**, the third icon on the left. Look for a line between `dashboard_laundry` and `dashboard_air`. It may not appear by itself: in that case, drag the `day` of one to the `day` of the other. If the **New relationship** window opens, check that both `day` columns are selected and click **Save**. The `dashboard_causes` table stays on its own. Go back to the **Report view**.
3. **First chart:** create a **Line and clustered column chart**. From `dashboard_laundry`, drag `day` to the **X-axis**. If it comes in as a **Date Hierarchy**, choose `day` in its small arrow. Drag `smell` to the **Column y-axis**. From `dashboard_air`, drag `air_index` to the **Line y-axis**.
4. Double-click the name of each field and type a clearer one, such as `Orders with smell (%)` and `Official air index`.
5. **The two axes:** with the chart selected, open **Format your visual > Visual**. In **Secondary y-axis**, turn on **Values**, which may be off. Without it, both measures use the same scale, and the columns come out very short.
6. **The colors and the line:** on the same screen, in **Lines**, change the **Interpolation type** to **Linear**. Choose one color for the columns, in **Columns**, and a very different one for the line.
7. **Second chart:** click an empty part of the page and create a **Clustered bar chart**, with `cause` on the **Y-axis** and `refund` on the **X-axis**.
8. **The amounts:** turn on **Data labels**. They may come out rounded, like `0.3K`. To see the full amount, open **Data labels > Value** and, in **Display units**, choose **None**.
9. **Otis's bar:** in **Bars**, look for **Categories**, choose his cause and change only that color.
10. Name the axes in **Format your visual > Visual**, in the **Title** of each axis, which may be off. In **Values**, you can make the letters bigger. The chart's title is in **Format your visual > General > Title**.
11. For the page title and the sentences, use **Insert > Text box**. If the box appears on top of a chart, drag it by its edge.
12. Save with **File > Save as** and **check the folder**: the program may suggest the one from the previous case.

## In Tableau

1. In **Connect > Text file**, open `dashboard_laundry.csv`. The window may start in the previous case's folder: check it. On the same screen, drag `dashboard_air.csv` from the list on the left to the side of the first table. The program links the two with a line. Check that it uses the day on both sides: it shows something like `Day = Day (Dashboard Air.Csv)`.
2. For `dashboard_causes.csv`, use **Data > New Data Source**. It doesn't link to the others.
3. **First chart:** in a worksheet, choose, at the top left, the source that has the two tables, with a name like `dashboard_laundry+`. The program usually opens with the other one. Drag the laundry's `Day` to **Columns** and, in its small arrow, choose **Exact Date**.
4. Drag `Smell` to **Rows**. Then drag `Air Index` to **Rows**, to the right of the first one. Two charts appear, one above the other.
5. On the **Marks** card, there is a tab for each measure. In the one for `Smell`, change **Automatic** to **Bar**. In the one for `Air Index`, choose **Line**.
6. In the small arrow of `Air Index`, in **Rows**, choose **Dual Axis**. The two charts become one. If the bars change shape, repeat step 5. In the right axis's menu, **don't** click **Synchronize Axis**: that would make the scales equal, and the bars would come out very short.
7. **Second chart:** create another worksheet and choose the `dashboard_causes` source. Drag `Cause` to **Rows** and `Refund` to **Columns**. To see the numbers, click **Show Mark Labels**, the button with a **T**. If the bars come out small, change **Standard**, in the top bar, to **Entire View**. To highlight Otis's bar, drag `Cause` to **Color** too, click **Color > Edit Colors** and leave the others in gray.
8. Name the axes: right-click them and choose **Edit Axis**. To make all the letters bigger at once, use **Format > Font**, in the top menu, and change the **Worksheet** option. To change the chart's title, double-click it. If the name `Cause` comes out cut off at the top, right-click it and choose **Hide Field Labels for Rows**.
9. Create a **Dashboard** and drag both worksheets into it. In **Size**, open the list and choose **Automatic**. Use **Text** for the title and the sentences. If the box takes up half the page, click it and only then pull its edge. Repeated legends can go: click each one and then the **X**.

> **In Tableau Public, don't use Ctrl+S:** it publishes to the internet. Save with **File > Save As**, and **check two things**: the folder, which may be the one from the previous case, and the type, which has to be `.twbx`, not `.twb`. Watch out for the option next to it too, *Save to Tableau Public As*: it publishes.

> **Be careful with two axes.** Each measure has its own scale: one is a percentage, and the other, an index. The height of one can't be compared with the height of the other. What matters is whether they go up **on the same days**. Write that on the page.

## What to write on the page

Marge and Otis will read it together, on the laundry's computer. Use big letters and short texts. The page needs five things:

1. **A title with the answer**, not with the topic.
2. **The chart of the days**, with a sentence about the day when the smell went up and the index didn't.
3. **The chart of the bill**, with Otis's amount highlighted.
4. **One sentence for each:** where Marge is right and where Otis is.
5. **The sources:** the one for the measurement and the one for the cause of each group.

➡️ Finished? Go back to the [case guide](README.md), write your conclusion and only then open the [solution](solution.md).
