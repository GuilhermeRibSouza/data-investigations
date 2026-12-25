# Case 18: The sheets that smelled of smoke

**Level:** intermediate, in the three-tool stage · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** bringing in an official measurement from outside, joining it to your data and asking what it really measures

**Before this case:** solve Cases [16](../16-the-rooster-that-crowed-at-three/README.md) and [17](../17-the-coxinhas-nobody-ordered/README.md). They teach you to do research outside the data and to choose which source to trust.

> **What is real and what isn't:** this case is fictional. The laundry, the people and the complaints were made up. But the **place exists**, and the dates are real. The measurement you will download is real too.

## The story

August 2023, in Queens, New York. **Marge Doyle**'s laundry has a rooftop full of clotheslines and a sign on the door: "Drying in the sun since 2001". That summer, the pride turned into a headache. Customers opened the package at home and called: *"The sheets smell of smoke."*

Marge gave everyone their money back: **3,195 dollars**. And she knows who should get the bill. On the rooftop next door lives **Otis Bell**, who loves a barbecue.

Otis admits he lit the charcoal once, on his granddaughter's birthday. But the whole summer? The two used to be friends. Now they only talk through notes.

**Your task:** as a mediator, find out where the smell came from and say how much Otis owes.

## What's new

So far, you have **read** what the sources said. This time, you will **download the numbers** from one of them and join them to yours, day by day.

And be prepared: finding a good explanation is only the beginning.

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/18-the-sheets-that-smelled-of-smoke/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the files. If it shows `All set!`, you can start.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. The files `owners-reply.md` and `official-measurement.csv` are for **Mission 6**. Before that, they spoil the surprise.

## The data

The database [case18.db](case18.db) has the laundry that dried on the rooftop from June 1 to July 8, 2023.

| Table | What it contains |
|---|---|
| `orders` | 2,342 rows: `order_number`, `day` the laundry **dried**, `line` (`north` or `south`), `pieces` and `amount`, in dollars |
| `complaints` | 253 rows: `complaint` (its number), `day` the customer **complained**, `order_number`, `reason` and `refund`, in dollars |
| `log` | 8 rows: `day` and `entry`. What Marge wrote down in her notebook |
| `statements` | 3 rows: `person`, `role` and `statement` |

How the laundry works:

- **The lines** are outdoors. The laundry goes up in the morning and is taken in close to midnight, at the end of the last shift.
- **The north line** is right next to Otis's rooftop. **The south line** is on the other side, some 30 meters away.
- **The customer** gets the laundry in a closed package. Anyone who complains gets back the amount of the order.
- **The shop** opens every day, including holidays.

## The missions

The [lesson](lesson.ipynb) teaches each feature before you need it. Set aside seven to eight hours, preferably over two days. A good time for a **break** is after Mission 4, before you leave the data.

> **Do you already suspect the answer?** Write down your guess and what would make you change your mind. Compare them at the end.

### Mission 1: the size of the problem

With SQL, count the complaints for each `reason` and add up the refunds. Then, only for the smoke smell, see how many days went by between the drying and the complaint. What does that say about using the day of the **complaint** to find who is to blame?

<details>
<summary>Hint</summary>

The two dates are in different tables: link them by `order_number`. The difference in days is in Stage 1.
</details>

### Mission 2: which days were bad?

With SQL, calculate, for each **drying** day, the percentage of orders that came back smelling of smoke. Include the days with no complaints at all. Also compare the number of orders on each day. Why is the percentage better than the count?

<details>
<summary>Hint 1</summary>

To avoid losing the days without complaints, use `LEFT JOIN`, as in Stage 2.
</details>

<details>
<summary>Hint 2</summary>

The condition on the reason goes in the `ON`, not in the `WHERE`. If any day had far fewer orders than the others, look for the reason in the `log`.
</details>

### Mission 3: the groups

With Python, draw the percentage for each day. How much is normal for this laundry? List the days outside the normal range and put neighboring ones together in **groups**. How many groups are there?

<details>
<summary>Hint</summary>

Use the other reasons for complaints as a yardstick: in Stage 3, they never go over 10%.
</details>

### Mission 4: north and south

On the days outside the normal range, compare the two lines. On which days did the smell hit both sides? On which one did it hit only one? What do the `log` and the `statements` say about that day?

<details>
<summary>Hint</summary>

A `pivot_table` with the days in the rows and the lines in the columns. Remember who lives next to the north line.
</details>

### Mission 5: the biggest group

Choose the group with the highest percentages and research what happened in New York on those days. Confirm it in **two sources**. Does the cause match what you saw on the two lines?

<details>
<summary>Hint 1</summary>

Place, days and what was strange. A laundry isn't news, but whatever covered the whole city may be.
</details>

<details>
<summary>Hint 2</summary>

Search for `New York June 7 2023` and look at the photos.
</details>

### Mission 6: Marge's reply

You told her what you found out. Now open [Marge's reply](owners-reply.md). She has a calculation and two arguments. Check the calculation and test the arguments with your data. Then download the **official measurement** for Queens, as in Stage 6, and join it to your percentages. What matches, and what doesn't?

<details>
<summary>Hint 1</summary>

Marge used one of the two dates from Mission 1. Which one?
</details>

<details>
<summary>Hint 2</summary>

Save the measurement in the database, as in Stage 6. Then add another `LEFT JOIN` to your Mission 2 query, linking the dates.
</details>

<details>
<summary>Hint 3</summary>

Look only at the days outside the normal range, with the index next to them. On any of them, was the city's air ordinary?
</details>

### Mission 7: a cause for each group

Give a cause to each day outside the normal range. For the ones that still have no explanation, do more research, with the date. Also check the `Defining Parameter` of each one: does it change any cause? Then add up the refunds by cause: how much does Otis owe?

<details>
<summary>Hint 1</summary>

The index only shows the **worst** pollutant of the day. The others may be high too. If a day has a different parameter, look for the state's official notice: `New York air quality health advisory`, with the date.
</details>

<details>
<summary>Hint 2</summary>

Two days with the same index may have different causes. Ask yourself what day of the year that is.
</details>

<details>
<summary>Hint 3</summary>

A few scattered complaints are left over, one or two a day. Without proof, nobody is to blame for them. Create a category for them.
</details>

### Mission 8: tell them both

Make a page in Power BI or Tableau that Marge and Otis can read together, with **two charts**: one puts the smell and the measurement together, day by day, and the other splits the bill by cause. Follow the [dashboard steps](dashboard.md).

<details>
<summary>Hint</summary>

The page has to be fair to both. Show where Marge is right and where she isn't.
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
How many smoke complaints there were, and how much they cost:
What is normal at this laundry:
The groups of days outside the normal range:
The cause of each group, and the source or the proof:
What matches the official measurement, and what doesn't:
My answer to Marge:
How much Otis owes:
What is left without an explanation:
What the official measurement proves, and what it doesn't prove:
My confidence (low, medium or high) in each cause:
```

Finished? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The laundry, the people and the complaints are fictional. Queens is a real place, and nothing here describes residents or businesses there.
