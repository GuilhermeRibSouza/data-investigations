# Solution to Case 15

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

This is one possible path, not the only one. The charts were made separately, so you can compare the shape and the numbers.

**Summary:** these are different stories added up in a single number. A scale reads too much, a bear takes a few buckets and a person secretly gives away what is hers.

## First, Harold's number

Combining the two scales, with clean codes and **without removing anything**, the 2027 season looks like this:

| | Pounds |
|---|---|
| Received, according to the records | 11,218 |
| In jars | 10,424 |
| **Difference** | **794** |

That is the number on the dashboard. In 2026, the difference was 130 pounds, or 1.1% of what came in. So **a little** difference is normal: it is the wax that stays in the filter, as Nell said.

The basic calculations:

- **In Power BI:** `Honey received = SUM(deliveries[pounds])`, `Honey in jars = SUM(bottling[pounds_in_jars])` and `Difference = [Honey received] - [Honey in jars]`
- **In Tableau:** create `Weighed` with `IFNULL([Pounds], [weight])`. The difference is `SUM([Weighed]) - SUM([Pounds In Jars])`. After removing the duplicates, replace `Weighed` with `Unique weight`

## Question 1: why don't the numbers add up?

### Part 1: buckets recorded twice

There are 344 rows in 2027, but only 340 `delivery` codes. Four deliveries were sent twice, all by the new scale. The two records come one right after the other, identical in everything. Pete gave the clue: the internet there is unreliable. The scale probably sent again what had already arrived.

That is **128 pounds** that never existed.

Write down this number before cleaning. Then:

- **In Power BI:** in the editor, select only the `delivery` column and use **Remove Duplicates**.
- **In Tableau:** create `Valid`, which marks the first row: `[Record] = {FIXED [Delivery] : MIN([Record])}` and use only its weight: `Unique weight = IF [Valid] THEN [Weighed] END`.

### Part 2: the scale that weighs the bucket

Show the difference **per bucket**, month by month, without the five buckets that weren't bottled. They appear in the second chart: right-click each one and choose **Exclude**.

![Columns of the average difference per bucket in 2027: half a pound in June and July, and more than two from August on](images/per-bucket.png)

It jumps from 0.5 to 2.4 pounds in August. The new scale arrived on the 2nd of that month.

Now, one point for each bucket, with the weight on one axis and the difference on the other:

![Scatter plot of the recorded weight against the difference: a band between 0 and 1 on the old scale, another between 2 and 3 on the new one, and five loose points higher up](images/points.png)

This chart tells almost everything. On the old scale, the difference is 0 or 1. On the new one, it is 2 or 3, **whether the bucket is full or almost empty**. If the honey were being taken or evaporating, a bigger bucket would lose more. A difference that doesn't change with size comes from the device.

Two pounds is exactly the weight of the empty bucket, according to Abe. The new scale weighs the honey **with the bucket**. On the old one, "it took three steps": one of them was probably subtracting the bucket.

183 bottled buckets went through it. Times 2, that is **366 pounds** that never existed either.

### Part 3: five buckets that weren't bottled

The five loose points higher up are deliveries without any row in `bottling`. The whole bucket is gone. They add up to **157 pounds**, and they are the subject of Question 3.

### Part 4: the filter

That leaves **143 pounds** of wax in the filter, or 1.4% of the honey that was bottled. In 2026, it was 1.1%. That is normal.

### The numbers add up

| Part | Pounds | What it is |
|---|---|---|
| Weight of the bucket | 366 | Never existed |
| Duplicate deliveries | 128 | Never existed |
| Buckets that vanished | 157 | A real loss |
| Wax in the filter | 143 | Normal, every year |
| **Total** | **794** | |

Four of the buckets that vanished also went through the new scale, and their 8 pounds of bucket fit in two parts. Here, they stayed with the vanished ones. If you put them in the weight of the bucket, you got 374 and 149, and that is right too. What matters is not counting them twice.

**62% of the honey that "evaporated" never existed.**

### What was tested and ruled out

