# Case 13: The socks without a pair

**Level:** intermediate in Power BI or Tableau · **Tool:** Power BI or Tableau

**You will practice:** date tables, calculations with conditions (`CALCULATE`, in Power BI, and `IF`, in Tableau), comparisons with the previous year and ratios between two tables

**Before this case:** you need to know how to link tables and create a measure or a calculated field. If you don't yet, start with [Case 12](../12-the-missing-pieces/README.md).

## The story

Monday, March 1, 2027. In Pine Harbor, a small town in Minnesota, in the United States, winter is long and the Blue Bubble laundromat is always full. Any sock that turns up without its pair goes into a basket on the counter. The owner almost always comes back, finds it and signs the notebook.

But this winter, many socks have vanished from the basket without any signature at all.

Gus, the owner, did the math: in January and February, **138 socks** went missing. In September and October, it had been 50. **Almost triple.** And what changed in between? Caleb, the new attendant, arrived on January 4. Gus wants to let him go on Friday.

Caleb swears he only folds towels. And he asked for someone to look at the whole notebook, not just the piece Gus looked at.

**Your task:** find out where the socks go and say whether Caleb is to blame.

## What is new

In Case 12, one table stored the events. Here there are **two**: one for the washes and one for the socks. They have no code in common. What they have in common is the **day**, which is why this case comes with a calendar.

You will also compare one period with another, and find out that not every comparison is fair.

## Getting started

1. Download the three `.csv` files to one folder. Keep [program.txt](program.txt) in **another one**, unopened.
2. Open the [lesson](lesson.md) and start from Step 0. It has step-by-step instructions for Power BI and Tableau.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. And keep `program.txt` closed until the last mission.

## The data

The records run from September 1, 2025 to February 28, 2027.

**[days.csv](days.csv)**, the calendar, with 546 rows. Each row is one day, even if the laundromat didn't open:

| Column | What it contains |
|---|---|
| `date` | The day |
| `year_month` | The year and month, such as `2026_11` |
| `month` | Just the month, such as `11_Nov` |
| `period` | `2025_26` runs from September 2025 to August 2026. `2026_27` starts in September 2026 |
| `weekday` | The day of the week. The number in front, as in `1 Mon`, keeps them in order |
| `season` | The season in Minnesota, where winter runs from December to February |
| `event` | What the town had going on that day, or `none` |
| `attendant` | Who worked at the counter |

**[washes.csv](washes.csv)**, with 2,338 rows. Each row is one machine on one day:

| Column | What it contains |
|---|---|
| `wash_date` | The day |
| `machine` | From `W1` to `W5` |
| `quantity` | How many washes the machine did |

**[socks.csv](socks.csv)**, with 598 rows. Each row is one sock that vanished from the basket:

| Column | What it contains |
|---|---|
| `sock` | The sock's code, such as `S0001` |
| `missing_date` | The day it went missing |
| `color` | The color or pattern |
| `type` | `neutral` (white, black or gray) or `colorful` (the others) |

How the laundromat works:

- **The basket** sits on the counter, within everyone's reach, with a sign: *"No match? Take it home!"*
- **The notebook** is checked every night. A sock that left the basket without a signature goes into `socks.csv`.
- **People who forget** to sign have always existed. A few socks a month are normal.
- **The laundromat** only closes on Thanksgiving, Christmas and New Year's Day.

What people said:

- **Gus, the owner:** "I compared before and after Caleb. Almost triple. What more do you want?"
- **Caleb, attendant from Monday to Thursday:** "I fold towels. I don't even like socks, I wear flip-flops."
- **Rosa, attendant from Friday to Sunday:** "In the cold, everybody wears more socks. It's like that every year."
- **Dennis, who retired on December 31:** "I spent 20 years at that counter. Toward the end of the year, the basket was looking emptier, but I thought I was imagining it."
- **Opal, customer:** "I wash the library's curtains here. Such nice people!"
- **The mail carrier:** "On January 21, it snowed so much that almost everything in town closed. The Blue Bubble opened. Caleb walked there."

## The missions

The [lesson](lesson.md) teaches each feature before you need it. The hints point the way, but they don't give you the finished formula.

### Mission 1: one calendar for two tables

Link the washes and the socks to the calendar. How many washes were there in all? How many socks went missing?

<details>
<summary>Hint</summary>

Create a calculation for each total. The washes are **added up**, because each row has a quantity. The socks are **counted**, because each row is one sock.
</details>

### Mission 2: Gus's sum

Make a chart of the missing socks by `year_month`. Did Gus add it up right? When you look at all 18 months at once, what shows up that he didn't see?

<details>
<summary>Hint</summary>

Look for the previous winter, when Caleb didn't even work there.
</details>

### Mission 3: winter with winter

Compare January and February 2027 with **the same months** of 2026. How big was the increase, as a percentage? Is it larger or smaller than Gus's sum made it seem?

<details>
<summary>Hint</summary>

It is Step 3 of the lesson, with the socks instead of the washes. Filter the two months to see their combined total. Remember: socks are counted, not added up.
</details>

### Mission 4: was there more laundry?

Part of the increase may come from more business. Create the calculation for **missing socks per 100 washes** and compare the two winters again. Did the increase disappear, or did it just shrink?

<details>
<summary>Hint</summary>

The calculation uses both tables: divide the socks by the washes and multiply by 100. The calendar is what makes that possible. Show two decimal places.
</details>

### Mission 5: when did it start?

Compare the two periods month by month, with your calculation per 100 washes. Until which month do they move together? In which month do they separate? Who was at the counter, from Monday to Thursday, in that month?

<details>
<summary>Hint</summary>

Use the `month` column on the axis and split the colors by `period`. You can only compare the months that exist in both.
</details>

### Mission 6: which day and which socks?

From here on, look only at the problem months, from the one you found to February 2027. Cross `weekday` with `type`. Where is the excess?

<details>
<summary>Hint 1</summary>

Make a heat map with the number of socks.
</details>

<details>
<summary>Hint 2</summary>

Make the same map for the same months of the previous period. Compare the numbers: did anything already stand out?
</details>

### Mission 7: what happens on that day?

Look only at the day of the week and the type of sock you found. Now split by `event`. What happens on days that are **the same, but without the event**? And when the event moved to another day, did the disappearances move with it?

With that, answer this too: was Caleb at the counter every time?

<details>
<summary>Hint 1</summary>

Count the days, not just the socks. Create a calculation just for the type of sock you found, instead of filtering: Step 5 of the lesson explains why.
</details>

<details>
<summary>Hint 2</summary>

Then remove the weekday filter and keep only the event. Look at the dates, one by one. Does any of them break the pattern?
</details>

### Mission 8: how many were there?

Before opening the program, make an estimate: on the days of the event, how many colorful socks went missing **beyond the normal number**? Write down the number, who you think it was and why.

Only then open [program.txt](program.txt) and compare.

<details>
<summary>Hint</summary>

First, find out what is normal: how many colorful socks go missing per day, on average, on days when the laundromat was open and the event didn't happen? Then multiply by the number of days with the event and subtract.
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
Where the socks went:
Gus's comparison, and what is wrong with it:
The comparison I used instead, with numbers:
What I would tell Gus about Caleb:
The two weeks or days that convinced me most:
What the data does not show:
My confidence (low, medium or high) and why:
What the laundromat should do:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, town, laundromat and data are fictional.
