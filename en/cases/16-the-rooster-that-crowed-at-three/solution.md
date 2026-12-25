# Solution to Case 16

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

This is one possible path, not the only one. The code follows the order of the missions, and each block uses what came before.

**In short:** nobody covered the sensor. That afternoon, a **total solar eclipse** passed over Bloomington. The door closed because, as far as it could tell, night had fallen.

## Mission 1: the order of the facts

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

database = sqlite3.connect("case16.db")

events = pd.read_sql("SELECT time, device, event FROM events WHERE day = '2024-04-08' ORDER BY time", database)
print(events)
```

```text
    time      device           event
0  07:19        door          opened
1  07:20  microphone  rooster crowed
2  15:06         app           alert
3  15:06        door          closed
4  15:11        door          opened
5  15:14  microphone  rooster crowed
6  20:20        door          closed
```

The door closed at **15:06** and opened at **15:11**. It stayed closed for five minutes. The alert went out in the same minute the door closed, and the rooster crowed at 15:14.

On the other days, it opens around 7:20 and closes around 20:20. The only other exception is April 6, at 10:11. The rooster crows **once a day**, in the morning. On April 8, it crowed twice.

## Mission 2: where was Wes?

```python
print(pd.read_sql("SELECT day, COUNT(*) AS sales FROM sales GROUP BY day", database))
print(pd.read_sql("""
    SELECT time, product FROM sales
    WHERE day = '2024-04-08' AND time BETWEEN '14:45' AND '15:30'
""", database))
```

```text
          day  sales
0  2024-04-05      7
1  2024-04-06     19
2  2024-04-07     16
3  2024-04-08     74
    time       product
0  14:53      lemonade
1  14:55      lemonade
2  14:57      lemonade
3  15:19  eggs (dozen)
4  15:21      lemonade
5  15:25      lemonade
6  15:27      lemonade
```

The last sale before the door closed was at 14:57, and the next one was at 15:19. That is **22 minutes with no record**, right at the time that matters. The sales don't prove that he stayed at the gate. They don't prove that he left, either.

And be careful not to give that gap too much weight: on the same day there is a **longer** one, 33 minutes, from 16:13 to 16:46, and nothing strange happened during it. Breaks like these are normal at the stand.

But there is something curious: it was the busiest day, with 74 sales, against 19 on Saturday. Why would a Monday have so many people? Keep that question in mind.

## Mission 3: one sensor or all of them?

```python
minute = pd.read_sql("""
    SELECT light.day, sensors.place, light.lux
    FROM light
    JOIN sensors ON sensors.sensor = light.sensor
    WHERE light.time = '15:06'
""", database)
print(minute.pivot_table(index="place", columns="day", values="lux"))
```

```text
day         2024-04-05  2024-04-06  2024-04-07  2024-04-08
place                                                     
gate           17600.0     70956.0     39097.0         9.0
greenhouse     12097.0     49496.0     26051.0         6.0
henhouse        6834.0     27928.0     15946.0         3.0
porch           3922.0     16556.0      8696.0         2.0
```

At 15:06 on April 8, **all four** sensors were almost in the dark, below 10 lux. They are in different places. To fool them all, someone would have to cover the henhouse, the gate, the greenhouse and the porch in the same minute.

The app only looks at the henhouse sensor. That is why it didn't notice.

## Mission 4: suddenly or little by little?

```python
henhouse = pd.read_sql("SELECT day, time, lux FROM light WHERE sensor = 'S1'", database)
days = henhouse.pivot_table(index="time", columns="day", values="lux")
afternoon = days.loc["13:00":"17:00", ["2024-04-06", "2024-04-08"]]

afternoon.plot()
plt.title("Light in the henhouse: April 6 and 8")
plt.xlabel("Time")
plt.ylabel("Light (lux)")
plt.show()

print(afternoon.loc[["13:45", "14:00", "14:30", "15:00", "15:06", "15:30", "16:00", "16:25"]])
```

```text
day    2024-04-06  2024-04-08
time                         
13:45     29520.0     30243.0
14:00     30975.0     28763.0
14:30     29318.0     16691.0
15:00     28464.0      1952.0
15:06     27928.0         3.0
15:30     27982.0      9849.0
16:00     25077.0     20043.0
16:25     22705.0     23854.0
```

![Light in the henhouse on April 6 and 8: on April 8, the line goes down little by little, reaches zero around 15:06 and goes back up](images/afternoon.png)

The light starts to drop **shortly before 14:00**, reaches almost zero around 15:05 and is only back to normal **after 16:20**. The door noticed five minutes. The phenomenon lasted two and a half hours. Since the line shakes, any start between 13:50 and 14:05 is a good answer.

> **Why doesn't the light go back to 30 thousand lux?** Because the afternoon had moved on, and the sun was already lower. The way to know whether it was back to normal is to compare it with April 6: from 16:20 on, the two lines go together.

## Mission 5: what does a covered sensor look like?

**Part A, the cloth.** The cleaning was logged at 10:09 on April 6. The code below draws both moments. The last line already answers Part B.

```python
def places(day, start, end):
    table = pd.read_sql("""
        SELECT light.time, sensors.place, light.lux
        FROM light
        JOIN sensors ON sensors.sensor = light.sensor
        WHERE light.day = ? AND light.time BETWEEN ? AND ?
    """, database, params=(day, start, end))
    table = table.pivot_table(index="time", columns="place", values="lux")
    return table / table.max() * 100

