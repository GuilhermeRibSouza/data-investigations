# Solution to Case 12

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The charts were made separately, so you can compare the shape and the numbers. If your number doesn't match, check the filters first and then the relationships.

## Mission 1: link the tables

| From `loans` | To | Read it like this |
|---|---|---|
| `game` | `games`, on `game_code` | One game appears in many loans |
| `table` | `tables`, on `table_code` | One table gets many loans |
| `server` | `servers`, on `server_code` | One server handles many loans |

There are **1,210 loans** and **98 missing pieces**.

The calculations used from here on:

| Calculation | In Power BI | In Tableau |
|---|---|---|
| Total loans | `COUNTROWS(loans)` | `COUNT([Loan])` |
| Missing pieces | `SUM(loans[missing_pieces])` | `SUM([Missing Pieces])` |
| Pieces per 100 | `100 * DIVIDE(SUM(loans[missing_pieces]), [Total loans])` | `100 * SUM([Missing Pieces]) / COUNT([Loan])` |

> **"Per 100" is not a percentage.** One loan can lose two or three pieces, so the number can even go over 100.

## Mission 2: redo Dalva's sum

![Two bar charts: Theo leads in missing pieces and also in loans](images/mission-2.png)

The sum is **right**: Theo has 44 of the 98 pieces, and Marisa, in second place, has 25. But he also handled 551 of the 1,210 loans. Whoever opens more boxes finds more incomplete boxes.

## Mission 3: a fairer calculation

| Server | Pieces | Loans | Pieces per 100 |
|---|---|---|---|
| Lúcia | 13 | 150 | 8.7 |
| Marisa | 25 | 295 | 8.5 |
| Theo | 44 | 551 | 8.0 |
| Igor | 16 | 214 | 7.5 |
| **All** | **98** | **1,210** | **8.1** |

![Bar chart: the pieces per 100 loans are similar for all four servers](images/mission-3.png)

All four are between 7.5 and 8.7. The difference is too small to accuse anyone. **Theo is even slightly below the café's average.** And Lúcia, who has the smallest total, has the highest ratio, also by chance.

Notice what happened: the question "who?" stopped separating people. When a clue doesn't separate anything, it is time to change the question.

## Mission 4: which games?

![Two bar charts: four games account for most of the losses, and all of them have small pieces](images/mission-4.png)

| Size | Pieces | Loans | Pieces per 100 |
|---|---|---|---|
| small | 94 | 468 | 20.1 |
| large | 3 | 314 | 1.0 |
| medium | 1 | 428 | 0.2 |

Pocket Castles, Dice Dash, Tiny Farm and Islands and Ships have the most losses. All four have **small pieces**. In the other eight games, almost nothing goes missing.

It looks solved: "small pieces get lost". But that doesn't explain why Igor, who sweeps the whole room, almost never finds one.

## Mission 5: in which place?

![Bar chart: the sofa table has 38.7 pieces per 100 loans, and the others have 1.5 at most](images/mission-5.png)

| Position | Pieces | Loans | Pieces per 100 |
|---|---|---|---|
| sofa | 92 | 238 | 38.7 |
| back | 3 | 201 | 1.5 |
| window | 2 | 268 | 0.7 |
| center | 1 | 218 | 0.5 |
| hallway | 0 | 153 | 0.0 |
| counter | 0 | 132 | 0.0 |

The **sofa table** has 92 of the 98 pieces. And not because it is the busiest: the window table had more loans and lost only 2.

## Mission 6: the two clues together

![Heat map: only one dark square, for small pieces at the sofa table](images/mission-6.png)

Just one square: **small pieces at the sofa table**, with 96.8 pieces per 100 loans.

- **Small pieces at the other five tables:** 2 pieces in 373 loans. So it isn't just the size.
- **Medium and large pieces at the sofa table:** 0 in 143. So it isn't just the place.

It is the **combination**. Something in that corner likes small pieces. Compare it with the map from Practice 4, in which a whole column was darker.

## Mission 7: what about when he wasn't there?

Who stays on the sofa and was away for a while? **Bispo**, the cat. Dalva said he stayed home from February 15 to February 28.

| Small pieces at the sofa table | Loans | Missing pieces |
|---|---|---|
| With Bispo at the café | 76 | 92 |
| Without Bispo, from February 15 to 28 | 19 | **0** |

![Column chart by week: pieces go missing every week, except the two when Bispo stayed home](images/mission-7.png)

There were 19 opportunities without him, and not one piece went missing. In fact, in those 14 days no piece went missing at **any** table. The rest of the time, the same table and the same games lost, on average, more than one piece per loan.

> **Check the loans, not just the pieces.** If nobody had used the table on those days, the zero would prove nothing.

## Mission 8: the advice and the envelope

The advice: **move the sofa at Table 4.** If everything that went missing there is hidden in the same place, up to 92 pieces should turn up.

| Game | Missing at the sofa table | Dalva found |
|---|---|---|
| Pocket Castles | 33 | 31 |
| Dice Dash | 27 | 26 |
| Tiny Farm | 23 | 22 |
| Islands and Ships | 9 | 8 |
| **Total** | **92** | **87** |

The games are the same, and the amounts almost match. The 5 that didn't turn up may have been lost the ordinary way, by people, or be in another hiding place. The data doesn't say.

The envelope is **independent** evidence: Dalva counted the pieces on the floor, not in the table. When two different sources tell the same story, confidence grows.

## Model conclusion

> **Where the pieces go:** under the sofa at Table 4. Bispo, the cat, probably knocks them off and takes them to his nest.
>
> **The two clues that, together, solved the case:** the size of the pieces and the position of the table. Neither explained everything on its own.
>
> **What I would tell Dalva about Theo:** he has the largest total because he handles 46% of the loans. That is 8.0 pieces per 100, against 8.1 for the whole café.
>
> **Why her sum was misleading:** it compared the totals of people who do very different amounts of work.
>
> **What the data does not show:** nobody recorded the cat with a piece in his mouth. The fur in the nest and the two weeks without losses point to him, but nobody saw it.
>
> **Confidence:** high that Theo is not to blame and that the problem is the sofa table. High for Bispo too, after the envelope. Before it, medium.
>
> **What the café should do:** give the games back to Theo, apologize, and offer only games with medium or large pieces at the sofa table.

## Epilogue

On Wednesday, Theo found a shoebox on the counter with 87 pieces, all washed, and a note: *"I did the wrong math. The games are yours. Dalva."*

He spent the afternoon returning each pawn to its box, with Bispo sitting beside him, watching closely, pretending it had nothing to do with him.

The café tried everything: it closed the gap under the sofa, bought little balls, bought a wind-up mouse. Bispo ignored the mouse and slept in the box the balls came in.

In the end, it was Marisa who had the idea. Today, whoever sits at Table 4 finds a sign: *"At this table, you play against the cat. If he takes a piece, the coffee is on the house."*

The line for the sofa table goes around the corner. And Lúcia swears the customers push the pieces toward him.

## What to take away from this case

- **A total is not a ratio.** Whoever works more shows up more, in the good things and in the bad.
- **A clue that doesn't separate anyone also helps.** It tells you it is time to change the question.
- **Look for the combination.** Neither the size nor the table explained everything. Together, they did.
- **Zero only proves something when there was an opportunity.** Always check out of how many.
- **Link the tables before trusting the chart.** Bars that are all equal are a sign of a missing relationship.
- **Make your prediction before opening the envelope.** Getting it right beforehand is worth more than explaining it afterwards.
