# Case 18 solution

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

This is one possible path, not the only one. The code follows the order of the missions, and each block uses what came before.

**Summary:** there wasn't one culprit, but **three causes**. The smoke from the wildfires in Canada came twice, from June 6 to 8 and from June 29 to July 1. On July 4, it was very likely the fireworks. Otis's barbecue explains **a single day**, June 24. He owes **282 dollars**, out of a total of 3,195.

## Mission 1: the size of the problem

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

database = sqlite3.connect("case18.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

print(pd.read_sql("""
    SELECT reason, COUNT(*) AS complaints, SUM(refund) AS dollars
    FROM complaints
    GROUP BY reason
    ORDER BY dollars DESC
""", database))

print(pd.read_sql("""
    SELECT AVG(julianday(c.day) - julianday(o.day)) AS average,
           MIN(julianday(c.day) - julianday(o.day)) AS lowest,
           MAX(julianday(c.day) - julianday(o.day)) AS highest
    FROM complaints AS c
    JOIN orders AS o ON o.order_number = c.order_number
    WHERE c.reason = 'smoke smell'
""", database))
```

```text
        reason  complaints  dollars
0  smoke smell         160     3195
1        stain          42      852
2     wrinkled          35      765
3         late          16      321
   average  lowest  highest
0    2.825     1.0      6.0
```

There were 160 smoke complaints, which cost 3,195 dollars. They arrived one to six days **after** the drying, when the customer opened the package. So the day of the complaint spreads the problem out and points to innocent days. To find the cause, use the day the laundry dried.

## Mission 2: which days were bad?

```python
days = pd.read_sql("""
    SELECT o.day,
           COUNT(*) AS orders,
           COUNT(c.order_number) AS complaints,
           ROUND(100.0 * COUNT(c.order_number) / COUNT(*), 1) AS percent
    FROM orders AS o
    LEFT JOIN complaints AS c ON c.order_number = o.order_number AND c.reason = 'smoke smell'
    GROUP BY o.day
""", database)

print(len(days), "days")
print(days.sort_values("percent", ascending=False).head(10))
```

```text
38 days
           day  orders  complaints  percent
6   2023-06-07      37          27     73.0
7   2023-06-08      36          18     50.0
5   2023-06-06      62          28     45.2
29  2023-06-30      59          21     35.6
33  2023-07-04      58          16     27.6
23  2023-06-24      65          14     21.5
28  2023-06-29      58          10     17.2
30  2023-07-01      76          11     14.5
8   2023-06-09      61           2      3.3
22  2023-06-23      63           2      3.2
```

On June 7 and 8, half of the laundry went to the dryers, and only 37 and 36 orders dried on the lines. By the count, June 7 (27 complaints) looks a little **better** than June 6 (28). By the percentage, it was much worse: 73%, against 45%.

## Mission 3: the groups

```python
days["date"] = pd.to_datetime(days["day"])

plt.bar(days["date"], days["percent"])
plt.title("Orders smelling of smoke")
plt.xlabel("Day the laundry dried")
plt.ylabel("% of orders")
plt.ylim(0, 100)
plt.xticks(rotation=45)
plt.show()

bad = days[days["percent"] > 10]
print(bad[["day", "orders", "complaints", "percent"]])
print("Highest value on the other days:", days.loc[days["percent"] <= 10, "percent"].max())
```

```text
           day  orders  complaints  percent
5   2023-06-06      62          28     45.2
6   2023-06-07      37          27     73.0
7   2023-06-08      36          18     50.0
23  2023-06-24      65          14     21.5
28  2023-06-29      58          10     17.2
29  2023-06-30      59          21     35.6
30  2023-07-01      76          11     14.5
33  2023-07-04      58          16     27.6
Highest value on the other days: 3.3
```

![Percentage of orders smelling of smoke per day: tall bars from June 6 to 8, on June 24, from June 29 to July 1 and on July 4, and almost nothing the rest of the time](images/days.png)

Normal goes from zero to a little over 3%. Eight days fall outside that, in **four groups**: June 6 to 8, June 24, June 29 to July 1, and July 4.

## Mission 4: north and south

```python
sides = pd.read_sql("""
    SELECT o.day, o.line, 100.0 * COUNT(c.order_number) / COUNT(*) AS percent
    FROM orders AS o
    LEFT JOIN complaints AS c ON c.order_number = o.order_number AND c.reason = 'smoke smell'
    GROUP BY o.day, o.line
""", database)
sides = sides[sides["day"].isin(bad["day"])]

print(sides.pivot_table(index="day", columns="line", values="percent").round())
print(pd.read_sql("SELECT * FROM log", database))
```

```text
line        north  south
day                     
2023-06-06   42.0   48.0
2023-06-07   73.0   73.0
2023-06-08   52.0   47.0
2023-06-24   44.0    0.0
2023-06-29   14.0   20.0
2023-06-30   39.0   32.0
2023-07-01   18.0   12.0
2023-07-04   24.0   31.0
          day                                             entry
0  2023-06-07            half of the laundry went to the dryers
1  2023-06-08            half of the laundry went to the dryers
2  2023-06-10       Otis used the electric grill on his rooftop
3  2023-06-14                 we changed the brand of detergent
4  2023-06-20                                machine 2 repaired
5  2023-06-24  Otis lit the charcoal grill, from 15:00 to 23:00
6  2023-07-01       Otis used the electric grill on his rooftop
7  2023-07-04                       holiday; we opened as usual
```

On June 24, the smell hit **only the north line**, right next to Otis's rooftop: 14 of the 32 orders, and none of the 33 in the south. The notebook records the charcoal grill that day, from 15:00 to 23:00, and Otis admits he lit it. Everything matches.

On the other days, both sides suffered. The cause was bigger than a rooftop. The small differences between north and south, of a few orders, are the work of chance.

**And the electric grill?** It was used on June 10 and on July 1. The second day had the smell, and that seems to incriminate Otis. But the south suffered almost as much as the north, and on June 10, with the same grill, there was **not one** complaint.

## Mission 5: the biggest group

Anyone who searches for `New York June 7 2023` finds the orange sky. Smoke from wildfires in Canada came down to New York and covered the whole city. That matches both lines suffering alike. Two sources, among many:

| Source | What it says |
|---|---|
| [MLB](https://www.mlb.com/news/yankees-white-sox-game-postponed-on-june-7-2023), the baseball league | The Yankees game on June 7 was postponed because of the air quality |
| [The city's Public Advocate](https://advocate.nyc.gov/reports/orange-sky-red-alert-review-air-quality-emergencies-nyc) | A report on the city's response to the June smoke |

This group explains 73 complaints. The other three are still open.

## Mission 6: Marge's reply

**The mistake in the calculation.** Marge took off what people **complained about** from June 6 to 8, not what **dried** on those days:

```python
smoke = pd.read_sql("""
    SELECT o.day AS dried, c.day AS complained, c.refund
    FROM complaints AS c
    JOIN orders AS o ON o.order_number = c.order_number
    WHERE c.reason = 'smoke smell'
""", database)

for date in ["complained", "dried"]:
    part = smoke[smoke[date].between("2023-06-06", "2023-06-08")]
    print(date, "from June 6 to 8:", len(part), "complaints,", part["refund"].sum(), "dollars")
```

```text
complained from June 6 to 8: 25 complaints, 510 dollars
dried from June 6 to 8: 73 complaints, 1392 dollars
```

She deducted 510 dollars. The right amount was 1,392.

**The measurement.** Now, her argument: did the smoke last only three days?

```python
air = pd.read_csv("https://aqs.epa.gov/aqsweb/airdata/daily_aqi_by_county_2023.zip")

queens = air[(air["State Name"] == "New York") & (air["county Name"] == "Queens")]
queens = queens[["Date", "AQI", "Defining Parameter"]]
queens.columns = ["day", "air_index", "parameter"]
queens.to_sql("air_queens", database, if_exists="replace", index=False)

joined = pd.read_sql("""
    SELECT o.day, a.air_index, a.parameter,
           ROUND(100.0 * COUNT(c.order_number) / COUNT(*), 1) AS percent
    FROM orders AS o
    LEFT JOIN complaints AS c ON c.order_number = o.order_number AND c.reason = 'smoke smell'
    LEFT JOIN air_queens AS a ON a.day = o.day
    GROUP BY o.day
""", database)
print(joined[(joined["percent"] > 10) | (joined["air_index"] > 100)])

plt.scatter(joined["air_index"], joined["percent"])
point = joined[joined["day"] == "2023-06-24"].iloc[0]
plt.annotate("June 24", (point["air_index"], point["percent"]), xytext=(6, 6), textcoords="offset points")
plt.title("Each dot is a day")
plt.xlabel("Official air index in Queens")
plt.ylabel("% of orders with the smell")
plt.show()
```

```text
           day  air_index parameter  percent
5   2023-06-06        183     PM2.5     45.2
6   2023-06-07        278     PM2.5     73.0
7   2023-06-08        187     PM2.5     50.0
23  2023-06-24         53     PM2.5     21.5
28  2023-06-29        111     PM2.5     17.2
29  2023-06-30        159     PM2.5     35.6
30  2023-07-01        112     Ozone     14.5
33  2023-07-04        165     PM2.5     27.6
```

![Each dot is a day: the higher the index, the more smell, with one dot outside the pattern, June 24](images/index.png)

The air got worse again from June 29 to July 1 and on July 4. The smell went up along with it. Marge was wrong: the smoke didn't last only three days.

**The wind.** If it carried the charcoal smoke to the south line, that would have shown up on June 24, the only day we know Otis lit the charcoal. That day, the south had **not one** complaint. It was a good argument, but the data doesn't support it.

One day doesn't match: **June 24**. The index was ordinary, 53, and there was a lot of smell, only in the north. The cause was next door, not in the city's air.

The opposite happens too: on June 11, the index reached 100 and nobody complained. The index helps to explain, but it doesn't predict each day. In this data, the city's air only left a strong smell from 111 up.

Notice July 1 too: the index went up, but the parameter is `Ozone`. The next mission deals with that.

## Mission 7: a cause for each group

| Days | Index | Cause | Proof | Confidence |
|---|---|---|---|---|
| June 6 to 8 | 183, 278 and 187 | Smoke from Canada | News, measurement and both lines | High |
| June 24 | 53 | Otis's barbecue | Only the north line, the notebook and Otis himself | High |
| June 29 and 30 | 111 and 159 | The smoke from Canada, again | [Gizmodo](https://gizmodo.com/canadian-wildfire-smoke-wrecked-nyc-air-quality-again-1850595179), [amNY](https://www.amny.com/new-york/air-quality-alert-nyc-june-28-29-2023/), measurement and both lines | High |
| July 1 | 112 | The same smoke, near its end | [State notice](https://www.governor.ny.gov/news/governor-hochul-announces-regional-air-quality-health-advisories-saturday-july-1-three-day) and both lines | Medium to high |
| July 4 | 165 | Independence Day fireworks | [NYU Langone](https://nyulangone.org/news/new-york-citys-fireworks-display-prompts-temporary-surge-air-pollution), measurement and both lines | Medium to high |

There is less news about June 29 than about June 30. The amNY story, from the day before, is a forecast. If you wrote "medium confidence" for it, that's right too.

**Why the fireworks?** The index for July 4 looks like the one for June 30, and it would be easy to blame Canada again. But the date is a national holiday, with a big show over the river that separates Manhattan from Queens. Researchers from NYU measured the air up close that night: the particles shot up and took hours to come down. And the laundry stayed on the lines until close to midnight.

The daily index alone **can't tell** the fireworks from Canada. Anyone who wants more certainty can look at the hourly data, on [AirNow](https://files.airnowtech.org/): in Queens, that day's rise began around 22:00. The channel [News 12](https://bronx.news12.com/2023/07/05/nyc-air-quality-hits-unhealthy-levels-after-july-4-fireworks/5VB3QRFpdHlQVQFLTvAcbT) also linked the bad air to the fireworks.

**And the ozone on July 1?** Ozone is a [gas that forms with sun and pollution](https://www.epa.gov/ground-level-ozone-pollution/ground-level-ozone-basics), not smoke. It would be easy to conclude that Canada had nothing to do with that day. But the table only shows the **worst** pollutant. The state notice for July 1 talks about particles from the wildfire smoke in the city's region.

The EPA also publishes a [file with particles only](https://aqs.epa.gov/aqsweb/airdata/download_files.html). In it, Queens scores **111** on July 1, the same as on June 29. Ozone took first place by **one point**. The smoke was still there. You didn't need to open that file: the notice and the two lines are enough for a good conclusion.

**The bill:**

```python
causes = {
    "2023-06-06": "smoke from Canada",
    "2023-06-07": "smoke from Canada",
    "2023-06-08": "smoke from Canada",
    "2023-06-24": "Otis's barbecue",
    "2023-06-29": "smoke from Canada",
    "2023-06-30": "smoke from Canada",
    "2023-07-01": "smoke from Canada",
    "2023-07-04": "July 4 fireworks",
}
smoke["cause"] = smoke["dried"].map(causes).fillna("no clear cause")
bill = smoke.groupby("cause")["refund"].agg(["count", "sum"])
print(bill)
print("Total:", bill["sum"].sum())
```

```text
                   count   sum
cause                         
July 4 fireworks      16   366
Otis's barbecue       14   282
no clear cause        15   243
smoke from Canada    115  2304
Total: 3195
```

Otis owes **282 dollars**. Marge was charging 2,685, more than nine times that.

That leaves 15 complaints, spread over 11 days, one or two at a time. They add up to 243 dollars. It could be a neighbor who smoked, the customer themselves or slightly worse air. There is no proof, and **without proof, you don't charge**.

## Mission 8: tell them both

![Model dashboard: a title with the answer, bars for the smell with the index line per day, the bill by cause with Otis highlighted, one sentence for Marge, one for Otis and the sources](images/model-dashboard.png)

The first chart shows that the days with the most smell were the ones with the worst air, except June 24. The second gives each cause its size. The two sentences are what makes the page fair: nobody walks away completely right.

## Model conclusion

> **How many complaints, and how much they cost:** 160, or 3,195 dollars.
>
> **What is normal:** from zero to a little over 3% of orders per day.
>
> **The groups outside the normal range:** June 6 to 8, June 24, June 29 to July 1, and July 4.
>
> **The causes:** the smoke from Canada, twice (MLB, Gizmodo, the state notice and the EPA measurement). Otis's barbecue (north line and notebook). The fireworks (NYU Langone and the measurement).
>
> **What matches the measurement, and what doesn't:** on seven of the eight bad days, the city's air was bad too. On June 24, it wasn't: the smoke came from the rooftop next door. On July 1, ozone was the worst pollutant, but there was still smoke.
>
> **My answer to Marge:** she counted by the day of the complaint, which comes up to six days after the drying. The smoke from Canada came back at the end of the month. And the wind didn't carry the charcoal smoke to the south line.
>
> **How much Otis owes:** 282 dollars.
>
> **What is left without an explanation:** 15 complaints, 243 dollars.
>
> **What the measurement proves:** that the air in Queens got worse on those days. **What it doesn't prove:** where the smoke came from, or that it got into those sheets.
>
> **Confidence:** high for Canada and for Otis. Medium to high for the fireworks.

## What is real and what was made up

| Real | Made up |
|---|---|
| Queens, the June smoke and the 2023 fireworks | The laundry, the people and the orders |
| The index for each day, from the [EPA file](https://aqs.epa.gov/aqsweb/airdata/download_files.html) | The complaints, created to follow that index |
| The postponed game and the NYU study | The June 24 barbecue |

In real life, the relationship between the index and the smell on clothes wouldn't be so clean. The index measures the outdoor air, at a few points, not the air on a rooftop.

The sources were checked in December 2026. If any address changes, search by the name of the institution and the date. The index scale is on [AirNow](https://www.airnow.gov/aqi/aqi-basics/).

## Epilogue

The two of them read the page side by side, at the counter, without looking at each other.

Otis spoke first. He took out his wallet and counted out 282 dollars, in small bills. "I said I'd pay for that day."

Marge took the money, set aside a twenty and gave it back. "That's for the cake. You sent me a slice that day, and I threw it away out of anger."

In September, a new sign appeared on the door: "Drying in the sun since 2001. On bad air days, in the dryer." Marge checks the index every morning. Otis takes the grill to the other side of the rooftop and lets her know a day ahead.

He lets her know with a note, held by a clothespin. But now the notes end with an invitation.

## What to take from this case

- **A right explanation may not explain everything.** Canada was real, and two groups were still missing.
- **Choose the date closest to the cause.** The day of the complaint almost cost a friendship.
- **Bring numbers, not just news.** The headline remembers the three orange days. The measurement remembers all of them.
- **Look at the days that don't match.** It was one of them that revealed the barbecue.
- **Ask what the number measures.** The index says how much, not where it came from. And it only shows the worst pollutant.
- **Compare the sides.** What is local hits one line. What covers the city hits both.
- **Leave room for what you don't know.** "No clear cause" is a result too.