places("2024-04-06", "09:55", "10:30").plot()
plt.title("April 6: Ellen covers the henhouse sensor")
plt.xlabel("Time")
plt.ylabel("Light (% of the highest value)")
plt.show()

places("2024-04-08", "13:00", "17:00").plot()
plt.title("April 8: the four sensors")
plt.xlabel("Time")
plt.ylabel("Light (% of the highest value)")
plt.show()

print(days.loc["10:00":"17:00", ["2024-04-05", "2024-04-07"]].min())
```

```text
day
2024-04-05     4982.0
2024-04-07    11155.0
dtype: float64
```

![Cleaning on April 6: only the henhouse line plunges, all at once, for five minutes](images/cleaning.png)

![Afternoon of April 8: the four lines go down together, little by little, to zero, and go up together](images/four-sensors.png)

| | Covered sensor (April 6) | Afternoon of April 8 |
|---|---|---|
| How many sensors | Only the henhouse one | All four |
| How the light dropped | From one minute to the next | Little by little, for more than an hour |
| How long it lasted | 5 minutes | About 2 and a half hours |

They are different things. The rooster noticed too: on April 6, the door reopened at 10:16 and it stayed quiet. On April 8, it crowed again. The cloth darkened only the **sensor**. On April 8, the **henhouse** went dark.

**Part B, the cloud.** It doesn't work either: on the cloudy days, the henhouse never had less than 4,982 lux between 10:00 and 17:00. On April 8, it had 3. Besides, the April 8 line is smooth like the one from April 6, a day with a clear sky.

In other words: under a clear sky, the light on the whole farm went out and came back, very slowly. This is as far as the data goes.

## Mission 6: what the data doesn't tell

> **The data shows that** the light on the whole farm dropped little by little, under a clear sky, between 13:50 and 16:20.
>
> **The data doesn't explain why** the Sun "went out".

Anyone who searches for `Bloomington Indiana April 8 2024` finds it on the first page: that day, a **total solar eclipse** crossed North America, and Bloomington was almost at the center of its path. In Brazil, [it wasn't visible](https://www.itatiaia.com.br/brasil/eclipse-solar-de-8-de-abril-sera-visivel-no-brasil-entenda-motivo/) (page in Portuguese). Seen from Curitiba, it was an ordinary Monday.

Two official sources, with the times in Bloomington:

| | [U.S. Naval Observatory](https://aa.usno.navy.mil/data/SolarEclipses) | [U.S. National Weather Service](https://www.weather.gov/ind/2024INeclipsetimingtables) |
|---|---|---|
| The eclipse begins | 13:49:07 | 1:49 p.m. |
| The Sun disappears completely | 15:04:46 | 3:04 |
| The Sun reappears | 15:08:51 | 3:08 |
| The eclipse ends | 16:22:24 | 4:22 |

> **Watch the time.** The Naval Observatory usually answers in universal time (UT), which was four hours ahead of Bloomington: 19:04 UT is 15:04 there. The times in the table are already converted.

The two agree. A local newspaper also works as a second source, because it tells what people saw. Many other pages differ by a minute or two, because the exact time changes from one neighborhood to another.

## Mission 7: go back and test

If it was the eclipse, the light should start to drop at 13:49, disappear from 15:04 to 15:08 and be back to normal at 16:22.

```python
april_8 = days.loc["13:00":"17:00", "2024-04-08"]

april_8.plot(label="light in the henhouse")
for time in ["13:49", "15:05", "15:09", "16:22"]:
    plt.axvline(april_8.index.get_loc(time), color="orange", linestyle="--")
plt.title("The light and the official times of the eclipse")
plt.xlabel("Time")
plt.ylabel("Light (lux)")
plt.show()

