# Solution to Case 11

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The charts below were made separately, so you can compare the shape and the numbers. In Power BI and Tableau, the colors and fonts will be different, and that is not a mistake. If your number doesn't match, check the filters first.

## Mission 1: the size of the problem

| Question | Calculation | Result |
|---|---|---|
| How many left? | Count of `popsicle` | 1,572 |
| How many were not paid for? | The same, with `paid` = `no` | **129** |
| How much money? | Sum of `price`, with `paid` = `no` | **$516** |

That is 8% of the popsicles. It isn't a fortune, but it is well above the odd forgetful moment.

## Mission 2: when did it start?

**Chart:** lines. `week` on the horizontal axis, count on the vertical, filter `paid` = `no`.

![Line chart: until November 2, at most five unpaid popsicles per week; from November 9 on, from 13 to 30](images/mission-2.png)

In the first five weeks, there were at most 5 per week. In the week of **November 9**, there were 25, and the number never went back to normal. A problem that starts suddenly usually has a cause that also started suddenly.

Among the statements, only Beto talks about something that changed: the posters on the pool wall. He doesn't say the date, so for now it is just an idea to check.

> **Look carefully:** the week of October 12 has no point in the chart, because **nobody** left without paying that week. The line goes straight over it, as if there were something there.

The drop in the week of November 30 is also a clue. It comes back in Mission 7.

## Mission 3: which flavor?

**Chart:** bars by `flavor`, once with no filter and once with `paid` = `no`.

![Two bar charts: coconut leads overall, but grape dominates among the unpaid ones](images/mission-3.png)

Overall, the favorite is **coconut**, with 441. Among the unpaid ones, **111 of the 129 are grape**. People who don't pay out of friendship or forgetfulness take any flavor. Someone is choosing grape for a reason.

## Mission 4: which day is misleading?

**Chart:** stacked columns. `day` on the axis, count as the height, `paid` as the color.

![Stacked columns: Saturday is the tallest, but the unpaid ones are on Tuesdays and Thursdays](images/mission-4.png)

| Day | Total | Unpaid |
|---|---|---|
| Mon | 185 | 5 |
| Tue | 221 | 53 |
| Wed | 166 | 1 |
| Thu | 224 | 62 |
| Fri | 171 | 2 |
| Sat | 605 | 6 |

**The trap:** Saturday has the tallest column, with 605 popsicles. If you only look at the height, you think the problem is there. But only 6 were unpaid. The problem is in the color: **Tuesday and Thursday** add up to 115 of the 129.

Those are Nina's days. So far, Rui seems to be right.

## Mission 5: at what time?

**Chart:** heat map. `hour` in the rows, `day` in the columns, count as the color, filter `paid` = `no`.

![Heat map: only two dark squares, Tuesday and Thursday at 15h](images/mission-5.png)

Only two squares stand out: **Tuesday at 3 p.m.** (50) and **Thursday at 3 p.m.** (61). In the other eight hours of those same days, with Nina in the same place, almost nothing vanishes.

The chart by `activity` says what happens at 3 p.m.: **111 of the 129** left during the hour of **water aerobics**.

## Mission 6: was it Nina?

**Dashboard:** bars by `lifeguard`, with `paid` = `no`, and a clickable filter for `activity`.

![Two bar charts: with every activity, Nina has 103; without water aerobics, she has 3](images/mission-6.png)

| Who was watching the pool | Unpaid, with everything | Unpaid, without water aerobics | All popsicles, without water aerobics |
|---|---|---|---|
| Nina | 103 | 3 | 298 |
| Otto | 20 | 9 | 538 |
| Sofia | 6 | 6 | 605 |

1. **Rui's sum is right:** 103 of the 129 left during Nina's shifts.
2. **His conclusion is wrong.** Without water aerobics, only 3 are left. That is fewer than Otto and Sofia, who also have more popsicles going by on their shifts. Nina is no different from anyone else.

## Mission 7: the two days that decide it

**Chart:** columns by `date`, colored by `lifeguard`, with `paid` = `no`, only Tuesdays and Thursdays from November 9 on.

![Columns by date: on November 26, with Otto, there were 12; on December 1, with Nina and no class, there was 1](images/mission-7.png)

| Day | Was Nina there? | Was there water aerobics? | Unpaid |
|---|---|---|---|
| November 26 | No, it was Otto | Yes | **12** |
| December 1 | Yes | No | **1** |

Without Nina, the popsicles vanish all the same. Without the class, they stop vanishing, even with Nina there. **It is the class, not the lifeguard.**

This is the best evidence in the case. When two things always happen together, the days when they come apart are worth more than all the others.

It also explains the drop in Mission 2: the week of November 30 had only one class.

## Mission 8: why?

The wall completes the story. The third poster is from the summer camp and says: **"grape popsicle included with your class!"**. Beto put it up on November 9.

| What the charts show | What the poster explains |
|---|---|
| It started in the week of November 9 | That was the day it was put up |
| Almost only grape | It is the flavor it promises |
| Only during the hour of water aerobics | It mentions a "class" |
| They log it on the tablet, but don't pay | People who think it is included have nothing to hide |

**What is an assumption:** no data says that the class read the poster. There are also other classes in the pool, and the problem didn't show up in them. Maybe the kids in the swimming class already know the old poster and know it no longer applies. Only asking the class can settle it.

## Sample conclusion

> **What probably happened:** the water aerobics class believes that the grape popsicle is included, because of an old poster put up on November 9.
>
> **The chart that convinced me most:** the one with the Tuesdays and Thursdays. Without Nina and with the class, 12 popsicles. With Nina and without the class, 1.
>
> **The chart that almost misled me:** the bars by lifeguard, because Nina and the class are at the club on the same days. The one by day too: Saturday has the tallest column, but almost everything was paid for.
>
> **What I would tell Rui:** 103 of the 129 popsicles left during Nina's shifts, but 100 of them during the hour of water aerobics. Outside it, 3 are left, fewer than on anyone else's shifts.
>
> **What the data does not show:** who took each popsicle and whether the class really read the poster.
>
> **Confidence:** high that it is the class and not Nina. Medium for the reason, until someone asks.
>
> **What the club should do tomorrow:** talk to the class, without accusing anyone, and take down the poster.

## Epilogue

On Tuesday, at 3:45 p.m., Rui waited next to the freezer. The class came out of the pool singing. Lourdes, who is 78, logged her popsicle on the tablet, very carefully, and offered him one.

"Take it, dear, it's included with the class!", she said, pointing at the poster. "It's the best idea this club has ever had."

Rui looked at the poster, looked at Lourdes's flowered swim cap and didn't have the heart to say anything. He went to find Nina and apologized.

When they found out, the students wanted to pay for everything, and the whole class lined up. The club accepted, on one condition: that the poster stay. Now it has one more line, handwritten by Beto: *"Water aerobics only, and only on Thursdays."*

On Tuesdays, they pay. Almost always.

## What to take from this case

- **Each question has its own chart.** Lines for "when", bars for "which", a heat map for "in which combination".
- **The biggest bar isn't always the answer.** Saturday had more popsicles, but not more problems.
- **A correct chart can lead to a wrong conclusion.** There was nothing wrong with Rui's. He just hadn't asked what else happened on those days.
- **Look for the days when things come apart.** Two days were enough to clear Nina.
- **Check the filters.** Almost every strange number in a dashboard comes from a forgotten filter.
