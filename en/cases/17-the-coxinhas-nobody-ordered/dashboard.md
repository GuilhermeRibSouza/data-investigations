# The Case 17 dashboard

> Do Missions 1 to 7 first, in the [lesson](lesson.ipynb). These steps only show how to build the page.

The last cell of the lesson creates two files, because the page has two charts:

| File | What it contains |
|---|---|
| `dashboard_times.csv` | One row every 20 minutes: `moment` and the message orders on each Monday (`sep_13`, `sep_20`, `sep_27` and `oct_04`) |
| `dashboard_channels.csv` | One row per channel: `channel` and `difference`, in coxinhas, between October 4 and an ordinary Monday |

**Why the three ordinary Mondays, and not just the average?** That way, Dona Cotinha sees how much normal days vary and can compare them with October 4.

**To download the files in Colab:** click the folder icon on the left. Hover over each file, click the three dots and choose **Download**. On your computer, they are in the lesson's folder.

## In Power BI

1. In **Get data > Text/CSV**, open `dashboard_times.csv`. If the *Connect to data source* window appears first, give the file in *File path* and click **Next**. Then click **Load**. Repeat with `dashboard_channels.csv`.
2. **First chart:** create a **Line chart**. Drag `moment` to the **X-axis** and, in its small arrow, choose `moment` instead of **Date Hierarchy**. Drag the four Mondays to the **Y-axis**.
3. In the **Y-axis**, double-click each name and type a clearer one, such as `October 4`.
4. **The colors:** with the chart selected, open **Format your visual > Visual > Lines**. In **Series**, choose **one line at a time**. While it is set to **All**, the color stays grayed out. Leave the ordinary Mondays in gray and October 4 in a strong color. In the same place, change the **Interpolation type** from **Smooth** to **Linear**, because the curve disguises the drop.
5. **The time of the outage:** the line that marks the time needs a measure, because its field only accepts the date. There are two steps:
   - In **New measure**, type `Outage time = DATE(2021, 10, 4) + TIME(0, 0, 0)`. In `TIME`, replace the zeros with the hour, the minutes and the seconds you found in Mission 6.
   - Select the chart and open **Analytics**, which has a magnifying glass icon, next to **Format your visual**. In **X-Axis Constant Line**, add a line. Click the **fx** button, next to **Value**, and choose the `Outage time` measure.
6. **Second chart:** click an empty part of the page and create a **Clustered bar chart**, with `channel` on the **Y-axis** and `difference` on the **X-axis**. Turn on **Data labels**.
7. Name the axes in **Format your visual > Visual**, in the **Title** of each axis, which is off by default. In **Values**, you can make the letters bigger. To change the chart's title, use **Format your visual > General > Title**.
8. For the page title and the sentences, use **Insert > Text box**. If the box appears on top of a chart, drag it by its edge.
9. Save with **File > Save as** and **check the folder**: the program may suggest the one from the previous case.

## In Tableau

1. In **Connect > Text file**, open `dashboard_times.csv`. For the second file, use **Data > New Data Source**. Don't link one to the other.
2. **First chart:** in a worksheet, choose the `dashboard_times` source, at the top left. The program usually opens with the other one. Drag `Moment` to **Columns**. In its small arrow, choose **Exact Date**.
3. Drag **Measure Values** to **Rows** and **Measure Names** to **Color**. Between one step and the other, the chart looks like a comb. That's normal.
4. On the **Measure Values** card, keep only the four Mondays. Drag the row count, `CNT(dashboard_times.csv)`, out of it.
5. **The colors:** click **Color > Edit Colors**. Leave the ordinary Mondays in gray and October 4 in a strong color.
6. **The time of the outage:** in the **Analytics** tab, on the left, drag **Constant Line** onto the chart and drop it on `Moment`. It appears at the start of the day. Right-click it and choose **Edit**. In the date field, **don't type everything at once**, because it rewrites itself with each key. Double-click each part, first the hour, then the minutes and the `AM/PM`, if there is one, and replace them one at a time with the time you found in Mission 6.
7. **Second chart:** create another worksheet and choose the `dashboard_channels` source, at the top left. Drag `Channel` to **Rows** and `Difference` to **Columns**. To see the numbers, click **Show Mark Labels**, the button with a **T**. If the bars come out small, change **Standard**, in the top bar, to **Entire View**.
8. Name the axes: right-click them and choose **Edit Axis**. To make all the letters bigger at once, use **Format > Font**, in the top menu, and change the **Worksheet** option.
9. Create a **Dashboard**, with the size set to **Automatic**, and drag both worksheets into it. Use **Text** for the title and the sentences. If the box takes up half the page, pull its edge.

> **In Tableau Public, don't use Ctrl+S:** it publishes to the internet. Save with **File > Save As**, and **check two things**: the folder, which may be the one from the previous case, and the type, which has to be `.twbx`, not `.twb`. Watch out for the option next to it too, *Save to Tableau Public As*: it publishes.

> **The constant line didn't work?** Write the time of the outage in the chart's title. The page still does its job.

> **Times in another format:** the axis may show `1:00 PM` instead of `13:00`. It's the same time.

## What to write on the page

Dona Cotinha will open this on the shop's computer. Use big letters and short texts. The page needs five things:

1. **A title with the answer**, not with the topic.
2. **The chart of the times**, with the outage marked.
3. **The chart of the channels**, with a sentence about how much was lost.
4. **One sentence about Nina** and the bonus.
5. **The source of the time:** who measured it, what they measured and the conversion to Brasília time.

➡️ Finished? Go back to the [case guide](README.md), write your conclusion and only then open the [solution](solution.md).
