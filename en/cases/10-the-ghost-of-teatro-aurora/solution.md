# Solution to Case 10

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

This is one possible path, not the only one. The code follows the order of the questions, and each block uses what came before it.

**Summary:** there isn't one ghost, but three stories that have nothing to do with each other. A machine plays, a sensor gets the math wrong and a person practices in secret.

## Question 1: why does the piano play by itself?

### Joining the three sound files

```python
import matplotlib.pyplot as plt
import pandas as pd

september = pd.read_csv("sound_september.csv")
october = pd.read_csv("sound_october.csv").rename(
    columns={"began": "start", "finished": "end", "sound": "type"})
november = pd.read_csv("sound_november.csv").rename(columns={"date_time": "start"})

date_format = "%Y-%m-%d %H:%M"
for table in [september, october]:
    table["duration"] = (pd.to_datetime(table["end"], format=date_format)
                         - pd.to_datetime(table["start"], format=date_format))
november["duration"] = november["duration_min"] * pd.Timedelta(minutes=1)

columns = ["start", "duration", "type", "volume_db"]
sounds = pd.concat([september[columns], october[columns], november[columns]], ignore_index=True)
sounds["start"] = pd.to_datetime(sounds["start"], format=date_format)
sounds["type"] = sounds["type"].str.lower()

print(len(sounds), len(sounds.drop_duplicates()))
sounds = sounds.drop_duplicates()
```

```text
255 234
```

There are 21 repeated rows. Some came from the dropped connection, and some from October 31, which is in **two files**. Those only show up as repeats after the three months are written the same way.

### The nights with music

A shift starts at 22:00 and ends at 06:00. To put the early hours on the right night, go back 12 hours before taking the day:

```python
hour = sounds["start"].dt.hour
nightly = sounds[(sounds["type"] == "music") & ((hour >= 22) | (hour < 6))].copy()
nightly["night"] = (nightly["start"] - pd.Timedelta(hours=12)).dt.normalize()

print(len(nightly), nightly["night"].min())
print(nightly["duration"].value_counts())
```

```text
24 2026-10-05 00:00:00
duration
0 days 00:12:00    21
0 days 00:34:00     1
0 days 00:41:00     1
0 days 00:28:00     1
Name: count, dtype: int64
```

These are Otília's 24 nights, and the first one is **October 5**. The duration stands out: 21 pieces of music last **exactly 12 minutes**, and three don't.

### What changed on October 5

Three sources tell parts of the same story:

- **Maintenance, October 5:** Davi installed the dehumidifier on an automatic outlet, which only supplies power from midnight to 05:00, with the stage humidity above 70%. The only outlet was already in use, so he used a splitter.
- **Genaro, the tuner:** the "piano" is a **player piano**. When the motor gets power, it plays the whole roll, for twelve minutes, and stops.
- **Sound:** the 12-minute pieces of music.

The idea is a good one: the outlet turns on the dehumidifier and, along with it, the player piano. If it is right, the piano should play on **every** humid night since October 5 and on **no** dry night.

```python
climate = pd.read_csv("climate.csv").drop_duplicates()
climate["date_time"] = pd.to_datetime(climate["date_time"], format=date_format)

early = climate[(climate["sensor"] == "stage") & (climate["date_time"].dt.hour < 5)].copy()
early["night"] = (early["date_time"] - pd.Timedelta(hours=12)).dt.normalize()

nights = early.groupby("night").agg(humidity=("humidity", "max")).reset_index()
nights = nights[nights["night"] >= "2026-09-01"]
nights["humid"] = nights["humidity"] > 70
nights["played"] = nights["night"].isin(nightly["night"])
nights["with_outlet"] = nights["night"] >= "2026-10-05"

print(nights.groupby(["with_outlet", "humid", "played"]).size())
```

```text
with_outlet  humid  played
False        False  False     25
             True   False      9
True         False  False     21
                    True       3
             True   False      3
                    True      21
dtype: int64
```

- **Before the outlet**, there were nine humid nights, and the piano didn't play on any of them. Humidity alone is not enough.
- **After it**, the piano played on 21 of the 24 humid nights. And it stayed silent on 21 of the 24 dry ones.

That leaves six nights that don't follow the rule:

```python
print(nights[nights["with_outlet"] & (nights["humid"] != nights["played"])][["night", "humidity", "played"]])
```

