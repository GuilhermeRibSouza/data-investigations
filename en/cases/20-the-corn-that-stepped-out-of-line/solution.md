# Solution to Case 20

> **Stop here if you haven't written your conclusion yet.** This file tells the ending.

This is one possible path, not the only one. The code follows the order of the questions, and each block uses what came before.

**Summary:** these are three stories mixed together. **Nine** fields went crooked during a real geomagnetic storm, which disrupted GPS on May 10 and 11, 2024. **Eight** have the defect of tractor 2, whose antenna came back crooked from the workshop, and two of them are in both groups. **One** was steered off on purpose, to spare some nests. None of the 16 went crooked because of carelessness by Cody.

## First, get to know the data

```python
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

database = sqlite3.connect("case20.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

strips = pd.read_sql("SELECT * FROM strips", database, parse_dates=["start_utc", "end_utc"])
print("Repeated rows:", strips.duplicated().sum())
strips = strips.drop_duplicates()

crooked = pd.read_sql("""
    SELECT f.field, f.owner, f.discount_requested AS discount,
           ROUND(AVG(ABS(m.deviation_cm)), 1) AS average_deviation,
           ROUND(AVG(m.deviation_cm), 1) AS with_sign
    FROM fields AS f
    JOIN measurements AS m ON m.field = f.field
    GROUP BY f.field
    HAVING AVG(ABS(m.deviation_cm)) > 10
""", database)
print(len(crooked), "crooked fields,", int(crooked["discount"].sum()), "dollars")
```

```text
Repeated rows: 14
16 crooked fields, 9060 dollars
```

The numbers match the ones in the guide. Now, the time. The tractor records in UTC, and the schedule uses Kearney time. Python knows the difference:

```python
print(pd.Timestamp("2024-05-10 20:00", tz="UTC").tz_convert("America/Chicago"))
```

```text
2024-05-10 15:00:00-05:00
```

Kearney follows Central Time, the same as Chicago. In April and May, **daylight saving time** applies, and the difference is five hours, not six. (Western Nebraska uses another time zone. If you only looked up the state, it was worth checking the city.)

## Question 1: what made the fields crooked?

### Who planted, with what and when

```python
strips["start"] = strips["start_utc"] - pd.Timedelta(hours=5)
strips["end"] = strips["end_utc"] - pd.Timedelta(hours=5)


def shift_of(moment):
    """The day and the shift a moment belongs to. The night goes past midnight."""
    since_seven = moment - pd.Timedelta(hours=7)
    shift = ["morning", "afternoon", "night", None][since_seven.hour // 6]
    return since_seven.strftime("%Y-%m-%d"), shift


schedule = pd.read_sql("SELECT * FROM schedule", database)
schedule["operator"] = schedule["operator"].str.strip().str.title()

fields = strips.groupby("field").agg(tractor=("tractor", "first"), start=("start", "min"), end=("end", "max")).reset_index()
fields["day"] = [shift_of(s)[0] for s in fields["start"]]
fields["shift"] = [shift_of(s)[1] for s in fields["start"]]
fields = fields.merge(schedule, on=["day", "shift", "tractor"], how="left")
print("Fields without an operator:", fields["operator"].isna().sum())

crooked = crooked.merge(fields, on="field").sort_values("start")
print(crooked[["field", "tractor", "operator", "start", "average_deviation", "with_sign"]].to_string(index=False))
```

