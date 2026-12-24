# Solution to Case 08

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The code below is one possible path. If yours reaches the same answers, it is also right. Run it in order, because each mission uses what came before.

## Mission 1: get to know the files

```python
import matplotlib.pyplot as plt
import pandas as pd

bills = pd.read_csv("bills.csv")
water_meter = pd.read_csv("water_meter.csv")
rain = pd.read_csv("rain.csv")
timer = pd.read_csv("timer.csv")
logbook = pd.read_csv("logbook.csv")
statements = pd.read_csv("statements.csv")

print(water_meter.shape)
print(bills)
print(timer)
```

```text
(1465, 2)
     month  cubic_meters
0  07/2026          23.4
1  08/2026          24.6
2  09/2026          24.1
3  10/2026          24.3
4  11/2026          48.9
   watering   time  minutes factory garden
0         1  03:00       30      on    off
1         2  06:00       30      on     on
```

There are 1,465 readings. There are three explanations to test:

| Who | Explanation |
|---|---|
| Odete | Anselmo takes the garden's water in his buckets |
| Bento | It rained less, and the hose was used more |
| Ivo | The water meter is faulty |

And a few details in the logbook that may or may not have to do with the bill: the timer's battery was low in October, the power went out on November 5, Bento planted lettuce on the 6th and a puddle appeared in bed 4.

## Mission 2: from the meter to the usage

```python
water_meter["date_time"] = pd.to_datetime(water_meter["date_time"], format="%m/%d/%Y %H:%M")
water_meter["usage"] = water_meter["reading"].diff()
water_meter["start"] = water_meter["date_time"] - pd.Timedelta(hours=1)
hours = water_meter.dropna(subset=["usage"]).copy()

print(len(water_meter), len(hours))
print(hours.head(7))
```

```text
1465 1464
            date_time  reading  usage               start
1 2026-10-01 01:00:00   183412    0.0 2026-10-01 00:00:00
2 2026-10-01 02:00:00   183412    0.0 2026-10-01 01:00:00
3 2026-10-01 03:00:00   183412    0.0 2026-10-01 02:00:00
4 2026-10-01 04:00:00   183412    0.0 2026-10-01 03:00:00
5 2026-10-01 05:00:00   183412    0.0 2026-10-01 04:00:00
6 2026-10-01 06:00:00   183412    0.0 2026-10-01 05:00:00
7 2026-10-01 07:00:00   184005  593.0 2026-10-01 06:00:00
```

Check the last row by hand: 184,005 − 183,412 = 593 liters, used between 6 and 7 a.m. That is the automatic watering.

The first reading is left out because there is no other before it. Without both, you can't know the usage.

## Mission 3: check the bill

```python
hours["month"] = hours["start"].dt.month
by_month = hours.groupby("month")["usage"].sum() / 1000
print(by_month.round(1))
```

```text
month
10    24.3
11    48.9
Name: usage, dtype: float64
```

The numbers match the bill: 24.3 and 48.9 cubic meters. **The water company charged for what the meter recorded.**

```python
bills.plot(x="month", y="cubic_meters", kind="bar", legend=False)
plt.title("The garden's water bill")
plt.xlabel("Month")
plt.ylabel("Cubic meters")
plt.show()
```

![Bar chart: four months near 24 cubic meters and November at 48.9](images/mission-3.png)

From July to October, the bill barely changes. November isn't a slightly higher month: it is something else.

> **The trap:** taking the month from `date_time` pushes the last hour of each month into the next one. November ends up with 48,855 liters instead of 48,880, and 25 liters show up in December. The difference is small here, but in the next missions the right hour matters a lot.

## Mission 4: on what day did it change?

```python
hours["day"] = hours["start"].dt.normalize()
by_day = hours.groupby("day")["usage"].sum()

by_day.plot()
plt.title("Garden water usage per day")
plt.xlabel("Day")
plt.ylabel("Liters")
plt.show()
```

![Line chart: daily usage stays below 1,000 liters, jumps on November 6 and jumps again on November 14](images/mission-4.png)

There are **two steps**, not a gradual rise. The numbers give the dates:

```python
print(by_day.loc[:"2026-11-05"].max())
print(by_day.loc["2026-11-04":"2026-11-16"])
```

```text
933.0
day
2026-11-04     931.0
2026-11-05     826.0
2026-11-06    1475.0
2026-11-07    1317.0
2026-11-08    1444.0
2026-11-09    1394.0
2026-11-10    1229.0
2026-11-11    1189.0
2026-11-12    1518.0
2026-11-13    1453.0
2026-11-14    1752.0
2026-11-15    2096.0
2026-11-16    2096.0
Name: usage, dtype: float64
```

Until November 5, no day went over 933 liters. The first jump is on **November 6**. The second begins on the **14th** and shows in full on the 15th.

