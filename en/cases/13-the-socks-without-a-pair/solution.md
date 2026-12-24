# Solution to Case 13

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The charts were made separately, so you can compare the shape and the numbers. If your number doesn't match, check the filters first and then the relationships.

## The calculations

| Calculation | In Power BI | In Tableau |
|---|---|---|
| Washes | `SUM(washes[quantity])` | `SUM([Quantity])` |
| Missing socks | `COUNTROWS(socks)` | `COUNT([Sock])` |
| Missing socks last year | `CALCULATE([Missing socks], SAMEPERIODLASTYEAR(days[date]))` | `COUNT(IF [Period] = "2025_26" THEN [Sock] END)` |
| Socks per 100 washes | `100 * DIVIDE([Missing socks], [Total washes])` | `100 * COUNT([Sock]) / SUM([Quantity])` |
| Colorful socks | `CALCULATE([Missing socks], socks[type] = "colorful")` | `COUNT(IF [Type] = "colorful" THEN [Sock] END)` |
| Number of days | `COUNTROWS(days)` | `COUNT([Date])` |

In Tableau, use the `Colorful socks` calculation, not a filter on `type`. The filter hides the days when no colorful sock went missing, and those are the days that solve Missions 7 and 8.

## Mission 1: one calendar for two tables

There are **27,148 washes** and **598 missing socks**, in 18 months.

If your count of washes was 2,338, you counted the rows. Each row is one machine on one day, so you need to **add up** the `quantity` column.

## Mission 2: Gus's sum

![Columns of missing socks by month: there is a peak in each winter, and the second is higher](images/mission-2.png)

Gus added it up right: 50 socks in September and October, 138 in January and February. That is 2.8 times the number for the fall.

But the whole chart shows **two** hills. In the previous winter, without Caleb, it also went up: from 39 to 82. In the cold, people wear more socks, and more socks get left behind. Rosa did say so.

Gus compared winter with fall and blamed Caleb for the winter.

## Mission 3: winter with winter

| January and February | Missing socks |
|---|---|
| 2026 | 82 |
| 2027 | 138 |
| **Change** | **+68%** |

The increase is much smaller than "almost triple". But it isn't zero: there are still 56 more socks. **Gus got the comparison wrong, and even so, something is going on.**

## Mission 4: was there more laundry?

| January and February | Socks | Washes | Socks per 100 washes |
|---|---|---|---|
| 2026 | 82 | 2,911 | 2.82 |
| 2027 | 138 | 3,617 | 3.82 |
| **Change** | **+68%** | **+24%** | **+35%** |

The new machine brought 24% more washes, and that explains part of it. With the extra business taken out, the disappearances still grew 35%. **It shrank, but it didn't go away.**

Look at the path: "almost triple" became 68%, which became 35%. Each fairer comparison removed a piece of the exaggeration. What is left is what needs an explanation.

## Mission 5: when did it start?

![Socks per 100 washes, month by month, in both periods: together in September and October, apart from November on](images/mission-5.png)

| Month | 2025_26 | 2026_27 | Difference |
|---|---|---|---|
| September | 1.23 | 1.43 | +0.20 |
| October | 1.67 | 1.51 | −0.16 |
| November | 1.81 | 2.81 | +1.00 |
| December | 2.76 | 3.39 | +0.63 |
| January | 2.84 | 3.69 | +0.85 |
| February | 2.79 | 3.95 | +1.16 |

In September and October, the two periods move together. From **November** on, the second is always above the first.

Caleb arrived in **January**. In November and December, the person at the counter from Monday to Thursday was Dennis. The problem is two months older than the suspect.

## Mission 6: which day and which socks?

![Two heat maps, from November to February: in 2025_26, no square stands out; in 2026_27, only the one for colorful socks on Thursdays](images/mission-6.png)

From November 2026 to February 2027, **84 colorful socks went missing on Thursdays**. In the same months of the previous period, it had been 5.

- **Colorful socks on the other days:** 74, against 64 before, with more washes. Normal.
- **Neutral socks, on any day:** 91, against 78. Also normal.

People who forget to sign the notebook don't choose the day or the color. Someone is **choosing** pretty socks, once a week.