```text
Fields without an operator: 0
field  tractor operator               start  average_deviation  with_sign
  F23        2   Marcus 2024-05-03 13:10:00               18.0       18.0
  F27        2     Lena 2024-05-04 13:09:00               18.4       18.4
  F04        2     Cody 2024-05-06 13:10:00               18.1       18.1
  F14        2     Lena 2024-05-10 13:09:00               25.9       20.3
  F28        1     Cody 2024-05-10 13:18:00               18.9       -1.2
  F33        3   Marcus 2024-05-10 13:18:00               19.0       -8.8
  F19        3     Cody 2024-05-10 19:15:00               26.0        6.2
  F67        2   Marcus 2024-05-11 07:14:00               28.1        9.2
  F32        1     Cody 2024-05-11 07:15:00               25.7       -5.1
  F12        3     Lena 2024-05-11 07:19:00               25.3       -6.7
  F10        3     Cody 2024-05-11 13:09:00               26.6       -9.4
  F16        1   Marcus 2024-05-11 13:10:00               18.0      -10.2
  F03        2     Lena 2024-05-13 13:13:00               18.2       18.2
  F02        2   Marcus 2024-05-15 13:15:00               18.2       18.2
  F69        1     Cody 2024-05-16 07:20:00               12.0       -2.9
  F63        2     Cody 2024-05-17 07:08:00               17.8       17.8
```

With the right time, **every** field finds its operator. That is a good sign that the conversion is correct.

### Two ways to step out of line

Compare the deviation with and without the sign. In some fields, the two numbers are equal: the row always comes out to the **same side**. In others, the average with the sign is much smaller: the row **wobbles**. A drawing shows it better:

```python
measurements = pd.read_sql("SELECT * FROM measurements", database)

examples = {"F23": "shifts", "F19": "wobbles", "F69": "swerves at three points"}
fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=False)
for axis, (field, manner) in zip(axes, examples.items()):
    for strip, row in measurements[measurements["field"] == field].groupby("strip"):
        axis.plot(row["point_m"], row["deviation_cm"], color="steelblue", alpha=0.6)
    axis.axhline(0, color="black", linewidth=0.8)
    axis.set_ylim(-220, 220)
    axis.set_title(f"{field}: {manner}")
    axis.set_xlabel("Meters from the start")
axes[0].set_ylabel("Deviation (cm)")
plt.show()
```

![Three fields: in the first, the rows are straight, a little above zero; in the second, they wobble to both sides; in the third, they are straight, except for three big curves](images/three-ways.png)

These are three different drawings, and that already suggests three causes. To measure each one, use two numbers per strip: the **side** (the average with the sign) and the **wobble** (the standard deviation, which tells how spread out the points are):

```python
per_strip = measurements.groupby(["field", "strip"])["deviation_cm"].agg(side="mean", wobble="std").reset_index()
per_strip = per_strip.merge(strips, on=["field", "strip"]).merge(fields[["field", "operator"]], on="field")

print("Biggest wobble of tractor 4, without GPS:", round(per_strip.loc[per_strip["tractor"] == 4, "wobble"].max(), 1))
wobbling = per_strip[per_strip["wobble"] > 12]
print(wobbling.groupby(wobbling["start"].dt.strftime("%Y-%m-%d"))["field"].agg(["nunique", "size"]))
weekend = wobbling[wobbling["start"] < "2024-05-12"]
print("First:", weekend["start"].min(), "| last:", weekend["start"].max())
```

```text
Biggest wobble of tractor 4, without GPS: 8.3
            nunique  size
start                    
2024-05-10        4    31
2024-05-11        6    54
2024-05-16        1     3
First: 2024-05-10 15:12:00 | last: 2024-05-11 17:41:00
```

The limit of 12 is above everything tractor 4 does at the wheel. The strong wobble only shows up at two times: **from the afternoon of Friday, May 10, to the late afternoon of Saturday**, in nine fields (the Friday night one goes past midnight and counts on both days), and in three strips of a field from the 16th.

### Cause 1: the weekend when everything wobbled

The four squares from Case 19, with the tractor in the suspect's place:

```python
first, last = weekend["start"].min(), weekend["start"].max()
window = per_strip[per_strip["start"].between(first, last)]
print(window.groupby(["tractor", "steering"]).agg(strips=("strip", "size"), wobble=("wobble", "mean")).round(1))
print(window[window["steering"] == "automatic"].groupby("operator").agg(fields=("field", "nunique"), wobble=("wobble", "mean")).round(1))
```

