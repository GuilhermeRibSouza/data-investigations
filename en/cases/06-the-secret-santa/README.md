# Case 06: The Secret Santa

**Level:** basic, no Python knowledge required · **Tool:** Python

**You will practice:** variables, lists, `for`, `if`, dictionaries, sets, text, files and functions

**Before this case:** you don't need to know Python. If you haven't done the SQL cases yet, you can also start here.

## The story

Saturday, December 19, 2026. At the Bem-te-vi Choir's year-end party, it is time for the Secret Santa. There are 16 participants, and each one should get one gift.

Dorinha gets **two**. Caetano gets **none**.

The group chat already has a suspect: Nilo was seen leaving early with a package under his arm. Amália, who organized everything, checked the table three times and can't work out what happened. She has gathered the draw, the gift list and the group chat, and she is asking for your help before Monday's meeting.

**Your task:** find out why Caetano was left without a gift and say how much certainty the data allows.

> **Local vocabulary:** Brazil's version of Secret Santa is called *amigo secreto*, "secret friend". Each person draws a name and buys a gift for that person. *Pavê* is a chilled dessert made of layers of cookies and cream, and whether it may contain raisins is a serious matter.

## Why Python?

Tables are what SQL does best. But the main clue in this case is a **chat**, text written by people. On top of that, people swapped names several times, and each swap depends on the one before. In Python, you can read the text line by line and replay the events in order.

## Getting started

The lesson is a **notebook**: a page that mixes text and code, and the code runs right there.

**In your browser, with nothing to install:** open the [lesson in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/06-the-secret-santa/lesson.ipynb). It is free and requires a Google account. To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder and open [lesson.ipynb](lesson.ipynb) in VS Code, with the Python and Jupyter extensions, or in JupyterLab.

The first cell of the lesson prepares the files. If it shows `All set!`, you can begin.

> Don't open `solution.md` or `generate_data.py` before you finish: both give away the ending.

## The data

| File | What it contains | Columns or format |
|---|---|---|
| [draw.csv](draw.csv) | Who each person got in the original draw | `person`, `drew` |
| [gifts.csv](gifts.csv) | What arrived at the party table, written down by Amália | `number`, `recipient`, `description`, `wrapping` |
| [chat.txt](chat.txt) | The group chat from December 5 to 20, 2026, exported from Amália's phone | `MM/DD/YYYY HH:MM - Author: text` |

How it works:

- **Dates** have the month first: `12/05/2026` is December 5.
- **To swap names,** one person writes `SWAP with` and a name. The swap only counts when the other person replies `AGREED with` and a name. Anyone who changes their mind writes `CANCEL with` and a name. The rules don't say whether a cancellation needs a reply.
- **In a swap,** each person takes the name the other one had **at that moment**, which may already have come from another swap.
- **A message can have more than one line.** Only the first line starts with a date and time.
- **Notices from the app,** such as `Davi left the group`, have a date and time but no `Author:`.
- **The gift list** says who each gift was for, but not who gave it.

## The missions

Solve each one in the notebook, in the cell set aside for it. Try before opening the hint.

### Mission 1: read the chat

Open `chat.txt`, count its lines and show them all. Take your time, as if you were reading a friend's messages. What catches your eye? What is already a fact, and what is only an accusation?

<details>
<summary>Hint</summary>

`file.read().splitlines()` returns a list with the lines. A `for` shows them one at a time.
</details>

### Mission 2: count what arrived

Load `draw.csv` and `gifts.csv`. How many participants are there? And how many gifts arrived? What does this comparison suggest? And what doesn't it prove on its own?

<details>
<summary>Hint</summary>

`list(csv.DictReader(file))` returns a list of dictionaries, one per row. Use `len` on both lists.
</details>

### Mission 3: who got how many?

Count each participant's gifts and show who didn't get exactly one. Then look in the list for the package Nilo took. Who was it for?

<details>
<summary>Hint 1</summary>

Start with a dictionary in which **every** participant has zero. That way, anyone who got nothing shows up too.
</details>

<details>
<summary>Hint 2</summary>

In the chat, Feliciano describes the package's wrapping.
</details>

### Mission 4: was the draw right?

Check whether anyone was left out of the draw, whether anyone was drawn twice and whether anyone drew themselves.

<details>
<summary>Hint</summary>

Compare the `set` of people who took part with the set of people who were drawn. For the last check, use a `for` with an `if`.
</details>

### Mission 5: organize the chat

Turn the lines of the file into a list of messages. Each message is a dictionary with `when`, `author` and `text`. For notices from the app, use `"system"` as the author. You should end up with **52 messages**.

<details>
<summary>Hint 1</summary>

A line starts a new message when `line[16:19] == " - "`. Otherwise, it continues the previous message.
</details>

<details>
<summary>Hint 2</summary>

`messages[-1]` is the last message in the list. Add `"\n" + line` to its text, to keep the line break.
</details>

### Mission 6: replay the swaps

Start from the draw and apply, in order, every swap that counted. There are **five**. Leave the cancellations aside for now. In the end, who should have bought for Dorinha? And for Caetano?

<details>
<summary>Hint 1</summary>

Which word, `SWAP` or `AGREED`, shows that a swap counted? Look at **every** line of each message.
</details>

<details>
<summary>Hint 2</summary>

Write a function that takes the current state and two people, and swaps the names they hold. Work on a copy of the draw.
</details>

### Mission 7: the story of a cancellation

Someone tried to cancel one of the swaps. Who, and when? Who needed to know? What could that person read in the group?

> **How the app works:** anyone who leaves the group can't see what was written while they were away, even after coming back.

<details>
<summary>Hint</summary>

Use `enumerate` to find the positions of the cancellation and of the notices about who left and came back. Then compare the positions.
</details>

### Mission 8: test your explanation

Each of the two people in the cancelled swap may have acted as if the swap **still stood** or as if it had been **undone**. That makes four combinations. Simulate each one and count how many gifts each participant would get. Which ones reproduce the party?

This simulation assumes that all the other swaps were followed. So it isn't enough: look for a **second piece of evidence** about who gave Dorinha's two gifts, one that doesn't depend on the swaps.

<details>
<summary>Hint 1</summary>

In Mission 6, check whose name each of the two people had **before** that swap. In each simulation, start with `state.copy()` and change only the name each of the two is buying for.
</details>

<details>
<summary>Hint 2</summary>

Before the party, some people talked about their own gift in the group. Compare what they said with `gifts.csv`.
</details>

### Extra challenge (optional)

What if another swap, besides the cancelled one, wasn't followed by either side? Look for another version that reproduces the party. What evidence separates that version from yours?

## Your conclusion

Copy the template and answer in your own words:

```text
What probably happened:
Evidence:
What I would say about Nilo:
Other possible explanations:
What the data does not show:
My confidence (low, medium or high) and why:
What I would change in the rules for the next Secret Santa:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, choir and data are fictional.
