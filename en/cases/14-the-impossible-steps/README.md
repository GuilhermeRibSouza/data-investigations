# Case 14: The impossible steps

**Level:** advanced in Power BI or Tableau · **Tool:** Power BI or Tableau

**You will practice:** combining and cleaning files, removing duplicates, calculations that ignore or fix filters (`ALL` and `ALLEXCEPT`, in Power BI, and `FIXED`, in Tableau), parameters and moving from the summary to the details

**Before this case:** you need to know how to link tables and create calculations with conditions. If you don't yet, start with [Case 13](../13-the-socks-without-a-pair/README.md).

## The story

Monday, May 31, 2027. In Ponta do Caju, on the coast of Brazil, the Waterfront Challenge is over. For eight weeks, 40 residents walked around with a step counter in their pocket. Whoever took the most steps would win a hand-embroidered hammock and a year of coconut water.

On the final list, the leader is **Dona Nair**, who is 78 (in Brazil, "Dona" is a respectful way to address a woman). According to the records, she walked about 14 kilometers **a day**.

In second place came **Evaldo**, the watchmaker, who asked for her to be disqualified: "Nobody that age walks that much." The prize is handed out on Saturday, and half the town already agrees with him.

Dona Nair didn't defend herself. She only said: "Then look at mine. And look at everyone's."

**Your task:** find out whether Dona Nair's steps are real and say who deserves the hammock.

## What is new

Until now, the files arrived clean. Not this time. Halfway through the challenge, the app changed, and each version exported the data in its own way. People typed their own code however they liked. And when the phone signal failed, the same walk could be sent **twice**.

Nobody did it on purpose. But before you judge anyone, you will have to tidy up.

## Getting started

1. Download the four `.csv` files to one folder. Keep [sealed_evidence.txt](sealed_evidence.txt) in **another one**, unopened.
2. Open the [lesson](lesson.md) and start from Step 0. It has step-by-step instructions for Power BI and Tableau.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. And keep `sealed_evidence.txt` closed until the last mission.

## The data

The challenge ran from April 5 to May 30, 2027. Each row in the first two files is a walk that was submitted.

**[old_app.csv](old_app.csv)**, with 1,675 rows, from the first four weeks, and **[new_app.csv](new_app.csv)**, with 1,559 rows, from the last four:

| In the old app | In the new one | What it contains |
|---|---|---|
| `record` | `record` | The submission number, such as `A0001` or `N0001`. Each submission gets a new number |
| `participant` | `code` | The person's code, typed by them |
| `date` | `date` | The day |
| `start` | `start` | The time the walk started, on a 24-hour clock, such as `07h05` |
| `minutes` | `seconds` | The duration. Watch the unit |
| `steps` | `steps` | How many steps |
| `meters` | `meters` | The distance calculated by the app |

**[participants.csv](participants.csv)**, with 40 rows: `person` (the code, such as `P01`), `name`, `age`, `neighborhood` and `occupation`.

**[days.csv](days.csv)**, with 56 rows: `day`, `week` (from `W1` to `W8`), `weekday` and `weather` (`rain` or `dry`).

The rules:

- **Every step counts** if the person took it themselves: on the street, at home, at work or dancing.
- **Each person** can record with the pocket counter, with their own phone or with both. Everything goes under the same code.
- **The counter** only records while the person tells it to. It doesn't know where it is or who is carrying it.
- **The tests** by whoever installed the app use the code `TEST` and don't count.

What people are saying:

- **Evaldo, watchmaker:** "I walk a normal amount, and I'm consistent. As for Dona Nair, honestly."
- **Dona Nair, cook:** "I've been delivering packed lunches on foot, up the hill, for 40 years. And Friday is forró night (a partner dance from Brazil). It's the phone that's bad: sometimes I press 'send' and don't know if it went."
- **Regina, gym instructor:** "Rain doesn't stop me. I have a treadmill."
- **Davi, runner:** "I run, you know. Of course my pace is high."
- **Sérgio, mail carrier:** "I go up the hill every day and always run into Dona Nair. Evaldo, I only run into at the door of his workshop."

## The missions

The [lesson](lesson.md) teaches each feature before you need it. Each mission has only one hint, and none of them gives you the finished formula.

### Mission 1: tidy up

Combine the two files into a single table, with one clean code column and the duration in minutes. After removing the tests, how many submissions are left? Do the codes match 40 people, no more and no less?

<details>
<summary>Hint</summary>

If more than 40 show up, there are still codes with a space or a lowercase letter.
</details>

### Mission 2: the town's list

**Without removing the duplicates yet**, add up the steps by `name`. Who are the top two, and how far apart are they? This is the list Evaldo saw. **Write down** the submissions and the steps of the top five: after the cleaning, these numbers disappear.

<details>
<summary>Hint</summary>

A table with `name`, the count of `record` and the sum of `steps` is enough. Sort by steps.
</details>

### Mission 3: the clean list

Now count each walk only once. Who, among the leaders, lost the most steps in the cleaning? Who moved into first place? Does that prove Evaldo was right?

<details>
<summary>Hint</summary>

Compare each person's number of submissions with their number of walks. And reread what Dona Nair said about the phone.
</details>

### Mission 4: is Dona Nair human?

A high total can come from three places: **more** walks, **longer** walks or **faster** steps. Compare Dona Nair with everyone's average on all three. Where does her total come from? Is there anything impossible about it?

<details>
<summary>Hint</summary>

Create the `pace`, in steps per minute. To show everyone's average next to each person's average, use a calculation that ignores the participant, as in Step 3 of the lesson.
</details>

### Mission 5: what about when it rains?

Compare the steps **per rainy day** with the steps **per dry day**, for each person. Who barely slows down? Is there an explanation for each one?

<details>
<summary>Hint</summary>

It is the same idea as the weekend, in Step 3. Read again what each person said.
</details>

### Mission 6: a limit you can move

Create a parameter with the **minimum duration** of a walk, in minutes. Show, for each person, the difference between the highest and the lowest pace, only for the walks that reach that minimum. Raise the minimum little by little, from 0 to 120. What happens?

<details>
<summary>Hint</summary>

Also show **how many** walks each person has left. A small difference with two or three walks doesn't mean anything.
</details>

### Mission 7: from the summary to the details

Build a dashboard in which one click on a person leads to their walks, one by one, with the date and the pace. Compare the suspect with Dona Nair.

What kind of walk does only the suspect have? Does it appear throughout the whole challenge? What is different about the days when it doesn't appear?

<details>
<summary>Hint</summary>

A scatter plot, with the day on one axis and the pace on the other, and one point for each walk. Step 5 of the lesson shows how to put the day on the axis in each tool.
</details>

### Mission 8: the fair ranking

Redo the ranking without the steps that aren't human. Who wins the hammock? Where does each of the two end up?

Before opening the evidence, write down what you think the counter was doing, with the **number** that supports your idea. Only then open [sealed_evidence.txt](sealed_evidence.txt) and compare.

<details>
<summary>Hint</summary>

What can repeat the same movement for hours, without speeding up or getting tired? And where would he find that?
</details>

## Your conclusion

Copy the template and answer in your own words:

```text
Who deserves the hammock:
Where Dona Nair's steps come from:
What the cleaning changed, and why it almost fooled me:
What isn't human about the other one's steps:
The days that confirmed the suspicion:
What the data doesn't show:
My confidence (low, medium or high) and why:
What the next challenge should change:
```

Done? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, the town, the challenge and the data are fictional.
