# Seu Valter's reply

> **Only read this after Mission 5.** This file tells part of what happened.

You found Seu Valter at the front desk and explained: four of the five outages happened at **halftime of a Brazil match**, in the World Cup. He listened to the end, took off his glasses and went to get a piece of paper:

> Nice story. Now you listen to me.
>
> **First:** I did the math. With the oven on, the power goes out **22 times more** per hour than with it off. And the girl gets more orders on match days, she told us so herself. So the match didn't bring anything down. It just made the oven work harder!
>
> **Second:** on December 5, Brazil played at four in the afternoon. There was a halftime, there was popcorn, there was everything. And the power **didn't go out**. If halftime were to blame, it would have.
>
> Answer those two for me, and I'll tear up the fine in front of everyone.

His math is **right**, and so is what he says about December 5. The problem is what he concludes.

Edvaldo, the doorman, heard everything and offered to help. Behind the counter, he keeps the World Cup fixtures, with **all the matches** up to December 14, not just Brazil's. They are in the file [edvaldos-table.csv](edvaldos-table.csv).

| Column | What it contains |
|---|---|
| `start` | Day and time the match kicked off, in Salvador time |
| `match` | The two national teams |

*"When the others play, the lady in 302 bakes cakes too"*, he said, and went back to the front desk.

**The rules of the comparison**, so that everyone measures the same way:

- Use **all** the times in the table, morning and afternoon.
- For each one, look from minute **45 to 65** after kickoff, which is where halftime falls. The oven counts as on if it was on at minute 50.
- Count only the outages that happened inside that window.
- Leave December 5 in its own group. Don't take it out for giving a different result: explain it.

➡️ Go back to the [case guide](README.md) and do **Mission 6**. Stage 6 of the [lesson](lesson.ipynb) shows how to build a fair comparison.