```text
        night  humidity  played
51 2026-10-21        66    True
62 2026-11-01        71   False
65 2026-11-04        65    True
73 2026-11-12        60    True
77 2026-11-16        81   False
78 2026-11-17        81   False
```

**On November 16 and 17**, the night was humid, and the piano stayed silent. On those days, the mechanism was in Genaro's shop. This is the best evidence of all: without the player mechanism, the outlet turns on and there is no music.

**On November 1**, the humidity reached 71%, in a single reading, and nothing played. The records don't explain why. Maybe the outlet measures slightly differently, or the humidity was above the limit for just a few minutes. Those are guesses. The honest thing is to say that this night is still **open**. It doesn't bring down the rule, but it shouldn't be hidden either.

**The three dry nights with music** are another story. The outlet was off. Someone played.

> **The traps:**
> - **Using the calendar date instead of the night's date.** Music at 02:00 falls on the next day and gets matched with the wrong shift.
> - **Using the humidity of the whole day.** There are humid afternoons on days with a dry night, and the rule stops working.
> - **Treating a deduction as a fact.** No record says that the outlet already in use was the player piano's. Everything points to it, but only looking at the splitter confirms it.
> - **Stopping at the 21 hits.** "Almost always" sounds good, but the three exceptions are half of the mystery.

## Question 2: where does the cold come from?

```python
temperature = climate.pivot_table(index="date_time", columns="sensor", values="temperature_c")
print(temperature.loc["2026-10-13 08:00":"2026-10-13 13:00"])
```

```text
sensor               auditorium  stage
date_time                             
2026-10-13 08:00:00        20.7   20.5
2026-10-13 09:00:00        20.7   20.1
2026-10-13 10:00:00        21.4   20.9
2026-10-13 11:00:00        21.6   -5.9
2026-10-13 12:00:00        21.7   -5.9
2026-10-13 13:00:00        22.2   -5.7
```

The stage drops from 20.9 °C to −5.9 °C in **one hour**, at 11:00 on October 13, while the auditorium doesn't change. That was when Davi replaced the sensor.

The purchases explain the rest. The original sensors, TF-10, send the temperature in **degrees Fahrenheit**, and the program was bought for them: it converts everything to Celsius. The new sensor, TC-20, **already sends Celsius**. The program converts it again.

The conversion is `(F − 32) × 5 / 9`. A stage at 21 °C becomes (21 − 32) × 5 / 9 = −6.1. To undo it, do the math backwards:

```python
swapped = temperature.index >= "2026-10-13 11:00"
temperature["stage_real"] = temperature["stage"]
temperature.loc[swapped, "stage_real"] = temperature["stage"] * 9 / 5 + 32

difference = temperature["auditorium"] - temperature["stage_real"]
print(difference[~swapped].agg(["min", "mean", "max"]).round(1))
print(difference[swapped].agg(["min", "mean", "max"]).round(1))
print(temperature.loc["2026-10-20 15:00"].round(1))
```

```text
min     0.2
mean    0.4
max     0.6
dtype: float64
min     0.1
mean    0.4
max     0.7
dtype: float64
sensor
auditorium    22.4
stage         -5.5
stage_real    22.1
Name: 2026-10-20 15:00:00, dtype: float64
```

Two independent pieces of evidence that the correction is right:

- Before the swap, the stage was, on average, 0.4 °C colder than the auditorium. With the correction, it still is.
- On October 20, at 15:00, Davi measured 22 °C with the handheld thermometer. The program showed −5.5. Corrected, it gives **22.1**.

```python
temperature["day"] = temperature.index.normalize()
temperature.groupby("day")[["auditorium", "stage", "stage_real"]].mean().plot()
plt.title("Average temperature per day")
plt.xlabel("Day")
plt.ylabel("Degrees Celsius")
plt.show()

print(temperature.loc[swapped, "stage_real"].agg(["min", "mean", "max"]).round(1))
```

```text
min     16.7
mean    20.2
max     23.4
Name: stage_real, dtype: float64
```

![Line chart: the stage plunges on October 13, but the corrected temperature follows the auditorium the whole time](images/question-2.png)

The stage was never freezing. Since the swap, the real temperature has stayed close to 20 °C, with nothing supernatural about it.

> **What about the humidity?** The error is only in the temperature conversion. Humidity isn't converted, so the answer to Question 1 still holds.

