# Solution to Case 14

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The charts were made separately, so you can compare the shape and the numbers. If your number doesn't match, check the cleaning first, then the filters.

## Mission 1: tidy up

| Step | Rows |
|---|---|
| Old app | 1,675 |
| New app | 1,559 |
| Both together | 3,234 |
| Without the tests | **3,228** |

With the codes free of spaces and in capital letters, there are **40 people**. Without the cleaning, `P07`, `p07` and `P07` with a space would be three different participants.

## Mission 2: the town's list

![Bars for the top five before the cleaning: Dona Nair first, Evaldo second, and the others far behind](images/mission-2.png)

Dona Nair has 1,172,469 steps, and Evaldo has 1,045,204. This is the list the town saw. Third place, Ângela, has half of that. **Both** leaders are out of the ordinary, but the town only suspected one of them.

## Mission 3: the clean list

![Bars for the top five after the cleaning: Evaldo moves into first place](images/mission-3.png)

| | Submissions | Walks | Steps before | Steps after |
|---|---|---|---|---|
| Nair Lopes | 290 | 229 | 1,172,469 | 919,972 |
| Evaldo Pires | 120 | 118 | 1,045,204 | 1,040,562 |

Of the 104 duplicate submissions, 61 were Dona Nair's. She said so herself: she pressed "send" without knowing whether it had gone.

Now **Evaldo is in the lead**. It looks like he was right, and this is where many people would stop. But the cleaning only proved that her total was **inflated**, not that she lied. And nobody has looked at the new first place yet.

## Mission 4: is Dona Nair human?

| | Walks | Minutes per walk | Steps per minute |
|---|---|---|---|
| Everyone's average | 78.1 | 38.5 | 101.2 |
| Nair Lopes | **229** | 42.9 | 92.9 |
| Evaldo Pires | 118 | **77.2** | 106.2 |

The first column is per person. The other two are averages of all the walks.

Dona Nair's total comes from the **number** of walks: 4.1 a day. They have an ordinary duration, and her pace is even **slower** than everyone else's. It is exactly what you would expect from someone who delivers packed lunches on foot, up the hill, several times a day. Nothing impossible.

## Mission 5: what about when it rains?

Each number is the steps per rainy day divided by the steps per dry day. Someone with 0.50 walks half as much when it rains.

![Bars by person: almost everyone is well below 1 in the rain, except Evaldo and Regina](images/mission-5.png)

Dona Nair drops to 0.50. Only two people stand out:

- **Regina, with 1.13.** She walks on the treadmill. That explains it.
- **Evaldo, with 0.85.** He never mentioned a treadmill.

One clue on its own doesn't condemn anyone. If it did, Regina would go down with him.

## Mission 6: a limit you can move

![Two charts of the difference between the highest and the lowest pace: with a minimum of 0 minutes, Evaldo looks normal; with 60, his difference is zero](images/mission-6.png)

With the minimum at 0, Evaldo looks like someone who varies **a lot**, even more than the others. That is because the calculation mixes two kinds of walk. With the minimum at 60 minutes, everything changes:

| Person | Walks of 60 minutes or more | Lowest pace | Highest pace |
|---|---|---|---|
| Evaldo Pires | 44 | 120.0 | 120.0 |
| Nair Lopes | 8 | 99.0 | 113.9 |
| Davi Castro | 34 | 146.4 | 170.2 |
| Regina Alves | 9 | 100.4 | 115.3 |

There are 44 walks, all at **exactly 120 steps per minute**. Not 119, not 121. With the minimum at 120 minutes, only he is left.

Notice what did **not** work: looking for the **highest** pace. Davi and Bruna run at more than 135 steps per minute, and they are honest. What is strange isn't being fast, it is being **always the same**.

And be careful with small numbers. With the minimum at 45, Zilda has a difference of only 0.8, but that is 4 walks. It is a coincidence, not proof.

## Mission 7: from the summary to the details

![Two scatter plots of pace by date: Dona Nair's points are spread out, and Evaldo's form a straight line at 120, with a gap in May](images/mission-7.png)

Evaldo has two kinds of walk:

| | Walks | Duration | Pace |
|---|---|---|---|
| Early in the morning or at the end of the day | 74 | from 15 to 48 minutes | varies, from 89 to 105 |
| From mid-morning to early afternoon | 44 | from 130 to 179 minutes | always 120 |

- **The constant ones start on April 14.** In the first nine days of the challenge, there are none.
- **They happen every day**, rain or no rain, **except on May 11, 12 and 13**.
- **On those three days, Evaldo wasn't traveling or sick.** His normal walks are still there.

In Power BI, with the day number on the axis, April 14 is day 10, and the gap goes from 37 to 39.

If he really walked like that, why would only this kind of walk stop, and only on those three days?

## Mission 8: the fair ranking

Without the 44 constant walks, 808,680 steps go away:

| Place | Person | Steps |
|---|---|---|
| 1st | **Nair Lopes** | 919,972 |
| 2nd | Ângela Serra | 513,818 |
| 3rd | Davi Castro | 490,148 |
| 28th | Evaldo Pires | 231,882 |

**The hammock belongs to Dona Nair**, with 79% more than second place. And that is already without her duplicates.

The condition that describes these walks is the behavior, not the name:

- **In Power BI:** `CALCULATE([Total steps], FILTER(records, records[steps] <> 120 * records[minutes]))`
- **In Tableau:** `SUM(IF [Unique steps] <> 120 * [Duration] THEN [Unique steps] END)`

No other participant loses a single step with it.

**And the sealed evidence?** It is a repair ticket. The wall clock from the Hotel Farol arrived at the workshop on April 14 and was set to **120 beats per minute**. It left on May 11, in the morning, and came back at the end of the day on the 13th. Evaldo tied the counter to the **pendulum**. Each beat became a step.

And the normal walks on those three days? The rules also allowed recording with a phone. The counter was at the hotel, but the phone was still in his pocket.

The arrival date, the number of beats and the three days away were in the data before you opened the ticket.

## Model conclusion

> **Who deserves the hammock:** Dona Nair, with 919,972 steps.
>
> **Where her steps come from:** from 229 short walks, at an easy pace, which drop off in the rain. It is her job.
>
> **What the cleaning changed, and why it almost fooled me:** it removed 61 duplicate submissions and put Evaldo in first place. It seemed to prove him right.
>
> **What isn't human about the other one's steps:** 44 walks of more than two hours at exactly 120 steps per minute.
>
> **The days that confirmed the suspicion:** May 11, 12 and 13, when only these walks stopped.
>
> **What the data doesn't show:** nobody saw the counter on the pendulum, and the data doesn't say what Evaldo intended. Only the ticket explains how.
>
> **Confidence:** high that Dona Nair's steps are hers and that the constant ones don't come from a person. High for the clock, after the ticket.
>
> **What the next challenge should change:** reject duplicate submissions, use a list of codes instead of typing and look at walks with a constant pace.

## Epilogue

Evaldo read his own ticket out loud, down to the part about the little gadget. Then he spent a while listening to the clocks in the workshop.

"It started as a joke," he said. "I wanted to see if it would count. It did. By then I was already in second place."

On Saturday, he was the one who hung the hammock on Dona Nair's porch, and he apologized in front of the whole street. As a punishment, he offered to fix the church clock for free, after nine years without working. She accepted the apology, but found the punishment too small. "Tomorrow, at six, you're coming to deliver lunches with me."

He went. Halfway up the first hill, he sat down on the curb, out of breath. Dona Nair waited, sipping her coconut water.

The church clock started chiming again on a Friday, just in time for forró. Evaldo dances badly, but he dances. Sérgio, the mail carrier, swears he counted his steps: no two are alike.

## What to take away from this case

- **Clean before you judge, and in the right order.** First standardize, then remove the duplicates.
- **Inflated data isn't the same as cheating.** A phone with a bad signal is not a lie.
- **A high total calls for a question, not a verdict.** Find out where it comes from.
- **The strange thing isn't always the highest value.** Sometimes, it is the lack of variation.
- **Measure the accuser with the same ruler.** That is all Dona Nair asked for.
- **Check how many cases are behind each number.** A difference of zero in one walk is nothing. In 44, it is a confession.