| Idea | Test, only with the new scale | Result |
|---|---|---|
| Honey evaporates in the shed (Rosa) | Difference per bucket, by `days_in_shed` | 2.4 pounds up to 4 days and 2.4 with 5 or more. Time doesn't matter |
| Someone at the desk takes honey | Difference per bucket, by `received_by` | June 2.4, Pete 2.3, Rosa 2.4. It is the same for everyone |
| Some beekeepers are being cheated | Difference as a **percentage**, by `name` | It goes from 4.7% to 11.6%, but only because some deliver emptier buckets. Per bucket, it is the same |

The last row is a trap: as a percentage, Clara Whitman seems to lose more than twice as much as Leonard Hayes. Taking 2 from a bucket of 20 weighs more than taking 2 from one of 50.

## Question 2: how much honey was really lost?

Only what was in the five buckets: 157 pounds on the scale. Four of them went through the new scale, so the honey was about **149 pounds**. That is 1.4% of the season.

## Question 3: what about the bear?

Compare `buckets_evening` with `buckets_morning`, split by `fence`:

| Fence | Nights | Nights when a bucket vanished | Buckets gone |
|---|---|---|---|
| On | 123 | 0 | 0 |
| Off | 14 | 4 | 5 |

Buckets vanished on the nights of July 20, August 26, September 28 and October 5. On **none** of the nights with the fence on was a bucket missing.

Three independent sources agree:

1. **The shed count:** five buckets fewer, always with the fence off.
2. **Bottling:** five deliveries that never got there, all received before one of those nights.
3. **Dale, the neighbor:** found one chewed lid on the morning of July 21 and two more on September 29. Those are exactly the mornings when one and two buckets were missing. For the other two nights, there are only the first two sources: there, the bear is likely, but the confidence is lower.

The town joke was right, but the bear only explains **20%** of the difference. And notice the opposite: on 10 nights with the fence off, nothing vanished. A fence that is off is an opportunity, not a certainty.

## Question 4: what did June do?

### The honey went into the jars

Filter the 14 deliveries June changed. They add up to 568 pounds on the scale and 544 in the jars. The difference is 24 pounds, the expected size: bucket and wax. **All of them were bottled.**

Harold's 568 pounds are 72% of the difference, but that is a coincidence. They are two numbers of a similar size, with no connection to each other.

### What changed was the name

The field that changed is always `beekeeper`. The 14 deliveries are under the name of **Walt Perkins**. Compare the honey with the number of hives:

![Bars of pounds per hive in 2027: almost everyone between 34 and 47, June with 25 and Walt with 227](images/hives.png)

- **In Power BI:** `Pounds per hive = DIVIDE([Honey received], SUM(beekeepers[hives_2027]))`, with the season filtered
- **In Tableau:** `SUM([Unique weight]) / SUM([Hives 2027])`, with the season filtered

Walt had 22 hives in 2026 and only **3** in 2027. Even so, he shows up with 680 pounds. June has the same 26 hives as always, but her honey fell by almost half.

Give the 14 deliveries back to June, and both return to normal: she has 46.8 pounds per hive, and he has 37.3.

### The lid confirms it

The `mark` was written down at bottling, by another person, in another place. Walt's is the **windmill**. On the 14 changed deliveries, the lid had the **bell**, which is June's mark. The three deliveries of his that nobody changed have the windmill.

Another 5 deliveries in 2027 have a swapped lid, but they are spread among different people. (In Tableau, they only show up if there is a calculation in the worksheet.) Abe warned that this happens sometimes. Fourteen times, always the same two marks, is no accident.

Those are three independent pieces of evidence: the number of hives, the mark on the lid and what Walt said without noticing: "This year, I had almost nothing to take." The records say he took 17 buckets.

**June didn't take anyone's honey. She gave away her own.** Without the bucket, that is 550 pounds, worth about 2,200 dollars.

And she was wrong too. She changed the co-op's records without telling anyone, in a system everyone depends on. The intention was good, but whoever checks the accounts had no way of knowing.

## Question 5: what goes on the big screen?

![Model dashboard: a title with the conclusion, bars with the four parts, the difference per bucket month by month and the nights with the fence on and off](images/model-dashboard.png)

**What goes on it:** the four parts of the sum, the scale and the fence. They are the co-op's problems, and all of them can be fixed.

**What to say about June:** that the 14 deliveries were checked and that all of that honey is in the jars. That is enough to withdraw the accusation, which was public.