## Question 3: who is the figure?

### The three nights

```python
three = nights[nights["with_outlet"] & ~nights["humid"] & nights["played"]]
print(nightly[nightly["night"].isin(three["night"])][["night", "start", "duration", "volume_db"]])

doors = pd.read_csv("doors.csv")
doors["date_time"] = pd.to_datetime(doors["date_time"], format=date_format)
hour = doors["date_time"].dt.hour
at_night = doors[(doors["door"] != "street") & ((hour >= 22) | (hour < 6))].copy()
at_night["night"] = (at_night["date_time"] - pd.Timedelta(hours=12)).dt.normalize()
at_night["music"] = at_night["night"].isin(nightly["night"])
print(at_night[["night", "date_time", "door", "music"]])
```

```text
         night               start        duration  volume_db
146 2026-10-21 2026-10-21 23:38:00 0 days 00:34:00         52
197 2026-11-04 2026-11-05 00:25:00 0 days 00:41:00         52
222 2026-11-12 2026-11-12 23:52:00 0 days 00:28:00         58
          night           date_time      door  music
178  2026-09-11 2026-09-11 22:41:00     stage  False
407  2026-09-24 2026-09-24 23:05:00     stage  False
662  2026-10-08 2026-10-08 22:20:00  workroom  False
663  2026-10-08 2026-10-08 23:10:00  workroom  False
875  2026-10-21 2026-10-21 23:31:00  workroom   True
876  2026-10-21 2026-10-22 00:15:00  workroom   True
900  2026-10-22 2026-10-23 00:40:00     stage  False
1118 2026-11-04 2026-11-05 00:18:00  workroom   True
1119 2026-11-04 2026-11-05 01:11:00  workroom   True
1227 2026-11-10 2026-11-11 01:15:00     stage  False
1269 2026-11-12 2026-11-12 23:44:00  workroom   True
1270 2026-11-12 2026-11-13 00:26:00  workroom   True
1354 2026-11-17 2026-11-17 23:48:00  workroom  False
```

On the player piano's 21 nights, neither of the two stage doors opened between 22:00 and 06:00: **nobody went in**. On the three nights left over, the **workroom** door opened once before the music and once after it.

But there are six nights with an open door and **no music**. Someone stayed late, and nothing played. An open door, on its own, proves nothing. What stands out on the three nights is the timing: seven or eight minutes before the music and three to six minutes after it.

Two of the pieces started before midnight, when the outlet doesn't even work. None lasts twelve minutes.

### Who had the key

```python
keys = pd.read_csv("keys.csv")
for column in ["taken", "returned"]:
    keys[column] = pd.to_datetime(keys[column], format="%d/%m/%Y %H:%M")

print(keys[keys["returned"].dt.normalize() > keys["taken"].dt.normalize()])
```

```text
                  taken            returned       key        name
87  2026-10-08 09:11:00 2026-10-09 08:47:00  workroom        íris
113 2026-10-21 09:42:00 2026-10-22 08:39:00  workroom        Íris
146 2026-11-04 09:25:00 2026-11-05 08:58:00  workroom       I. M.
159 2026-11-12 09:15:00 2026-11-13 08:52:00  workroom  iris moura
171 2026-11-17 09:47:00 2026-11-18 08:30:00  workroom  Íris Moura
```

The workroom key stayed out overnight five times, and three of them are our nights. The names are "Íris", "iris moura" and **"I. M."**.

"I. M." could be Íris Moura or **Irineu Matos**, who signs that way for the storeroom. But on November 4 Irineu was building a set in another city, where he stayed from the 2nd to the 8th. Apart from that row, the notebook has no key under his name on those days. That leaves Íris.

The other two nights, October 8 and November 17, show the limit of this clue. The key stayed out and the workroom door even opened, but there was no music. Íris said she stays late when there are costumes to deliver, and the records fit that. Working at night is not playing the piano.

### What the witnesses saw

```python
reports = pd.read_csv("reports.csv")
reports["sent_at"] = pd.to_datetime(reports["sent_at"], format=date_format)
reports["night"] = pd.to_datetime(reports["night"], format="%d/%m/%Y")
reports["in_white"] = reports["report"].str.contains("white")
reports["after_the_story"] = reports["sent_at"] >= "2026-10-29"

print(reports.groupby("after_the_story")["in_white"].agg(["count", "sum"]))
print(reports[reports["in_white"]]["night"].isin(three["night"]).sum())
print(reports[reports["night"].isin(three["night"])][["night", "name", "report"]])
```