Two steps suggest **two causes**. If you look for only one, you stop investigating halfway.

> **Read the axis:** in this chart, the vertical axis doesn't start at zero. It shows the dates well but exaggerates the size of the jumps. To compare sizes, use the numbers.

## Mission 5: at what times?

```python
hours["hour"] = hours["start"].dt.hour
hours["phase"] = "1. normal"
hours.loc[hours["day"] >= "2026-11-06", "phase"] = "2. first jump"
hours.loc[hours["day"] >= "2026-11-14", "phase"] = "3. second jump"

profile = hours.pivot_table(index="hour", columns="phase", values="usage", aggfunc="mean")
print(profile.round(0))
```

```text
phase  1. normal  2. first jump  3. second jump
hour                                           
0            0.0            0.0            24.0
1            0.0            0.0            25.0
2            0.0            0.0            24.0
3            0.0          597.0           623.0
4            0.0            0.0            25.0
5            0.0            0.0            25.0
6          600.0          598.0           619.0
7            0.0            0.0            25.0
8            5.0            5.0            38.0
9           13.0           12.0            33.0
10           9.0            0.0            38.0
11           0.0            0.0            26.0
12           0.0            0.0            26.0
13           0.0            0.0            26.0
14           0.0            0.0            26.0
15           8.0           12.0            38.0
16           9.0           15.0            33.0
17         141.0          138.0           162.0
18           0.0            0.0            26.0
19           0.0            0.0            26.0
20           0.0            0.0            26.0
21           0.0            0.0            26.0
22           0.0            0.0            26.0
23           0.0            0.0            26.0
```

```python
profile.plot()
plt.title("Average usage at each hour of the day")
plt.xlabel("Hour")
plt.ylabel("Liters")
plt.show()
```

![Line chart with three phases: a new peak at 3 a.m. from the second phase on and, in the third, a line that never returns to zero](images/mission-5.png)

Each phase leaves its own mark:

- **First jump:** a peak appears at **3 a.m.**, the same size as the 6 a.m. peak, close to 600 liters. The rest of the day doesn't change.
- **Second jump:** the **floor** rises. In the hours when the garden used to use nothing, about 25 liters now flow, day and night.

A peak keeps a schedule, like a machine. A floor that rises never stops, like a **leak**.

## Mission 6: what happened at that moment?

```python
waterings_at_3 = hours[(hours["hour"] == 3) & (hours["usage"] > 0)]
print(waterings_at_3["start"].min())

zero_hours = hours[hours["usage"] == 0]
print(zero_hours["start"].max())
```

```text
2026-11-06 03:00:00
2026-11-14 09:00:00
```

The first 3 a.m. watering was on **November 6**. The last hour without any usage began at 9 a.m. on **November 14**: from 10 a.m. on, the water never stopped again.

```python
logbook["day"] = pd.to_datetime(logbook["date"], format="%m/%d/%Y")

near_the_watering = logbook[(logbook["day"] >= "2026-11-04") & (logbook["day"] <= "2026-11-06")]
print(near_the_watering[["date", "time", "note"]])

near_the_leak = logbook[(logbook["day"] >= "2026-11-13") & (logbook["day"] <= "2026-11-17")]
print(near_the_leak[["date", "time", "note"]])
```

```text
          date   time                                                                               note
8   11/04/2026  05:15                                               Anselmo again, with the two buckets.
9   11/05/2026  16:20     The power was out in the neighborhood from 2 to 4 p.m. It came back by itself.
10  11/06/2026  17:55  Planted forty lettuce seedlings in bed 5. They're going to drink plenty of water.
          date   time                                                                       note
13  11/14/2026  10:15  Tomato work party: we drove eight iron stakes into bed 4. It looks great!
14  11/17/2026  16:40                     There's a puddle next to bed 4. Must be from the rain.
```

### The 3 a.m. watering

The pieces fit together:

1. The timer leaves the factory with **two** waterings turned on, at 3 and 6 a.m. When he installed it, Rui turned off the one at 3.
2. When the power goes out, it is the battery that keeps that setting. On October 13, Ivo wrote that it was low.
3. On November 5, the power was out from 2 to 4 p.m. That same night, at 3 a.m., the garden was watered.

The device **went back to its factory settings**. This also explains the beds that Bento found "soaked first thing in the morning" on the 9th.

> **The false lead:** Bento planted forty lettuce seedlings on November 6, of all days. The date fits, but the time doesn't: he planted them in the late afternoon, and the first 3 a.m. watering had already happened earlier that day. Besides, the extra water flows at 3 a.m., not at 5 p.m., when the hose is used. Mission 7 confirms it.

### The leak