```text
                   strips  wobble
tractor steering                 
1       automatic      26    29.7
        manual          4     5.6
2       automatic      19    30.3
3       automatic      43    24.3
4       manual         18     4.8
          fields  wobble
operator                
Cody           4    27.7
Lena           2    25.9
Marcus         3    27.2
```

- **All three tractors with GPS** wobbled, with **three** different **operators**.
- **Tractor 4**, without GPS, planted straight during the same hours.
- **Marcus**, on Saturday afternoon, turned off the autopilot in the middle of the field. From strip 8 on, the row goes straight again.
- **In the three fields of Friday afternoon**, the first strips came out straight and the next ones, crooked. The operator, the tractor and the field were the same. Only the time changed.

What failed was the GPS, in all the tractors at the same time. A cause like that isn't in the co-op: it is time to leave the data (Question 3).

### Cause 2: the tractor that walks sideways

```python
automatic = per_strip[per_strip["steering"] == "automatic"].copy()
automatic["after"] = automatic["start"] >= "2024-05-03"
normal = automatic[~automatic["start"].between(first, last)]
print(normal.groupby(["tractor", "after"])["side"].agg(["mean", "min", "max", "size"]).round(1))
```

```text
               mean   min   max  size
tractor after                        
1       False  -0.1  -1.2   2.1   108
        True    0.0  -1.8   1.5   146
2       False   0.0  -1.1   1.2    84
        True   18.1  17.0  19.1    77
3       False   0.0  -1.4   1.0    96
        True   -0.0  -1.2   1.5   173
```

Tractor 2 went straight until the night of May 2. From the afternoon of the 3rd on, it always comes out some **18 centimeters to the right**, with all three operators. On the morning of the 3rd, it had a service, with a cab wash. Hank, the mechanic, says that "what sits on top of the cab came off and went back in its place". The guide says what sits there: **the GPS antenna**. If it goes back out of place, the tractor thinks it is at one point when it is at another, right beside it.

Judy Keller confirms it by another path. The tractor goes back and forth. Since the error is always to **its** right, one pass moves away from its neighbor and the next one moves closer: a wide gap, a narrow one, a wide one.

There are six fields with this defect alone, and two more from the weekend. In Friday's, the strips planted before the wobble began were already 18 centimeters off:

```python
both = crooked.loc[(crooked["tractor"] == 2) & crooked["day"].isin(["2024-05-10", "2024-05-11"]), "field"]
print(per_strip[per_strip["field"].isin(both)].groupby(["field", per_strip["wobble"] > 12])["side"].agg(["mean", "size"]).round(1))
```

```text
              mean  size
field wobble            
F14   False   18.4     5
      True    21.7     7
F67   True     9.2    12
```

In Saturday's, there is no calm strip to compare. The conclusion rests on what the tractor did before and after that day. If you put that field under the storm alone and explained why, that counts too: 210 dollars move from the workshop to the fund.

### What was tested and ruled out

- **The wind.** The windiest days were April 30, May 6 and May 15, and only tractor 2 was off on them. On May 10 and 11, the wind was light.
- **The GPS software**, updated on tractor 3 on April 29. It planted straight for more than a week after that.
- **The tire on tractor 1**, replaced on May 9. The next morning, the tractor planted straight.
- **The night.** There were many nights of planting, and only one came out crooked.

## Question 2: is Ruth's count right?

She used the time each field was finished, "from the tractor log", and checked who was working that shift. Redo the count the way she did it, **without** converting the time:

```python
def names_on_shift(moment):
    day, shift = shift_of(moment)
    return schedule.loc[(schedule["day"] == day) & (schedule["shift"] == shift), "operator"].tolist()


end_utc = strips.groupby("field")["end_utc"].max()
ruths = [names_on_shift(end_utc[field]) for field in crooked["field"]]
print("Cody's name comes up in", sum("Cody" in names for names in ruths), "| nobody on the shift:", sum(not names for names in ruths))
print("Who really planted:", crooked["operator"].value_counts().to_dict())
correct = sum("Cody" in names and operator == "Cody" for names, operator in zip(ruths, crooked["operator"]))
print("Of the fields Ruth gave to Cody, really his:", correct)
```