```text
                 count  sum
after_the_story            
False                3    0
True                55   33
0
        night                      name  \
1  2026-10-21         Raul, taxi driver   
16 2026-11-04  Norma, from the pharmacy   

                                                                                                                                                                                                                                   report  
1   I drove by the square around midnight. Through the stage window, I saw a woman at the piano. Hair up, glasses on the tip of her nose and a long ribbon hanging around her neck. She would stop, go back and play the same part again.  
16                                                                                                                  This time it was a different song, and whoever was playing made a mistake, laughed and started over. Do ghosts laugh?
```

- **Before the newspaper story**, three reports came in, and none mentions white. **Afterwards**, 33 of the 55 mention the woman in white, the phrase from the newspaper's headline.
- **None** of the 33 is about a night when someone played. Besides, the tours end at 23:00, and the player piano can only play after midnight.

Nobody has to have lied. A person who goes to the theater expecting to see a woman in white in the dark may believe they saw her. What we can't tell is where Lorena got the image: before her story, there are only three reports.

The useful reports are the other ones. On October 21, eight days **before** the newspaper story, Raul saw a woman at the piano, with glasses and "a long ribbon hanging around her neck". She would stop, go back and repeat the same part. On November 4, Norma heard someone make a mistake, laugh and start over. A player piano doesn't make mistakes, laugh or repeat a part. A seamstress, on the other hand, often wears a tape measure around her neck.

### The evidence, night by night

| Night | Workroom key | Workroom door | Witness |
|---|---|---|---|
| Oct 21 | Íris | opened at 23:31 and 00:15 | Raul describes a woman with a ribbon around her neck |
| Nov 4 | "I. M.", with Irineu out of town | opened at 00:18 and 01:11 | Norma hears someone make a mistake and laugh |
| Nov 12 | "iris moura" | opened at 23:44 and 00:26 | none |

For **October 21**, two independent pieces of evidence point to her: the notebook and Raul's report. For the other two nights, only the notebook gives a name. The door shows that someone went in, but not who. It was probably Íris on all three, with **high** confidence for the first and **medium** for the others.

## Question 4: what is the evidence against Benício?

Otília's count is right: 18 of the 24 nights. But another one is missing: **how many nights did he work?**

```python
shifts = pd.read_csv("shifts.csv")
shifts["night"] = pd.to_datetime(shifts["date"], format="%d/%m/%Y")
shifts = nights[nights["with_outlet"]].merge(shifts, on="night")

shifts["player_piano"] = shifts["played"] & shifts["humid"]
print(shifts.groupby("doorman").agg(
    nights=("played", "count"),
    with_music=("played", "sum"),
    share=("played", "mean"),
    with_player=("player_piano", "sum"),
    share_player=("player_piano", "mean"),
).round(2))
```

```text
         nights  with_music  share  with_player  share_player
doorman                                                      
Benício      39          18   0.46           17          0.44
Tadeu         9           6   0.67            4          0.44
```

Benício worked 39 of the 48 nights, or four out of every five. There was music on **46%** of them. On Tadeu's nights, it was **67%**. If being there proved anything, the suspect would be the substitute.

Counting only the player piano's nights, the share is **the same** for both: 44%. The machine doesn't care who is at the door.

> **Did you count 40 shifts in 49 nights?** You included November 22, which the records only cover until midnight. The player piano's share becomes 42% for Benício and 44% for Tadeu, and the conclusion doesn't change.

```python
shifts["music"] = "without music"
shifts.loc[shifts["played"], "music"] = "with music"
shifts.pivot_table(index="doorman", columns="music", values="humidity", aggfunc="count").plot(
    kind="bar", stacked=True, rot=0)
plt.title("Nights on duty since October 5")
plt.xlabel("")
plt.ylabel("Nights")
plt.show()
```

![Stacked bar chart: Benício has more nights with music because he has many more shifts](images/question-4.png)

And the rest of what is said about him?