## Mission 7: what happens on that day?

The Thursdays, from November 2026 to February 2027:

| Thursday | Days | Colorful socks |
|---|---|---|
| With a library workshop | 12 | 82 |
| Without a workshop, with the laundromat open | 4 | 2 |

The four Thursdays without a workshop were December 24 and 31 (school break), January 21 (snowstorm) and February 11. On the one that is missing, November 26, the laundromat didn't even open.

![Columns of colorful socks on each Thursday, plus Friday, February 12: large losses happen only on workshop days](images/mission-7.png)

Two moments decide the case:

- **January 21.** The snowstorm closed the library. The laundromat opened, and Caleb went to work. **0** colorful socks went missing.
- **February 11 and 12.** That week, the workshop was on Friday. On Thursday, 0 went missing. On Friday, **8**.

**Was Caleb there every time?** No. Of the 13 times there was a workshop, the counter was Dennis's on 6, Caleb's on 6 and Rosa's on 1, the Friday that changed everything. What changes is the attendant. What doesn't change is the workshop.

## Mission 8: how many were there?

| Item | Calculation | Result |
|---|---|---|
| Open days without a workshop, from November to February | 104 days, 68 colorful socks | 0.65 per day |
| The normal number for 13 days | 13 × 0.65 | 8.5 |
| What went missing on workshop days | | 90 |
| **Beyond normal** | 90 − 8.5 | **81.5** |

The theater program lists **81 puppets**, one per sock. Your estimate should be very close. It doesn't have to be the same: a sock or two also goes missing out of forgetfulness on workshop days.

And the program thanks the person who took them: **Opal Jensen**, the customer with the curtains, a library volunteer. She read the sign on the basket, *"No match? Take it home!"*, and understood that socks without a pair were a **donation**. What Gus meant was: "Is yours missing its match? Look here and take it."

## Model conclusion

> **Where the socks went:** to the library's puppet workshop. Opal took about 80, always colorful, thinking they were a donation.
>
> **Gus's comparison:** he compared winter with fall. More socks go missing in the cold every year, with or without Caleb.
>
> **The one I used instead:** January and February 2027 against the same months of 2026, per 100 washes: from 2.82 to 3.82.
>
> **What I would tell Gus about Caleb:** the increase started in November, and he arrived in January. On the Thursday when he worked and the library was closed, not one colorful sock went missing.
>
> **The days that convinced me most:** January 21, with no workshop and no disappearances, and the week when the workshop moved to Friday and the disappearances moved with it.
>
> **What the data does not show:** nobody wrote down who took each sock. The data points to the workshop. The name only appears in the program.
>
> **Confidence:** high that Caleb is not to blame and that the workshop is linked to the disappearances. High for Opal, after the program.
>
> **What the laundromat should do:** keep Caleb and change the sign.

## Epilogue

On Saturday, the library was packed. Gus went, with his arms crossed, and sat in the front row.

When the caterpillars came on stage, a man stood up: "That one's mine!" Then a young woman recognized hers on the nose of a frog. Halfway through the play, half the audience was looking for its own socks on stage, roaring with laughter.

Opal turned the color of the foxes. She wanted to give everything back, sock by sock. Nobody would hear of it. The young woman with the frog asked only that he be given a name, and the children called him Gus.

On Monday, there were two new signs at the Blue Bubble. On the usual basket: *"Lost a sock? Look here."* And on a basket next to it, painted by Caleb: *"No match, no regrets? Donate it to the theater."*

The second one fills up faster. And Caleb, who only wears flip-flops, was the first to donate: one brand-new striped sock, from the pair his grandmother had given him for Christmas.

## What to take away from this case

- **Compare equal periods.** Winter with winter, Saturday with Saturday, a full month with a full month.
- **"After" does not mean "because of".** Caleb arrived, and the number went up. So did the cold.
- **Take out whatever grew along with it.** More washes bring more socks.
- **A wrong comparison can hide a real problem.** Gus accused the wrong person, but socks really were going missing.
- **Look for the day without the event and the event on another day.** That is what separates coincidence from cause.
- **The calendar shows what didn't happen.** Without it, the Thursday of the snowstorm wouldn't even appear in the table.