```text
Cody's name comes up in 10 | nobody on the shift: 4
Who really planted: {'Cody': 7, 'Marcus': 5, 'Lena': 4}
Of the fields Ruth gave to Cody, really his: 2
```

Her number comes out again: 10. But there are two mistakes. The time was in UTC, five hours ahead, and that pushed each field to the **next** shift. And she counted who was working the shift, without looking at the tractor. Cody almost always works the night, and so he inherited the afternoon fields. The fields with "nobody", which she found odd, were the warning that the time was wrong.

In fact, Cody planted **seven** of the 16, and only two of them were on Ruth's list. That is still more than the others. What does it prove? Compare the ordinary days:

```python
fields["crooked"] = fields["field"].isin(crooked["field"])
friday_and_saturday = fields["day"].isin(["2024-05-10", "2024-05-11"])
antenna = (fields["tractor"] == 2) & (fields["start"] >= "2024-05-03")
print(fields[~friday_and_saturday & ~antenna].groupby("operator")["crooked"].agg(["size", "sum"]))
print(fields[friday_and_saturday].groupby("operator").size())
```

```text
          size  sum
operator           
Cody        16    1
Earl         5    0
Lena        16    0
Marcus      16    0
operator
Cody      4
Earl      2
Lena      3
Marcus    4
dtype: int64
```

Outside the weekend and tractor 2, Cody planted 16 fields, and only **one** came out crooked: the Millers'. He comes up more because he worked **four shifts** that weekend.

**And the break to photograph the sky?** The log confirms the 35 minutes. But the field was already wobbling **before** it:

```python
night = per_strip[per_strip["start"].between("2024-05-10 19:00", "2024-05-11 01:00")]
print(night[["strip", "start", "end", "wobble"]].round(1).to_string(index=False))
```

```text
 strip               start                 end  wobble
     1 2024-05-10 19:15:00 2024-05-10 19:40:00    37.0
     2 2024-05-10 19:41:00 2024-05-10 20:04:00    23.6
     3 2024-05-10 20:05:00 2024-05-10 20:29:00    23.8
     4 2024-05-10 20:30:00 2024-05-10 20:55:00    29.4
     5 2024-05-10 20:56:00 2024-05-10 21:20:00    24.3
     6 2024-05-10 21:21:00 2024-05-10 21:45:00    29.7
     7 2024-05-10 22:21:00 2024-05-10 22:44:00    32.9
     8 2024-05-10 22:45:00 2024-05-10 23:09:00    31.6
     9 2024-05-10 23:10:00 2024-05-10 23:35:00    25.6
    10 2024-05-10 23:36:00 2024-05-11 00:01:00    22.8
    11 2024-05-11 00:02:00 2024-05-11 00:26:00    25.7
    12 2024-05-11 00:27:00 2024-05-11 00:50:00    26.7
```

## Question 3: what happened outside the co-op?

The clues: bad GPS in all the tractors, May 10 and 11, 2024, Nebraska and a pink sky. A search such as `tractors GPS Nebraska May 10 2024` leads to the **geomagnetic storm** of May 2024, the strongest in some 20 years. An eruption on the Sun throws out particles that stir up the magnetic field and the upper atmosphere of the Earth, which the satellite signals pass through.

