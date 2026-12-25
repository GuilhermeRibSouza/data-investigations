# Preparation for Case 15: investigate and show

This case has no new commands. What changes is that nobody will tell you which chart to make. This page helps you get organized and **gives no clues about the solution**.

Keep the [case guide](README.md) open next to it.

## How to investigate without a list of missions

1. **Get to know the sources.** What is one row in each table? Who recorded it, a person or a device?
2. **Redo the number in the accusation.** If you don't reach the same total, you don't understand the sum yet.
3. **Write small questions.** "Who did it?" is too big. "Is the difference the same in every month?" is already a chart.
4. **Look for what contradicts your idea.** If the idea survives, it gets stronger.
5. **Confirm it another way.** Prefer a different source to another calculation on the same table.
6. **Read the statements last.** Form your idea from the numbers and only then compare it with what each person says.

An investigation notebook helps. **Write down the numbers before you clean the data:** they change afterward.

| Question | Chart or calculation | What I found | What it assumes | How I can check it |
|---|---|---|---|---|
| | | | | |

## How to link the tables

Before linking, check that each table opened with its column names. In `statements`, which only has text, Power BI may show `Column1`: in the editor, click **Use First Row as Headers**. In some versions, the **Text/CSV** import asks for the full path of the file, in **File path**.

The two scales form a single table, `deliveries`. Notice that two columns have different names in the two files. One way to link the rest that works:

![Drawing of the tables: deliveries in the center, linked to beekeepers, days, bottling and changes; shed linked to days](lesson-images/model.png)

- **Link `bottling` and `changes` by the `delivery` code**, not by date. Each of their rows is about one bucket.
- **`statements` doesn't link to anything.** Just read it.
- **In Power BI,** the program creates links by itself, when you load the files and **again** when you combine the scales. At the end, check the **Model view**: delete the ones that aren't in the drawing and create the ones that are missing. A dashed line is an **inactive** link, which doesn't work. Double-click it and check **Make this relationship active**.
- **Also in Power BI,** a copy of the scales from before the cleaning can get in the way of the links. It is simpler to write down the old numbers and keep only `deliveries`. In the two source tables, uncheck **Enable load**, as in Case 14.
- **In Tableau,** drag the tables to the right of the union. For the link with `beekeepers`, use a relationship calculation, as in Case 14. `Shed` goes to the right of `days`. The program only gets it right by itself when the names are the same. For the others, choose the fields: `Date` with `Day`, `Day` with `Night` and `Delivery` with `Delivery`.
- **Also in Tableau,** the union leaves an empty space where the column has another name in the other file. Combine each pair with `IFNULL`, as in Case 14.

> **To compare two tables row by row,** you don't need to copy columns from one to the other. Put the code in a table in the report and, next to it, a sum from each table. The link does the rest, and the same calculation works in any chart.

> **In Tableau, rows can disappear without warning.** In a worksheet with only text and dates, a row without a match in the other table doesn't show up. Always put a calculation in the worksheet, such as the sum of the weight, and it comes back.

> **Watch the season.** Almost every question is about 2027. Check that the `season` filter is on.

## Which feature should I use?

| I need to... | In Power BI | In Tableau | Review it in |
|---|---|---|---|
| Filter, sort and color | **Filters** and **Format** | **Filters** and **Marks** | [Case 11](../11-the-grape-popsicles/lesson.md) |
| Build a dashboard | A report page | **Dashboard** | [Case 11](../11-the-grape-popsicles/lesson.md) |
| Link tables | **Model view** | Data source page | [Case 12](../12-the-missing-pieces/lesson.md) |
| Divide one sum by another | A measure with `DIVIDE` | `SUM` divided by `SUM` | [Case 12](../12-the-missing-pieces/lesson.md) |
| Calculate only one part | `CALCULATE` | `IF` inside the calculation | [Case 13](../13-the-socks-without-a-pair/lesson.md) |
| Compare seasons or fair groups | Filters and `CALCULATE` | Filters and `IF` | [Case 13](../13-the-socks-without-a-pair/lesson.md) |
| Combine files and clean codes | Power Query Editor (**Transform data**) | **Union**, `TRIM` and `UPPER` | [Case 14](../14-the-impossible-steps/lesson.md) |
| Count each thing once | **Remove Duplicates** | `FIXED` with `MIN` | [Case 14](../14-the-impossible-steps/lesson.md) |
| See one point for each row | **Scatter chart** | One measure on each axis and the code in **Detail** | [Case 14](../14-the-impossible-steps/lesson.md) |
| Go from the summary to the details | **Drill-through** | **Filter** action | [Case 14](../14-the-impossible-steps/lesson.md) |

## How to make a dashboard for other people

The dashboard you use to **investigate** has many filters and charts. The one you use to **show** is different. Make it on a new page.

1. **Write the message first**, in one sentence. It becomes the title.
2. **Choose one chart for each part of the message.** If a chart doesn't help tell the story, take it out.
3. **Put the unit and the period** in each title. People at the back of the room won't ask.
4. **Start the bars at zero** and use only one highlight color.
5. **Say what isn't known yet**, in one line.
6. **Reread every name.** Does a person really need to appear there?

> **To show several calculations in a single bar chart:** in Power BI, drag all the measures to the same axis. In Tableau, put **Measure Names** in **Rows** and **Measure Values** in **Columns**. Then filter **Measure Names** and keep only the calculations you want.

> **Is the Tableau dashboard too small?** On the left, under **Size**, choose **Automatic**.

> **Text not getting bigger in Power BI?** In small charts, the program shrinks the text. With the chart selected, open **Format** and, in the general options, turn off **Responsive**.

> **When saving in Tableau Public, don't use Ctrl+S:** it publishes to the internet. Use **File > Save As** and choose the `.twbx` type, which includes the data.

To test it, show it to someone for one minute, take it away and ask: "What did you understand?"

## Warm-up (optional)

Three exercises with the **2026 season**, to check that your setup is right. They have nothing to do with the mystery.

**1.** How many deliveries were there in the 2026 season, and how many pounds do they add up to?

<details>
<summary>Show answer</summary>

355 deliveries and 11,478 pounds. If your number is higher, you still need to filter the season.
</details>

**2.** Which month of 2026 had the most deliveries?

<details>
<summary>Show answer</summary>

July, with 102. October has few because the deliveries ended on the 9th.
</details>

**3.** In 2026, who delivered the fullest buckets, on average? And the emptiest?

<details>
<summary>Show answer</summary>

Gordon Pike, with 48.0 pounds per bucket, and Thelma York, with 16.3. If the names don't appear, check the link with `beekeepers`.
</details>

## Before you open the solution

- [ ] you answered Harold's five questions;
- [ ] the parts of the difference, added together, give the total;
- [ ] each name has at least two independent pieces of evidence;
- [ ] you tested at least one explanation that you ended up ruling out;
- [ ] your dashboard has one page and passed the one-minute test;
- [ ] you decided what doesn't go on the big screen;
- [ ] you said what is still open.

All checked? Go back to the [case guide](README.md), write your conclusion and open the [annotated solution](solution.md).