print(april_8.loc["15:02":"15:12"])
```

```text
time
15:02    1022.0
15:03     557.0
15:04     185.0
15:05       3.0
15:06       3.0
15:07       4.0
15:08       3.0
15:09      19.0
15:10     329.0
15:11     764.0
15:12    1219.0
Name: 2024-04-08, dtype: float64
```

![The light curve with four upright lines: it starts to drop at the first, stays at zero between the two in the middle and recovers at the last](images/test.png)

The prediction comes true at all four points. At the first one, the drop only becomes visible **about seven minutes after** 13:49. That is expected: at the beginning, the Moon covers a tiny bit of the Sun, and the difference gets lost in the sensor's normal shaking.

The Sun disappeared at 15:04:46. The readings at 15:05 and 15:06 were the first two below 50 lux, and the door closed on the second, exactly as its rule says. The Sun reappeared at 15:08:51, and at 15:11 the door already had two bright readings and opened.

The eclipse also explains the loose ends:

- **The busy Monday:** many people travel to see a total eclipse.
- **The 22 minutes without sales:** maybe everyone was looking at the sky. It is the weakest of the three, because there was a longer break later.
- **The rooster:** it crows when the day gets light, not when the door opens. That day, it got light twice.

These three are **interpretations**. They fit the eclipse, but they weren't tested the way the light was. Say so when you tell the story.

## Mission 8: tell Ellen

![Model dashboard: a title with the answer, the chart of the four sensors, a sentence about Wes and the source](images/model-dashboard.png)

The title gives the answer. The chart shows the four sensors together, which rules out the cloth. The sentence about Wes is short and direct. And the source is there, for Ellen to check.

## Model conclusion

> **What the data shows:** on April 8, the light of the four sensors dropped little by little from shortly before 14:00, stayed close to zero from 15:05 to 15:09 and was back to normal around 16:20. The door closed at 15:06 and opened at 15:11.
>
> **What it doesn't explain:** why the sunlight disappeared under a clear sky.
>
> **What I searched for:** the place, the day and the time.
>
> **What happened in Bloomington:** a total solar eclipse. Sources: the United States Naval Observatory and National Weather Service.
>
> **How I tested it:** I marked the four official times on the light curve. The darkness matches minute by minute. The start and the end match within a few minutes, because the Moon still covers very little of the Sun.
>
> **What I ruled out:** a cloth, because it would affect a single sensor, and suddenly. And a cloud, because it never got that dark and it would leave a shaky line.
>
> **What I would tell Ellen about Wes:** nothing suggests that he tampered with the sensor, and the eclipse explains everything on its own. The door worked as it was programmed to.
>
> **What the company should change:** the alert can't accuse a person based on a single sensor. If the others went dark too, the problem isn't a cloth.
>
> **Confidence:** high for the eclipse. High for Wes too, even without knowing where he was at every minute: the explanation doesn't need him.

## What is real and what was made up

| Real | Made up |
|---|---|
| Bloomington, Indiana | The farm, the people and Porta do Poleiro |
| The eclipse of April 8, 2024, and its times | The sensor readings, calculated from those times |
| Each day's weather, roughly: [cloudy on April 5 and on the afternoon of April 7, clear on April 6 and on the afternoon of April 8](https://mesonet.agron.iastate.edu/request/download.phtml?network=IN_ASOS) | The sales, the statements and the nine hens |
| Birds that [sang after the eclipse](https://www.ctvnews.ca/climate-and-environment/article/why-birds-sang-after-a-total-solar-eclipse-according-to-new-research/), as if it were a new day | This farm's rooster |

The sources were checked in December 2026. If an address changes, search for the name of the institution and the date.

## Epilogue

You called Bloomington on Wednesday. Wes was the one who answered.

"It was the eclipse, right?" he said. "I thought you knew. The whole town was out on the street."

You explained that, in Curitiba, it had been a Monday like any other. On the other end, there was silence, and then a laugh.

Ellen took the phone. She had slept through the whole flight and only heard about the eclipse in the taxi, but she never connected it to the door. That same afternoon, she apologized to Wes, and the two of them watched the video he had made of the sky. In the corner of the screen, which nobody had noticed, were nine hens in a line, in front of a closed door, waiting to go to bed at three in the afternoon.

Porta do Poleiro changed the alert. It now says: "Low light during the day. Check the other sensors and look out the window."

And someone put up a notice on the support team's wall, with a date: August 2045, when [a total eclipse will pass over Brazil](https://jornaldebrasilia.com.br/noticias/mundo/eclipse-solar-total-como-o-desta-segunda-8-so-sera-visto-no-brasil-em-2045/) (page in Portuguese). This time, nobody is going to blame the farmhand.

## What to take from this case

- **Data has an edge.** Knowing where it ends is part of the investigation.
- **A strange sensor calls for a question to the others.** If they all saw it, it isn't a fault or a cloth.
- **Search with the place, the day and the time.** And start without your theory.
- **What is obvious there can be invisible from here.** Nobody told you because they all thought you knew.
- **Finding isn't proving.** Go back to the data with a prediction and see whether it comes true.
- **Separate what was tested from what only fits.** The light curve was tested. The rooster wasn't.
