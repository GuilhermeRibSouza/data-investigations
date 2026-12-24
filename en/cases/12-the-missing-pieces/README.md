# Case 12: The missing pieces

**Level:** beginner in Power BI or Tableau · **Tool:** Power BI or Tableau

**You will practice:** relationships between tables, DAX measures (in Power BI), calculated fields (in Tableau) and ratios

**Before this case:** you need to know how to import a table, make bar charts, filter and build a heat map. If you don't yet, start with [Case 11](../11-the-grape-popsicles/README.md).

## The story

Monday, March 29, 2027. Café Dado & Prosa, in Brazil, lends board games to anyone who sits at its tables. (*Dado* means both "die" and "data", and *prosa* is a friendly chat.) The games are the joy of the house, except when it is time to put the boxes away: a pawn vanishes here, a little house there. In twelve weeks, **98 pieces** went missing.

Dalva, the owner, added up the losses by server on a napkin. **Theo** won by a mile, with almost twice as many as second place. As far as she is concerned, he doesn't check the boxes. Starting tomorrow, Theo will only serve coffee, and the other three will handle the games.

Theo was sad, but he didn't argue. He only asked whether anyone had done the math properly.

**Your task:** find out where the pieces go and say whether Theo is to blame.

## What is new

In Case 11, everything fit in a single table. Here, there are four. The loans table says that game `G04` went to table `T6`, but not which game that is or where the table stands. Those answers are in other tables, and you are going to **link them**.

You will also create your own calculations, which the tools recalculate by themselves in every chart.

## Getting started

1. Download the four `.csv` files to one folder. Keep [envelope.txt](envelope.txt) in **another one**, so you don't import it by accident.
2. Choose your tool: Power BI Desktop or Tableau. If you haven't installed it yet, see how in [Case 11](../11-the-grape-popsicles/README.md).
3. Open the [lesson](lesson.md) and start from Step 0.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. And keep `envelope.txt` closed until the last mission.

## The data

The records run from January 5 to March 28, 2027. The café is closed on Mondays.

**[loans.csv](loans.csv)**, with 1,210 rows. Each row is one game lent:

| Column | What it contains |
|---|---|
| `loan` | The loan code, such as `L0001` |
| `date` | The day |
| `game` | The game code |
| `table` | The table code |
| `server` | The code of the person who handed out and took back the box |
| `people` | How many people played |
| `minutes` | How long the box stayed at the table |
| `missing_pieces` | How many pieces were missing on return. `0` means it came back complete |

**The other three** explain the codes:

| File | Rows | Columns |
|---|---|---|
| [games.csv](games.csv) | 12 | `game_code`, `game_name`, `piece_size` (`small`, `medium` or `large`) |
| [tables.csv](tables.csv) | 6 | `table_code`, `table_name`, `position` (where it stands), `seats` |
| [servers.csv](servers.csv) | 4 | `server_code`, `server_name`, `shift` |

How the café works:

- **Each box** is checked twice, when it goes out and when it comes back. If a piece is missing, the café replaces it before the next loan.
- **The game** always stays at the same table, from the beginning to the end of the loan.
- **The record** shows who served the table, but not who lost the piece.

What people said:

- **Dalva, the owner:** "I added everything up by server, and it was Theo. I didn't even follow February closely: Bispo, our cat, hurt his paw and stayed home with me from the 15th to the 28th."
- **Theo:** "I work afternoons and evenings, almost every day. I check every box."
- **Marisa:** "Lots of people ask for the sofa table. It's the coziest one in the café."
- **Igor:** "I sweep the whole room in the late afternoon, and I almost never find a piece."
- **Lúcia:** "Pieces go missing in the evening just as much as in the afternoon. I've lost some too, you know?"
- **Bispo, the cat**, lying on the sofa: "Meow."

## The missions

The [lesson](lesson.md) teaches each feature before you need it. Try the mission before opening the hint.

### Mission 1: link the tables

Link the three code tables to the loans table. Then check: how many loans were there? How many pieces went missing in all?

<details>
<summary>Hint</summary>

See "To see a total", in Step 2 of the lesson. Count the loans and add up `missing_pieces`. If the total isn't 98, check whether a filter is on.
</details>

### Mission 2: redo Dalva's sum

Make a bar chart with the **total** missing pieces by `server_name`. Did Dalva add it up right? What does that sum fail to take into account?

<details>
<summary>Hint</summary>

Make another chart next to it, with the number of **loans** for each server.
</details>

### Mission 3: a fairer calculation

Create a measure (or calculated field) with the **missing pieces per 100 loans** and redo the chart by server. What changed? Is Theo worse than the others?

<details>
<summary>Hint 1</summary>

It is the same idea as minutes per loan, from Step 4 of the lesson. Replace the minutes with the pieces and multiply by 100.
</details>

<details>
<summary>Hint 2</summary>

- **Power BI:** `Pieces per 100 = 100 * DIVIDE(SUM(loans[missing_pieces]), [Total loans])`
- **Tableau:** `100 * SUM([Missing Pieces]) / COUNT([Loan])`
</details>

### Mission 4: which games?

If it isn't **who**, maybe it is **what**. Use your measure by `game_name` and by `piece_size`. What do the games with the most losses have in common?

<details>
<summary>Hint</summary>

First, a chart by game, from the largest bar to the smallest. Then another by piece size.
</details>

### Mission 5: in which place?

Now, **where**. Use the measure by `position`. Does one table stand out?

<details>
<summary>Hint</summary>

The `position` column is in the `tables` table. The chart only works if that table is linked to the loans one.
</details>

### Mission 6: the two clues together

Make a heat map of the measure, with `position` in the rows and `piece_size` in the columns. Do small pieces go missing at every table? Does the table you found lose pieces of every size?

<details>
<summary>Hint</summary>

It is the map from Step 5 of the lesson, with your measure instead of the minutes. In Power BI, the color disappears when you change the measure: redo the conditional formatting. Look for the dark squares and, above all, the light ones.
</details>

### Mission 7: what about when he wasn't there?

You already know where and with which games. Someone usually stays in that spot, but was away for a while. Who? Compare the period when that character **wasn't** at the café with the rest.

How many loans of small-piece games were there at that table during the absence? And how many pieces went missing?

<details>
<summary>Hint 1</summary>

Reread what Dalva said about February.
</details>

<details>
<summary>Hint 2</summary>

Keep only the table and the size you found: in Power BI, under **Filters on this page**; in Tableau, under **Filters**, as in Case 11. Then use a date filter, from February 15 to 28, and look at two numbers: loans and missing pieces.
</details>

### Mission 8: the advice and the envelope

Before opening the envelope, write some advice for Dalva: **where** she should look, and how many pieces you expect her to find from **each game**.

Only then open [envelope.txt](envelope.txt) and compare. What matched? What didn't, and why?

<details>
<summary>Hint</summary>

Use the total pieces, not the ratio. Filter the table and the size, and split by game.
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
Where the pieces go:
The two clues that, together, solved the case:
What I would tell Dalva about Theo, with numbers:
Why her sum was misleading:
What the data does not show:
My confidence (low, medium or high) and why:
What the café should do:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, café and data are fictional.