On the 14th, at 10:15 a.m., Célia wrote that the work party had driven eight iron stakes into bed 4. That was the hour when the water stopped pausing. On the 17th, a puddle appeared right next to it. Could it be from the rain?

```python
rain["day"] = pd.to_datetime(rain["date"], format="%m/%d/%Y")
print(rain[(rain["day"] >= "2026-11-10") & (rain["day"] <= "2026-11-17")][["date", "millimeters"]])
```

```text
          date  millimeters
40  11/10/2026           11
41  11/11/2026            6
42  11/12/2026            0
43  11/13/2026            0
44  11/14/2026            0
45  11/15/2026            0
46  11/16/2026            0
47  11/17/2026            0
```

It hadn't rained for six days. Most likely, a stake pierced the pipe.

## Mission 7: test the other explanations

### Anselmo and the buckets

```python
sightings = logbook[logbook["volunteer"] == "Odete"]
hours["anselmo"] = hours["day"].isin(sightings["day"])

five_am = hours[hours["hour"] == 5]
print(five_am.groupby(["phase", "anselmo"]).agg(
    days=("usage", "count"),
    lowest=("usage", "min"),
    average=("usage", "mean"),
    highest=("usage", "max"),
).round(1))
```

```text
                        days  lowest  average  highest
phase          anselmo                                
1. normal      False      34     0.0      0.0      0.0
               True        2     0.0      0.0      0.0
2. first jump  False       7     0.0      0.0      0.0
               True        1     0.0      0.0      0.0
3. second jump False      15     0.0     24.5     28.0
               True        2    26.0     27.0     28.0
```

On the first three sightings, the meter recorded **zero** between 5 and 6 a.m. On the last two, it recorded 26 to 28 liters, within what the leak was already using on the other days. If two buckets had been filled there, there would be about 20 liters **more**.

There are two other pieces of evidence in his favor:

- **The order:** Odete was already seeing the buckets on October 26, and usage only rose on November 6.
- **The size:** two buckets a day, for 30 days, would come to 600 liters. The increase was more than 24,000.

> **The trap:** the average for the last group is 27.0 with Anselmo and 24.5 without him. It looks like a small difference, but the second average includes the 14th, when the leak hadn't started yet at 5 a.m. Look at the lowest and highest values too.

### The rain and the hose

```python
rain["month"] = rain["day"].dt.month
rain["rained"] = rain["millimeters"] > 0
print(rain.groupby("month")[["millimeters", "rained"]].sum())

hose = hours[hours["hour"] == 17].merge(rain[["day", "rained"]], on="day")
print(hose.groupby("month")["usage"].sum())
```

```text
       millimeters  rained
month                     
10              91       8
11             132      10
month
10    4437.0
11    4513.0
Name: usage, dtype: float64
```

Bento was mistaken: it rained **more** in November, 132 millimeters against 91. Usage at 5 p.m. rose by only 76 liters, and not even that came from the hose: since the 14th, that hour also includes the leak.

And the lettuce? Compare the dry days before and after the planting, without the days of the leak:

```python
dry = hose[(hose["rained"] == False) & (hose["day"] < "2026-11-14")]
print(dry.groupby("phase")["usage"].mean().round(0))
```

```text
phase
1. normal        196.0
2. first jump    222.0
Name: usage, dtype: float64
```

That is 26 liters more per dry day. The first jump was about 600 liters **a day**.

### The water meter

In October, with the garden closed, it recorded zero in every hour of the evening:

```python
nights = hours[(hours["hour"] >= 19) & (hours["month"] == 10)]
print(len(nights), nights["usage"].max())
```

```text
155 0.0
```

A device that makes up water wouldn't sit still for 155 evening hours only to start at 10 a.m. on the 14th. Ivo **saw it right and explained it wrong**: the needle was turning because water really was flowing. His account is one of the best pieces of evidence for the leak.

## Mission 8: measure each cause

```python
november = hours[hours["month"] == 11]
with_leak = november[november["start"] > zero_hours["start"].max()]

# From midnight to 3 a.m., nobody uses the garden: all that flows is the leak.
per_hour = with_leak[with_leak["hour"] < 3]["usage"].mean()
leak = per_hour * len(with_leak)

# At 3 a.m., subtract the leak, so as not to count the same water twice.
nights_with_leak = len(with_leak[with_leak["hour"] == 3])
watering = november[november["hour"] == 3]["usage"].sum() - per_hour * nights_with_leak

total = november["usage"].sum()
normal = total - watering - leak

parts = pd.DataFrame({
    "part": ["normal use", "3 a.m. watering", "leak"],
    "liters": [normal, watering, leak],
})
parts["of_total"] = (100 * parts["liters"] / total).round(1)

print(round(per_hour, 1), len(with_leak), nights_with_leak)
print(parts.round(0))
print(round(100 * watering / (watering + leak)))
```

