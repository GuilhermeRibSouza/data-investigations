# Case 09: The pie with three names

**Level:** advanced in Python · **Tool:** Python (pandas and matplotlib)

**You will practice:** `concat`, cleaning text with `.str`, `replace`, dates in different formats, `duplicated`, `merge` with `indicator` and stacked bars

**Before this case:** you need to know how to use `to_datetime`, `merge`, `pivot_table` and charts. If you don't yet, start with [Case 08](../08-the-garden-that-drank-before-dawn/README.md).

## The story

Monday, October 12, 2026. The Cedar Hollow Fall Fair, in the United States, ended yesterday, and the pie contest has already turned into a feud. By popular vote, Dorothy Hayes's apple pie beat Frank Cole's pecan pie by **four votes**.

Frank went to look at the spreadsheet and found votes **from November**. The fair ended on October 11. To him, someone added votes after closing time, and only one person had the files: Walter Boone, who did the count and has been friends with Dorothy for 30 years.

The fair board meets tomorrow. There are two proposals: throw out the November votes or cancel the whole contest. Walter handed over every file and asked for only one thing: that someone from outside redo the count.

**Your task:** find out where the November votes came from, redo the count and say who won and whether anyone cheated.

> **Dates in the United States:** the custom there is to write the month before the day. October 9 appears as `10/09/2026`.

## Getting started

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/09-the-pie-with-three-names/lesson.ipynb). It already comes with pandas and matplotlib. To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell of the lesson prepares the files. If it shows `All set!`, you can begin.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending.

## The data

| File | What it contains | Columns |
|---|---|---|
| [paper_votes.csv](paper_votes.csv) | The slips from the ballot box, typed in after the fair | `ballot`, `date_time`, `pie` |
| [tablet_votes.csv](tablet_votes.csv) | Everything sent from the tablet | `code`, `sent_at`, `vote` |
| [entries.csv](entries.csv) | The ten pies in the contest | `number`, `contestant`, `pie` |
| [results.csv](results.csv) | The top five, according to Walter | `pie`, `votes` |
| [notes.csv](notes.csv) | The voting table's notebook | `day`, `time`, `note` |
| [statements.csv](statements.csv) | What people said | `name`, `role`, `text` |

How the voting worked:

- **Period:** from Friday, October 9, to Sunday, October 11, 2026, from 10 a.m. to 5 p.m.
- **The ballot:** each visitor received one, with a code. `FRI-0042` was handed out on Friday and was valid only on that day.
- **The vote:** people wrote the name of the pie they liked best, in their own words, on a paper slip **or** on the tablet.
- **The rule:** each code is worth one vote. If it appears more than once, the **first** one counts.

At this level, the guide doesn't explain every difference between the files, and that includes the format of the dates. Finding them is part of the case.

## The missions

The missions say what to find out, not how. There is at most one hint in each.

### Mission 1: get to know the files

Load the six files and compare the two with votes. What changes from one to the other? Read the notes and the statements and separate the facts from the accusations.

### Mission 2: the November votes

Find the votes that alarmed Frank. Which file do they come from? Are they only from November? Find out what happened and **prove it** with a piece of information that doesn't depend on the date.

<details>
<summary>Hint</summary>

Read the dates in both files with the month first, as Frank did, and count the votes for each day. Notice the **day** that appears in every tablet vote.
</details>

### Mission 3: redo Walter's count

Put the votes from both files into a single table. Then reach the same numbers as `results.csv`, using the method he describes in his statement.

<details>
<summary>Hint</summary>

The numbers only match when you deal with capital letters and with **all** the spaces: at the start, at the end and repeated in the middle.
</details>

### Mission 4: one code, one vote

How many votes are repeated? When did they happen, and why? Apply the fair's rule. Who would win if this were the only problem?

<details>
<summary>Hint</summary>

Before looking for repeats, decide which column identifies a voter and what order the table needs to be in.
</details>

### Mission 5: who is who

Which names written in the votes don't exist in the entries? Find out which pie each one belongs to and write down the **evidence** for each match. If there is no way to prove it, don't match it.

<details>
<summary>Hint</summary>

First, remove the ending `pie`, which doesn't change the meaning. Then do a `merge` with `indicator=True` and see what was left without a match. For the rest, the answers are in the notes and the statements.
</details>

### Mission 6: the result

With the code rule applied and the names corrected, who won? Make a stacked bar chart with each contestant's total, separating the votes that use the entry name from the votes that use another name. Only what is written exactly the same counts as the entry name, ignoring capital letters and spaces: one wrong letter already makes it another name. What does the chart show?

### Mission 7: what if we had stopped earlier?

Build a table with the three pies that got the most votes in Mission 6 in four situations: official result, only without repeats, only with the names joined and with both corrections. What does it teach you?

Then test the board's proposal. Throw out the November votes and see who would win in two ways: with Walter's count and with both corrections.

<details>
<summary>Hint</summary>

It is always the same calculation, with different tables and columns. A function saves you from repeating the code.
</details>

### Mission 8: the verdict

- **Did Walter cheat?** Did the repeats favor Dorothy more than the others? Where was he when they happened?
- **Is the result solid?** Could the votes left without an owner change the winner?

This mission has no hint: you have already used everything you need.

## Your conclusion

Copy the template and answer in your own words:

```text
Where the November votes came from, and how I proved it:
Who won, and with how many votes:
What each correction changed:
Names I matched, and the evidence for each one:
Votes I could not assign, and their effect:
What the data says about Walter:
What the data does not show:
My confidence (low, medium or high) and why:
What I recommend to the board, for now and for next year:
```

Finished? Compare with the [annotated solution](solution.md) and find out who ended up with the blue ribbon.

---

The characters, town, fair and data are fictional.