**What stays off it:** Walt's name and the reason for the changes. Before the meeting, someone talks with June and with Walt, in private. The record needs to be corrected or authorized, but nobody who is getting help should have to find that out from a big screen.

### Check your dashboard

- [ ] The title states the conclusion, not just "Difference in the 2027 season".
- [ ] The parts add up to 794, and you can see which one is the largest.
- [ ] The bars start at zero, and every number has its unit.
- [ ] No chart splits the difference by person without a need to.
- [ ] There is a line with what isn't known.
- [ ] Someone from outside understood it in one minute.

The weight of the duplicate deliveries disappears after the cleaning. To show it, use the number you wrote down before, in a text box or a card.

### Why Harold's dashboard was convincing

His numbers were **right**. 794 pounds were missing, June made 14 changes and they add up to 568. The mistake was in what the dashboard didn't show: it put two facts side by side and let the reader connect them. One question was enough to undo it: "Did the honey from those 14 deliveries reach the jars?"

## Model conclusion

> **The parts of the difference:** 366 pounds are the weight of the bucket, 128 are duplicate deliveries, 157 are buckets that vanished and 143 are wax in the filter. They add up to 794.
>
> **How I tested them:** the difference per bucket jumps in August and is the same at any weight. The duplicates have the same code. The vanished ones don't appear in bottling. The wax is the same size as in 2026.
>
> **Honey really lost:** about 149 pounds, in five buckets.
>
> **The bear:** the shed count, the bottling and the lids Dale found agree. Buckets only vanished with the fence off.
>
> **What June did:** she moved 14 of her deliveries to Walt, who lost 19 of his 22 hives. The hives, the lids and his own words agree. Not a single pound vanished because of it.
>
> **Harold's dashboard:** right facts, wrong connection.
>
> **What I corrected:** I combined the scales, cleaned the codes, removed four duplicate rows and subtracted 2 pounds from each bucket on the new scale. With that, the difference per bucket goes back to what it was in 2026.
>
> **Confidence:** high for the scale, the duplicates and the 14 deliveries. High that buckets vanished with the fence off. Medium to high for the bear in July and September, and medium on the other two nights: nobody saw it take a bucket.
>
> **What the data doesn't show:** why June didn't say anything, whether Walt knew and who else was near the shed on those four nights. The history also doesn't keep the old name on the deliveries.
>
> **What to change:** zero the scale with the empty bucket on it, reject repeated codes, put a battery on the fence and store the old value of every change. Off the big screen, I would keep Walt and June's reason.

## Epilogue

On Wednesday, Harold read the investigation twice. Then he put an empty bucket on the new scale. The display showed 2. He stood looking at that number for a long time.

That same afternoon, June went to Walt's house with a pie and told him everything. He listened in silence, among the empty hives in the yard. "I thought the system had made a mistake," he said. "I was going to give it back on Saturday." They both laughed, and the pie didn't last until dinner.

At the meeting, the new dashboard was on the big screen for one minute, and nobody needed an explanation. Harold asked to speak. He said he had shown the right numbers in the wrong way, and he apologized to June in front of everyone.

Then June asked to speak too. She told only her part: that she had changed records without telling anyone, and that it isn't done. And she proposed that the co-op have **a fund for anyone who loses their hives over the winter**, with rules and out in the open. It passed without a single vote against. She made the first contribution, this time with a receipt.

In the spring, Walt received 12 new hives. He painted a windmill on each one and, below it, a small bell.

The fence got a battery. The bear got a jar with its name on it, which Dale leaves by the creek, a long way from the shed. Every year, the lid comes back chewed.

## What to take away from this case

- **One total can hold several stories.** Before you look for someone to blame, separate the parts.
- **A constant difference points to the device.** Someone taking honey doesn't always take the same amount.
- **Two similar numbers may have no connection.** Look for the path that links one to the other.
- **Percentages mislead too.** A fixed error looks bigger for someone who delivers less.
- **A changed record calls for a question, not a verdict.** What changed, and who gained from it?
- **Showing is different from investigating.** A good dashboard answers one question at a time and says what it doesn't know.
- **Think about who is in the chart.** Some truths can be told in private.

Congratulations: you have finished the five Power BI and Tableau cases. In the next phase, the three tools work together.