```text
26.1 398 16
              part   liters  of_total
0       normal use  23567.0      48.0
1  3 a.m. watering  14940.0      31.0
2             leak  10373.0      21.0
59
```

```python
parts.plot(x="part", y="liters", kind="bar", legend=False, rot=0)
plt.title("Where November's water went")
plt.xlabel("")
plt.ylabel("Liters")
plt.show()
```

![Bar chart: normal use with about 23,600 liters, 3 a.m. watering with 14,900 and leak with 10,400](images/mission-8.png)

The leak used 26.1 liters an hour for 398 hours. Of the water wasted in November, **59% came from the 3 a.m. watering and 41% from the leak**. Normal use was 23.6 cubic meters, a little less than in October, which has one more day and had less rain.

> **Why do the causes add up to more than the increase?** Together, they used 25,313 liters, but the bill went up by 24,589. The difference, 724 liters, is how much normal use **fell** from October to November. Without the two causes, November's bill would have been lower than October's.

If your result came close to this, it is right. The average for the leak changes a little depending on the hours you choose.

> **The trap:** adding everything that flowed at 3 a.m. to the leak in every hour counts 417 liters twice.

### And in December?

```python
watering_per_day = watering / len(november[(november["hour"] == 3) & (november["usage"] > 0)])
print(round(31 * watering_per_day / 1000, 1))
print(round(31 * 24 * per_hour / 1000, 1))
```

```text
18.5
19.4
```

**The order flips.** In a full month, the watering would use 18.5 cubic meters, and the leak, 19.4. In November, the leak weighed less only because it started later.

For Célia, the good news is that the watering costs almost nothing to fix: just turn off the one at 3 a.m. and replace the battery. The repair money should go to the pipe.

## Model conclusion

> **Why usage doubled:** because of two causes combined. The timer went back to its factory settings and started watering at 3 a.m. too. Eight days later, a constant leak began.
>
> **Evidence:** the first 3 a.m. watering was on November 6, the night after the power cut, with the device's battery low. The last hour without usage began at 9 a.m. on the 14th, just before the note about the stakes in bed 4, where a puddle appeared even though it hadn't rained.
>
> **How much each cause contributed:** about 14.9 cubic meters from the watering and 10.4 from the leak, or 59% and 41% of the waste.
>
> **About Anselmo:** nothing suggests that he took water from the garden. The meter didn't record the buckets on any of the five days, and the sightings began before the increase.
>
> **Explanations ruled out:** it rained more in November, not less. The lettuce was planted after the first 3 a.m. watering. The meter was working: it recorded zero on every evening in October.
>
> **What the data does not show:** the meter says how much and when, but not **where**. The hole in bed 4 is a strong suspicion, to be confirmed by digging. The tables also don't say what was in the buckets or why Anselmo didn't want to talk.
>
> **Confidence:** high on the dates, times and liters. High on the cause of the watering, which can be confirmed by looking at the device. Medium to high on the cause of the leak, until someone sees the pipe.
>
> **What to fix first:** turn off the 3 a.m. watering and replace the battery today. Spend the money on the pipe, which would use 19.4 cubic meters in December.
>
> **About the gate:** locking it wouldn't save a single liter.

## Epilogue

On Saturday, the meeting began at bed 4, with a shovel. Half a meter down, the tip of a stake had gone right through the pipe. Célia was the first to laugh: the stake was hers.

Rui had already replaced the battery. That left the vote on the gate, and nobody raised a hand.

It was Rosa who spoke, on her first visit since her illness. She wanted to thank whoever had taken care of the seedlings in bed 2. Everyone looked at each other. Anselmo looked at the ground.

At home, he collects rainwater in a barrel. When he heard that his neighbor was ill in bed, he started bringing two buckets, before sunrise, so nobody would see. He was afraid the seedlings wouldn't make it, and he didn't want Rosa to hear about it from someone else.

"It was supposed to be a surprise," he explained.

Odete was the first to stand up. She apologized in front of everyone and asked if he needed help with the second bucket. In the logbook, on Monday, her handwriting read: "05:10. Anselmo and I, two buckets. Lovely conversation."

The gate is still open.

## What to take away from this case

- **An increase can have more than one cause.** Two steps in the chart called for two explanations.
- **A total hides the rhythm.** The monthly bill said "doubled". It was the time of day that showed what had happened.
- **Look at what should be zero.** The leak only became clear in the hours when nobody was using water.
- **People can see something right and explain it wrong.** Ivo and Odete reported true facts. It was their conclusions that didn't hold up.
- **Compare sizes before accusing anyone.** Twenty liters don't explain 24,000.
- **What has weighed most so far may not be what will weigh most.** To decide on the repair, look ahead.
- **Silence is not a confession.** Anselmo had a secret, and it was a kindness.