| Against Benício | What the data shows |
|---|---|
| He was there on 18 of the 24 nights | He was there on almost every night, with or without music |
| He could have played the piano | On the player piano's 21 nights, no stage door opened |
| He gained from the ghost | The piano started 24 days before the newspaper story, and the night tours only came after it |
| He wouldn't say what he knew | He spoke of "beautiful things" that were not his to tell, and Tadeu repeats his advice: "leave whoever is there in peace" |

**Nothing is left against him.** He was on duty on November 12, one of the three nights. From what he and Tadeu said, he probably heard the music and chose to keep a secret instead of defending himself.

## Question 5: what should the board be told?

**Say:**

- The piano is a player piano that turns on together with the dehumidifier. Separating the outlets is enough.
- The cold is a conversion error. The program needs adjusting or the sensor needs replacing. Until then, the stage temperature can't be used.
- Benício has nothing to do with any of this.
- On three nights, someone on the staff used the piano after hours. There was no damage.

**It doesn't need to be said:** Íris's name. The vote is about Benício, and to clear him it is enough to show the player piano, the doors and the shifts. Íris's name doesn't change the decision, and the confidence isn't the same for the three nights. The fair path is to talk to her first.

Finding something out doesn't oblige you to announce it. Just don't hide from the board that there is a part you chose to handle in private.

## Sample conclusion

> **Why the piano plays:** since October 5, the player piano has shared the automatic outlet with the dehumidifier. It plays when the stage humidity goes above 70%, from midnight to 05:00. The rule is right for 21 nights with music and 21 without. On November 16 and 17, the night was humid and there was no music, because the mechanism was in the shop.
>
> **What the explanation doesn't cover:** October 21, November 4 and 12. They were dry nights, with another duration and with the workroom door opening right before and right after. And November 1, humid and silent, which is still unexplained.
>
> **The cold:** the new sensor already measures in Celsius, and the program converts it again. The real temperature stayed close to 20 °C, like the auditorium's. The handheld thermometer confirms it.
>
> **The figure:** on the three nights, someone played. Probably Íris Moura, based on the key notebook and, for October 21, also on Raul's report.
>
> **The reports:** I trust the ones that came before the newspaper story and the ones with details the paper didn't publish. The woman in white only appears after the newspaper's headline.
>
> **Benício:** the player piano played on 44% of his shifts and on 44% of Tadeu's. There is nothing against him.
>
> **What I corrected:** I joined three sound formats, removed 21 repeated rows, put the early hours on the night when they began and undid the temperature conversion.
>
> **Confidence:** high for the player piano, for the cold and for Benício's innocence. High for Íris on October 21 and medium for the other two nights.
>
> **What the data doesn't show:** why she played in secret and exactly what Benício knew. Only they can tell. Someone also needs to look at the splitter, to confirm that the player piano really was on that outlet.

## Epilogue

On Friday, Otília listened to everything without interrupting. At the end, she asked them to unplug the splitter. The theater was silent for the first time in weeks, and she said, looking at Benício: "I did the right math and asked the wrong question. I'm sorry."

Íris found out the next day, in private, over coffee in the workroom. She was quiet for a while, winding the tape measure around her fingers. She said she had given up the piano at 16 to go to work and that, one night in October, she heard the player piano playing by itself a waltz she knew by heart. She went up the stairs to look. Days later, she went up to play.

"I picked Benício's nights off, so nobody would blame him," she said. "The third time, I got the day wrong. He listened to me until the end, clapped from the hallway, without opening the door, and never said a word to me."

The last night tour was in December, with every seat sold. The lights went out, the piano began, and the audience held its breath. Then someone turned on the spotlight.

It was Íris, in a white dress she had made herself. She missed a note halfway through, laughed and started over.

In the front row, with Tadeu looking after the door, Benício was the first to stand up.

## What to take from this case

- **One mystery can be several.** The piano, the cold and the figure looked like a single story only because they happened in the same place.
- **Test the silence too.** A good explanation predicts when the thing doesn't happen. The nights without music were worth as much as the others.
- **Look at the exceptions.** The rule got almost everything right. The most beautiful story was in the three nights when it failed.
- **"He was there" needs an "out of how many?".** Someone who works almost every night will be there for almost everything that happens at night.
- **An impossible number is usually a measurement problem.** Before explaining the cold, ask who measured it and in which unit.
- **What people read before changes what they see after.** The date of a report can say more than its text.
- **Not every truth needs an audience.** Investigating well includes deciding carefully who to tell.