| What you need to confirm | Source |
|---|---|
| The storm reached the highest level, G5, on May 10, at 18:54 in New York, or **17:54 in Kearney** | [NOAA](https://www.spaceweather.gov/news/g5-conditions-observed), a U.S. government agency |
| Tractors lost GPS and stopped, including in Nebraska | [404 Media](https://www.404media.co/solar-storm-knocks-out-tractor-gps-systems-during-peak-planting-season) |
| Without steady GPS, the tractors lurched as if they were possessed, and many operators took the wheel or stopped | [Space.com](https://www.space.com/the-universe/sun/wonky-row-crops-and-possessed-tractors-the-surprising-impact-of-solar-storms-on-modern-farming) |
| The aurora was seen in Nebraska on Friday night | [News Channel Nebraska](https://northeast.newschannelnebraska.com/story/50773479/northern-lights-shine-throughout-nebraska-on-friday-night-chance-on-saturday) |

Cody's sky was an **aurora**. The photo that looked like proof of carelessness was, in fact, a clue to the cause.

### The official measurement

The **Kp index**, from the German research center GFZ, measures how disturbed the planet's magnetic field is, from 0 to 9, every three hours, in UTC. The file has every year since 1932:

```python
KP = "https://kp.gfz.de/app/files/Kp_ap_since_1932.txt"
names = ["year", "month", "day", "hour", "middle", "days", "days_middle", "kp", "ap", "definitive"]
kp = pd.read_csv(KP, sep=r"\s+", comment="#", names=names)
kp = kp[(kp["year"] == 2024) & kp["month"].isin([4, 5])]
kp["block"] = pd.to_datetime(dict(year=kp["year"], month=kp["month"], day=kp["day"], hour=kp["hour"].astype(int)))

with_kp = per_strip.copy()
with_kp["block"] = with_kp["start_utc"].dt.floor("3h")
with_kp = with_kp.merge(kp[["block", "kp"]], on="block")
with_kp = with_kp[(with_kp["steering"] == "automatic")]
with_kp["level"] = pd.cut(with_kp["kp"], [-1, 5, 8, 9], labels=["up to 5", "5 to 8", "above 8"])
print(with_kp.groupby("level", observed=True)["wobble"].agg(["size", "mean", "max"]).round(1))
```

```text
         size  mean   max
level                    
up to 5   649   1.5   2.7
5 to 8     39  13.8  41.7
above 8    84  22.7  51.1
```

`pd.cut` separates the values into levels. You could also filter one at a time. (If the site doesn't open, `reserve-measurement.csv` has the same index, with semicolons.)

Above 8, almost everything wobbles. Up to 5, nothing. In between, there is a bit of everything, and it is worth a closer look:

```python
between = with_kp[with_kp["kp"].between(5, 8)]
print(between.groupby([between["start"].dt.strftime("%Y-%m-%d"), "kp"])["wobble"].agg(["size", "mean"]).round(1))
```

```text
                  size  mean
start      kp               
2024-05-10 7.667    10   1.6
2024-05-11 7.667    19  26.5
2024-05-17 5.333    10   1.7
```

On the morning of the 10th, the index was already at 7.7, and the tractors planted straight. On Saturday, with the same value, they wobbled. **What the measurement shows:** there was a huge disturbance, right on that weekend. **What it doesn't show:** the time the GPS failed in Kearney. The Kp is a single number for the whole planet, and each place feels the storm at a different moment. What gives the local time is the strips themselves.

This matches another report: a farm GPS company in Iowa, the state next door, said that its customers' calls were concentrated between 15:00 and 19:00 that Friday, according to the news site Iowa Capital Dispatch. Here, the wobble starts shortly after 15:00.

## Question 4: the field Cody won't talk about

```python
miller = crooked.loc[crooked["owner"] == "Miller", "field"].iloc[0]
print(fields.loc[fields["field"] == miller, ["field", "tractor", "operator", "start"]].to_string(index=False))
the_millers = per_strip[per_strip["field"] == miller].copy()
the_millers["minutes"] = (the_millers["end"] - the_millers["start"]).dt.total_seconds() / 60
print(the_millers[["strip", "steering", "minutes", "wobble"]].round(1).to_string(index=False))
print(measurements[(measurements["field"] == miller) & (measurements["deviation_cm"].abs() > 50)].to_string(index=False))
```

```text
field  tractor operator               start
  F69        1     Cody 2024-05-16 07:20:00
 strip  steering  minutes  wobble
     1 automatic     24.0     1.2
     2 automatic     24.0     1.3
     3 automatic     25.0     1.6
     4    manual     30.0    71.6
     5    manual     30.0    63.0
     6 automatic     24.0     2.0
     7 automatic     25.0     1.5
     8 automatic     23.0     1.4
     9    manual     30.0    73.9
    10 automatic     23.0     1.4
    11 automatic     25.0     1.3
    12 automatic     25.0     1.8
field  strip  point_m  deviation_cm
  F69      4      100        -105.9
  F69      4      150        -189.8
  F69      4      200        -105.0
  F69      5      250         -94.1
  F69      5      300        -169.9
  F69      5      350         -91.8
  F69      9      150         109.0
  F69      9      200         198.5
  F69      9      250         107.9
```

The Millers' field was planted on the 16th, well after the storm, with tractor 1, which has no defect. Nine strips are perfect. In the other three, Cody **took the wheel**, went slower and made a curve of up to two meters around **one point**. Someone who is distracted doesn't go wrong like that, three times, and then return to the line.

Nora, age 10, tells the rest without knowing it: in May, a killdeer was dragging itself around there, faking a broken wing. The killdeer is a kind of plover that nests **on the ground**, even in plowed fields. When someone gets close, it [pretends to be hurt](https://www.audubon.org/birds/killdeer) to lead the danger away from the eggs. It usually lays four, and they take 24 to 28 days to hatch. Three swerves, eleven chicks in June: it adds up.

**The two independent pieces of evidence:** the tractor, which recorded the wheel and the delay, and Nora, who saw the bird. The drone confirms the shape of the curves. **What is missing:** nobody saw Cody swerve, and only he can say why. Confidence is high, but the conversation with him comes before the meeting.

## Question 5: who pays?

```python
def cause(row):
    that_weekend = row["day"] in ("2024-05-10", "2024-05-11")
    if row["owner"] == "Miller":
        return "nests"
    if row["tractor"] == 2:
        return "antenna and storm" if that_weekend else "antenna"
    return "storm"


crooked["cause"] = crooked.apply(cause, axis=1)
summary = crooked.groupby("cause")["discount"].agg(["size", "sum"]).astype(int)
print(summary)

half = summary.loc["antenna and storm", "sum"] / 2
print("Emergency fund:", summary.loc["storm", "sum"] + half)
print("Workshop:", summary.loc["antenna", "sum"] + half)
print("To be decided:", summary.loc["nests", "sum"], "| Total:", summary["sum"].sum())
```

```text
                   size   sum
cause                        
antenna               6  3780
antenna and storm     2  1120
nests                 1   520
storm                 7  3640
Emergency fund: 4200.0
Workshop: 4340.0
To be decided: 520 | Total: 9060
```

| Who | How much | Why |
|---|---|---|
| Emergency fund | 4,200 dollars | Nobody on the team had a way to avoid the storm |
| Workshop | 4,340 dollars | The antenna went out of place during the service, within the 90-day warranty |
| To be decided by the management | 520 dollars | The Millers' field: it wasn't a mistake, but Cody didn't tell anyone |
| Cody's bonus | 0 | No field came out crooked because of his carelessness |

Eight fields have the antenna defect. Two are in both groups, and each cause pays half.

> **Be fair to everyone.** Hank said the tractors left "driving in a straight line", and it is true: straight, and to the side. He didn't lie, he just didn't check where the line was. And Cody **should** have spoken up about the nests. Protecting the bird was good. Keeping quiet left others to explain the bill.

### What goes on the wall, and what doesn't

- **Goes:** the storm, the antenna, the amount of each part and the outside source. The Millers' field appears only as "in talks with the owner".
- **Doesn't go:** Ruth's first count, the nests, Cody's silence or the mechanic's name.
- **Before, in private:** with Cody, about the nests. With the Millers, who may not even want the discount. With the workshop, which should hear from the co-op, not from a wall, that the antenna is crooked.

![Model dashboard: a title with the finding, a chart with each field's deviation by planting date, colored by cause, bars with the amount of each cause, and the source](images/model-dashboard.png)

### Check your dashboard

- [ ] The title says what you found out.
- [ ] The parts add up to 9,060 dollars.
- [ ] The two fields with two causes weren't counted twice.
- [ ] The outside source appears.
- [ ] Nobody is exposed without need, not even by a color or a legend.
- [ ] Someone from outside understood the message in one minute.

## Model conclusion

> **The causes:** geomagnetic storm, seven fields; tractor 2's antenna, six; both together, two; swerving around nests, one. That makes 16.
>
> **How I told them apart:** by the shape. The antenna shifts to the same side, the storm wobbles, and a nest makes a curve at a single point.
>
> **Ruth's count:** it used universal time as if it were local and didn't look at the tractor. Seven fields are Cody's, not 10.
>
> **What happened outside:** the storm of May 10 and 11, 2024 (NOAA and 404 Media).
>
> **The official measurement:** the Kp index reached 9, the maximum. It doesn't show the time of the failure in Kearney.
>
> **The Millers' field:** three swerves at the wheel, confirmed by the tractor, and a bird pretending to be hurt, told by Nora.
>
> **What I ruled out:** wind, tractor 3's software, tractor 1's tire and planting at night.
>
> **Who pays:** fund, 4,200; workshop, 4,340; to be decided, 520. Total: 9,060 dollars.
>
> **What I corrected:** 14 repeated rows, the names in the schedule and the time zone. After that, every field found its operator.
>
> **My confidence:** high for the storm and the antenna. High for the swerve, and medium for the reason, until Cody talks.
>
> **What the data doesn't show:** how much corn each field really lost.
>
> **What to change:** check the antenna after each service, follow the solar storm alerts and have a simple way to report swerves.

## What is real and what was made up

| Real | Made up |
|---|---|
| Kearney, the storm, the aurora in Nebraska and the GPS failure in tractors | The co-op, the people, the fields and the contract |
| The Kp index, from [GFZ](https://kp.gfz.de/) (CC BY 4.0 license) | The size of the deviations and the exact time the GPS failed and came back |
| The behavior of the killdeer | The Millers' field, the nests and the eleven chicks |

In real life, many farmers stopped planting when they saw the GPS fail, and the effect varied from place to place.

The sources were checked in December 2026. If any address changes, search for the name of the institution and the date.

## Epilogue

Cody talked on Wednesday, in the shed, after Ruth closed the door. There were three nests. He had climbed down from the tractor to make sure. "I thought that, if I told anyone, someone would drive over them", he said. "Or laugh."

Ruth didn't laugh. She opened the contract, crossed out "tell the management" and wrote, above it, "tell the management, **who won't laugh**".

On Thursday, the owners looked at the dashboard in silence. The workshop had already promised to pay its part and put the antenna back, this time with a tape measure. When the Millers' turn came, Nora's father asked for the floor and withdrew the discount request. Nora asked for the floor right after, to announce the names of the eleven chicks.

The photo Cody took that Friday became the cover of the co-op's calendar: the tractor standing still, the pink sky and, if you look closely, a row of corn that steps a little out of line. The month of May went to the chicks.

## What to take from this case

- **The same symptom can have different causes.** "Crooked" was a single word for three stories.
- **Look at the shape, not just the size.** Shifting, wobbling and swerving have similar averages.
- **Check the time zone before accusing someone.** Five hours changed the name of the culprit.
- **What doesn't fit is a warning.** The fields with "nobody" showed the mistake in the count.
- **Whoever comes up most may just have worked more.**
- **An official measurement confirms the event, not your case.** Join the two ends.
- **Silence isn't a confession.** Sometimes, it is someone protecting a nest.

This was the last exam of this stage. You got here by joining tables, cleaning records, drawing charts and leaving the data when it ran out. That is how you investigate.
