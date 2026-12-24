# Case 07: The shrinking tips

**Level:** beginner in Python · **Tool:** Python (pandas)

**You will practice:** `read_csv`, new columns, filters, `groupby`, `agg`, `isna` and `merge`

**Before this case:** you need to know variables, lists, dictionaries and functions. If you don't yet, start with [Case 06](../06-the-secret-santa/README.md).

## The story

Monday, September 28, 2026. The Blue Heron Diner, in Maple Falls, in the United States, is closed, but the office light is on.

Lívia Duarte has been waiting tables there for 20 years. Half of the staff learned the job from her, and she is the one who put pão de queijo on the Friday menu. But the partial report for September has arrived, with the checks up to the 27th. In it, her tips **fell by half**, from 19.5% to 9.5% of the subtotal. Her coworkers' tips fell much less.

Lívia thinks the customers are tired of her and talks about retiring. But she won't decide in the dark: first, she wants to see the checks, one by one. So does Walt Brennan, the manager. Every night, he sees the customers laughing with her, and he is asking for your help before she hands in her apron.

**Your task:** find out what changed in September and say whether the customers really stopped liking Lívia's service.

> **Local vocabulary:** *pão de queijo* is a small, warm cheese bread from Brazil, crisp outside and chewy inside.

> **How a check works in the United States:** menu prices usually come **without tax**, which is added at the end. The tip isn't included either. The customer decides how much to leave, usually between 15% and 20% of the subtotal, before tax. For the people who wait tables, tips are an important part of their income.

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/07-the-shrinking-tips/lesson.ipynb). It already comes with pandas. To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install pandas with `pip install pandas` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell of the lesson prepares the files. If it shows `All set!`, you can begin.

> Don't open `solution.md` or `generate_data.py` before you finish: both give away the ending.

## The data

The checks run from August 4 to September 27, 2026. The restaurant doesn't open on Mondays. Amounts are in dollars, and dates use the `YYYY-MM-DD` format.

| File | What it contains | Columns |
|---|---|---|
| [checks.csv](checks.csv) | One row per closed check | `check`, `date`, `server`, `table`, `party_size`, `subtotal`, `tax`, `service_charge`, `tip`, `payment` (`card` or `cash`) |
| [tables.csv](tables.csv) | The restaurant's tables | `table`, `room` (`front` or `back`), `seats` |
| [report.csv](report.csv) | The report that scared Lívia, in percentages | `server`, `august`, `september` |
| [statements.csv](statements.csv) | What people said | `name`, `role`, `text` |

How it works:

- **`party_size`** is the number of people at the table.
- **`subtotal`** is the total of what the party ate and drank, before tax.
- **`service_charge`** is the charge for service entered by the register system.
- **`tip`** is the amount recorded at the register. The field is blank when no amount went through the register. Zero means the customer paid by card and left no tip.
- **The report** uses only checks paid by card. For each server, it adds up the month's tips and divides them by the sum of the subtotals.

## The missions

Solve each one in the notebook, in the cell set aside for it. Try before opening the hint.

### Mission 1: get to know the files

Load the four files. How many checks are there? Read the report and the statements. Different people have different explanations for the drop: write them all down, to test later.

<details>
<summary>Hint</summary>

`pd.read_csv("file.csv")` loads a table, and `shape` tells you how many rows and columns it has.
</details>

### Mission 2: redo a check

Create two columns in `checks`: `total`, with everything the customer paid, and `percentage`, with the tip compared to the subtotal. Verify the first check by hand. Why is the total blank for some checks?

<details>
<summary>Hint</summary>

The total adds four columns. For the percentage, divide one column by the other and multiply by 100.
</details>

### Mission 3: reproduce the report

Get the same numbers as `report.csv` for September. If they don't match, read again how the report is calculated.

<details>
<summary>Hint 1</summary>

Filter the checks paid by card and then the ones from September. Since the dates use the `YYYY-MM-DD` format, you can compare them with `>= "2026-09-01"`.
</details>

<details>
<summary>Hint 2</summary>

Group by `server`, add up `subtotal` and `tip`, and only then divide. The average of the `percentage` column gives a different result.
</details>

### Mission 4: the blank tips

How many checks have no recorded tip? What do they have in common? Carol thinks Lívia's customers started paying in cash. Does the data confirm it?

<details>
<summary>Hint</summary>

`isna()` marks what is blank with `True`. The average of a column of `True` and `False` is the proportion of `True`.

To compare the months, create a `month` column with the first seven characters of the date.
</details>

### Mission 5: what changed for Lívia?

Compare August and September using only her checks: how many checks she closed, how many people per check and how much each check came to, on average. Did customers start coming less often or spending less?

<details>
<summary>Hint</summary>

Use the `month` column, created in Mission 4, with `groupby("month")` and `agg`.
</details>

### Mission 6: large and small parties

Look at the `service_charge` column: when is it greater than zero? Find out from what date and from how many people, and check whether the rule has exceptions.

Use that number of people to separate large parties from small ones. **Using only the checks paid by card**, calculate the tip percentage for each party size group, in each month.

Finally, Dana says that large parties ask for Lívia. How many large parties did each server have in each month?

<details>
<summary>Hint 1</summary>

Filter the checks with a `service_charge` greater than zero and look at the earliest date and the smallest number of people. To look for exceptions, group the September checks by `party_size` and look at the smallest and largest `service_charge` in each group.
</details>

<details>
<summary>Hint 2</summary>

A comparison such as `checks["party_size"] >= limit` is already a column of `True` and `False`. Save it in `checks` under a name, rebuild the card table and group by that column and by `month`.
</details>

<details>
<summary>Hint 3</summary>

The sum of a column of `True` and `False` counts the `True` values. Group by `month` and `server`.
</details>

### Mission 7: the room or the size?

Marcus blames the paint job in the back room. Join the checks paid by card with `tables` and calculate the percentage by month and room. Does he seem to be right? Now split by party size too. What about now?

<details>
<summary>Hint</summary>

`merge(tables, on="table")` adds the room to each check. In `groupby`, you can use three columns.
</details>

### Mission 8: redo the September numbers

Walt checked with the bank: the money from the `service_charge` column is sitting in the restaurant's account, and nobody passed it on to the staff. For him, the house rule is clear: what a customer pays for service belongs to whoever served them. Redo the report for both months with tips **and** service charges. Then calculate how much was left out for each server in September, in dollars.

This mission has no hint: you have already used everything you need.

## Your conclusion

Copy the template and answer in your own words:

```text
What changed in September:
Evidence:
Why the drop was bigger for Lívia:
Other explanations I tested, and what rules them out:
What the data does not show:
My confidence (low, medium or high) and why:
What I would tell Lívia:
What the restaurant should do now, with amounts:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, town, restaurant and data are fictional.
