# Solution to Case 19

> **Stop here if you haven't written your conclusion yet.** This file tells the ending.

This is one possible path, not the only one. The code follows the order of the missions, and each block uses what came before.

**Summary:** the oven **was there**, but it wasn't the oven. Four of the five outages happened at **halftime of a Brazil match**, in the 2022 World Cup, when the whole building went to the kitchen at the same time. The other one came from a welding machine. Even without the oven, the power would have gone out every time. Tainá doesn't owe the fine.

## Mission 1: the accusation

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

database = sqlite3.connect("case19.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

outages = pd.read_sql("""
    SELECT o.outage, o.went_out, o.came_back,
           ROUND((julianday(o.came_back) - julianday(o.went_out)) * 1440) AS minutes,
           CASE WHEN u.equipment IS NULL THEN 'no' ELSE 'yes' END AS oven
    FROM outages AS o
    LEFT JOIN usage AS u ON u.equipment LIKE 'oven%'
                        AND o.went_out >= u.turned_on
                        AND o.went_out < u.turned_off
    ORDER BY o.went_out
""", database)
print(outages)
```

```text
   outage          went_out         came_back  minutes oven
0       1  2022-11-22 10:20  2022-11-22 10:41     21.0   no
1       2  2022-11-24 16:52  2022-11-24 17:09     17.0  yes
2       3  2022-11-28 13:51  2022-11-28 14:04     13.0  yes
3       4  2022-12-02 16:53  2022-12-02 17:12     19.0   no
4       5  2022-12-09 12:51  2022-12-09 13:06     15.0  yes
```

The oven was on in **three of the five** outages. That is the majority, but it isn't enough: in two, it was off, and the power went out anyway. That already brings down the sentence "without the oven, the power doesn't go out". It doesn't clear Tainá of the other three yet.

## Mission 2: Seu Valter's calculation

```python
print(pd.read_sql("""
    WITH oven AS (
        SELECT SUM(julianday(turned_off) - julianday(turned_on)) * 24 AS hours_on
        FROM usage
        WHERE equipment LIKE 'oven%'
    )
    SELECT 'on' AS oven, ROUND(hours_on) AS hours, 3 AS outages, ROUND(100 * 3 / hours_on, 2) AS per_100_hours FROM oven
    UNION ALL
    SELECT 'off', ROUND(38 * 24 - hours_on), 2, ROUND(100 * 2 / (38 * 24 - hours_on), 2) FROM oven
""", database))
```

```text
  oven  hours  outages  per_100_hours
0   on   58.0        3           5.17
1  off  854.0        2           0.23
```

With the oven on, there are 22 times more outages per hour. The number is true, and it impresses. It shows that the oven and the outages **go together**. It doesn't show that one causes the other.

## Mission 3: the minutes before the outage

```python
consumption = pd.read_sql("SELECT * FROM consumption", database, parse_dates=["time"])


def window(start, before=30, after=120):
    start = pd.Timestamp(start)
    piece = consumption[consumption["time"].between(start - pd.Timedelta(minutes=before), start + pd.Timedelta(minutes=after))]
    minutes = (piece["time"] - start).dt.total_seconds() / 60
    return pd.Series(piece["kw"].values, index=minutes.astype(int))


for went_out in outages["went_out"]:
    window(went_out, before=60, after=40).plot(label=went_out)
plt.axhline(60, color="black", linestyle="--")
plt.title("Consumption around each outage")
plt.xlabel("Minutes from the outage")
plt.ylabel("kW")
plt.legend()
plt.show()

for went_out in outages["went_out"]:
    before = window(went_out, before=35, after=0)
    print(went_out, "| half an hour before:", before.iloc[0], "kW | at the outage:", before.iloc[-1], "kW")
```

```text
2022-11-22 10:20 | half an hour before: 23.2 kW | at the outage: 64.0 kW
2022-11-24 16:52 | half an hour before: 25.4 kW | at the outage: 68.0 kW
2022-11-28 13:51 | half an hour before: 26.2 kW | at the outage: 67.0 kW
2022-12-02 16:53 | half an hour before: 21.3 kW | at the outage: 64.0 kW
2022-12-09 12:51 | half an hour before: 26.1 kW | at the outage: 68.0 kW
```

![Consumption around the five outages: low and quiet until some ten minutes before, a jump above 60 kW and the zero of the power cut](images/outages.png)

The building was drawing 20 to 29 kW and, within a few minutes, went over 60. The rise was some 40 kW, **eight times** what the oven draws. And the oven wasn't turned on at that moment: on November 28 and December 9, it had already been working for more than three hours.

## Mission 4: what repeats, and what stands out

```python
print(pd.read_sql("SELECT * FROM log", database))
print(pd.read_sql("SELECT person, statement FROM statements", database))
```

```text
          day                                                                                   entry
0  2022-11-10                                                                      water tank cleaned
1  2022-11-14                                                                    Tainá moved into 302
2  2022-11-22         visit from the elevator technician, from 10:00 to 11:30, with a welding machine
3  2022-11-29           the water pump went out for repair; water comes from the street until the 1st
4  2022-12-01                     Tainá went away and left the key at the front desk; back on the 5th
5  2022-12-05  get-together in the party room, from 15:30 to 18:30: 74 people and one popcorn machine
6  2022-12-08                                                                                 holiday
7  2022-12-12                                                               2nd-floor hallway painted
       person  \
0  Seu Valter   
1       Tainá   
2     Edvaldo   
3  Dona Irene   

                                                                                                                                                                                        statement  
0  I've lived here for 30 years. We didn't have a single outage in the week before she arrived. After she arrived, there were five. That's what you get with an electric oven in an old building.  
1                          My oven draws 5 kilowatts, and I use it almost every day. If it were the oven, the power would go out almost every day. One of those times, I wasn't even in Salvador.  
2     When it goes out, I'm the one who goes down to turn it back on. The main breaker trips above 60 kilowatts. On an ordinary day, in the middle of the afternoon, we're at about half of that.  
3                                                                    All I know is that twice my popcorn was left raw inside the microwave. And I wasn't the only one complaining in the hallway.
```

**The one that stands out is November 22.** It was in the morning, with the oven off. The book records the elevator technician's visit, from 10:00 to 11:30, with a **welding machine**. The power went out at 10:20, during the visit, and consumption jumped from 24 to 64 kW from one reading to the next. That is what a big machine being turned on looks like. Nobody wrote "it was the welding": the conclusion is yours, and it is a strong one.

**The other four are alike.** Consumption stayed low and still for almost an hour, began to go up some five minutes before, and jumped. With the welding, there was no such rise: a single machine was turned on. Dona Irene tells what the numbers don't show: the popcorn was in the microwave, and she "wasn't the only one". Many people went to the kitchen **at the same time**. What is missing is why.

## Mission 5: what the data doesn't tell

The four dates are **Brazil's matches in the 2022 World Cup**. The outage always came at the same minute, not at the same time of day:

| Day | Match | Kickoff (Brasília) | Outage | Minutes later |
|---|---|---|---|---|
| Nov 24 | Brazil x Serbia | 16:00 | 16:52 | 52 |
| Nov 28 | Brazil x Switzerland | 13:00 | 13:51 | 51 |
| Dec 2 | Cameroon x Brazil | 16:00 | 16:53 | 53 |
| Dec 9 | Croatia x Brazil | 12:00 | 12:51 | 51 |

The first half lasts 45 minutes, plus stoppage time. Minute 51 or 52 falls at **halftime**.

Two sources, both in Portuguese: [Agência Brasil](https://agenciabrasil.ebc.com.br/esportes/noticia/2022-11/richarlison-decide-e-brasil-inicia-copa-com-vitoria-sobre-servia), on the first match, and [Canal Solar](https://canalsolar.com.br/jogos-do-brasil-na-copa-registraram-queda-no-consumo-de-energia), which gives the times of the other matches and already mentions power consumption. If it doesn't open, [Diário do Nordeste](https://diariodonordeste.verdesmares.com.br/jogada/fifa-divulga-tabela-detalhada-da-copa-do-mundo-veja-horarios-dos-jogos-do-brasil-1.3212374) has the first three, and [Money Times](https://www.moneytimes.com.br/brasil-x-croacia-confira-o-horario-e-onde-assistir-ao-jogo-desta-sexta-9-12/), the one against Croatia.

This is the strongest clue so far. When the match moved from 16:00 to 13:00, the outage moved with it. The afternoon cakes, from 16:00 to 18:00, don't explain that.

## Mission 6: Seu Valter's reply

**The fair comparison.** For each time in Edvaldo's table, see what happened between minutes 45 and 65:

```python
usage = pd.read_sql("SELECT * FROM usage", database, parse_dates=["turned_on", "turned_off"])
oven = usage[usage["equipment"].str.startswith("oven")]

matches = pd.read_csv("edvaldos-table.csv")
matches["brazil"] = matches["match"].str.contains("Brazil")
starts = matches.groupby("start")["brazil"].max().reset_index()  # simultaneous matches become one row

rows = []
for _, match in starts.iterrows():
    halftime = pd.Timestamp(match["start"]) + pd.Timedelta(minutes=50)
    piece = window(match["start"], before=0).loc[45:65]
    rows.append({
        "start": match["start"],
        "brazil": match["brazil"],
        "oven": ((oven["turned_on"] <= halftime) & (halftime < oven["turned_off"])).any(),
        "highest_kw": piece.max(),
        "went_out": piece.min() == 0,
    })
halftimes = pd.DataFrame(rows)

print(halftimes.groupby(["brazil", "oven"]).agg(occasions=("went_out", "size"), outages=("went_out", "sum"), highest_kw=("highest_kw", "max")))
print(halftimes[halftimes["brazil"]])
```

```text
              occasions  outages  highest_kw
brazil oven                                 
False  False         36        0        29.9
       True          13        0        34.4
True   False          1        1        64.0
       True           4        3        68.0
               start  brazil   oven  highest_kw  went_out
15  2022-11-24 16:00    True   True        68.0      True
30  2022-11-28 13:00    True   True        67.0      True
39  2022-12-02 16:00    True  False        64.0      True
45  2022-12-05 16:00    True   True        32.0     False
48  2022-12-09 12:00    True   True        68.0      True
```

Read the four groups:

- **Other teams' match, with the oven on:** 13 halftimes, **no** outages. The oven was there and nothing happened.
- **Brazil match, without the oven:** one halftime, one outage. It was on December 2, with Tainá away.
- **Brazil match, with the oven:** four halftimes, three outages.
- **Neither one:** no outages.

What changes the result is Brazil on the field, not the oven. (If you only used the afternoon matches, the groups of other matches get smaller, and the conclusion is the same.)

And the welding outage, on November 22? There was a match at 10:00 that day, but the power went out at minute 20 and was already back by minute 45. Outside the window, it doesn't count.

> **The weak point:** Brazil only played five times, and **only once** without the oven. That is too little to trust this table alone. That is why the other evidence matters: the outage changed its time along with the match, the peak goes over the limit even without the oven, and the whole country did the same.

**The first argument.** The 22-times calculation mixes very different hours. Brazil's matches bring orders **and** bring the rush to the kitchen. A third thing moves the other two. Outside Brazil's halftimes, the oven worked for more than 50 hours, and the power didn't go out **a single** time:

```python
hours = (oven["turned_off"] - oven["turned_on"]).dt.total_seconds().sum() / 3600
print("Oven hours:", hours, "| Outside Brazil's halftimes:", round(hours - 4 * 20 / 60, 1))
```

```text
Oven hours: 58.0 | Outside Brazil's halftimes: 56.7
```

**And without the oven?** Take the 5 kW off the moment of each outage:

```python
for went_out, is_on in zip(outages["went_out"], outages["oven"]):
    peak = window(went_out, before=5, after=0).max()
    without_oven = round(peak - (5 if is_on == "yes" else 0), 1)
    print(went_out, "| peak:", peak, "| without the oven:", without_oven, "| would it go out?", without_oven > 60)
```

```text
2022-11-22 10:20 | peak: 64.0 | without the oven: 64.0 | would it go out? True
2022-11-24 16:52 | peak: 68.0 | without the oven: 63.0 | would it go out? True
2022-11-28 13:51 | peak: 67.0 | without the oven: 62.0 | would it go out? True
2022-12-02 16:53 | peak: 64.0 | without the oven: 64.0 | would it go out? True
2022-12-09 12:51 | peak: 68.0 | without the oven: 63.0 | would it go out? True
```

Without the oven, consumption would still go over 60 kW every time. The power would go out just the same.

> **Be fair to Seu Valter.** The oven isn't invisible: it put 5 kW on top of a building that was already at its limit. If the neighbors had drawn a little less, it could have made the difference. On these five days, it didn't.

**The second argument.** On December 5, Brazil played, the oven was on and the power didn't go out. The book explains it: there was a **get-together in the party room**, with 74 people, in a building of some 80 residents, and **one** popcorn machine. Almost everyone was there. Very likely, they watched the match there. The peak was 32 kW. The match doesn't bring the power down on its own. What does is each apartment turning on its microwave in the same minute. The day that seemed to disprove the explanation helped make it more exact.

## Mission 7: the whole country

```python
load = pd.read_csv("https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/curva-carga-ho/CURVA_CARGA_2022.csv", sep=";")
load.columns = ["code", "region", "time", "mw"]
load["time"] = pd.to_datetime(load["time"])

northeast = load[(load["region"] == "NORDESTE") & load["time"].between("2022-11-07", "2022-12-14 23:00")].copy()
northeast["day"] = northeast["time"].dt.strftime("%Y-%m-%d")
northeast["hour"] = northeast["time"].dt.hour
northeast["weekday"] = northeast["time"].dt.day_of_week

brazil_starts = starts.loc[starts["brazil"], "start"]
ordinary = northeast[~northeast["day"].isin(brazil_starts.str[:10])]
normal = ordinary.groupby(["weekday", "hour"])["mw"].mean().rename("normal")
northeast = northeast.join(normal, on=["weekday", "hour"])
northeast["difference"] = ((northeast["mw"] / northeast["normal"] - 1) * 100).round(1)

for kickoff in brazil_starts:
    start = pd.Timestamp(kickoff)
    match = northeast[northeast["time"].between(start, start + pd.Timedelta(hours=1))]
    print(kickoff, match["difference"].tolist())
```

```text
2022-11-24 16:00 [-11.7, -8.6]
2022-11-28 13:00 [-8.5, -11.7]
2022-12-02 16:00 [-16.2, -13.5]
2022-12-05 16:00 [-14.1, -10.0]
2022-12-09 12:00 [-13.7, -16.7]
```

In the two hours from kickoff, the Northeast drew 8% to 17% less power than on an ordinary day. In all five matches, the whole region stopped, just like Edifício Maresia. (One of the "ordinary" days, December 8, was a holiday. Taking it out changes the Thursday numbers a little, but not the conclusion.)

**And the halftime jump?** It doesn't show, because each row is the average of an hour. In the building itself, the average hides it too:

```python
hour = consumption[consumption["time"].between("2022-12-05 16:00", "2022-12-05 16:55")]["kw"]
print("December 5, from 16:00 to 17:00 | highest:", hour.max(), "| average:", round(hour.mean(), 1))
```

```text
December 5, from 16:00 to 17:00 | highest: 32.0 | average: 23.0
```

The one who measured it minute by minute was the ONS itself, and the press reported it (both in Portuguese):

| Match | The jump at halftime | Source |
|---|---|---|
| Serbia | About 2,600 MW, or 4% of the country's load | [IstoÉ Dinheiro](https://www.istoedinheiro.com.br/carga-de-energia-reduziu/), with Reuters |
| Croatia | 2,000 MW in nine minutes, or 3% | [Brazil Journal](https://braziljournal.com/na-copa-o-desafio-do-ons-e-garantir-a-tv-ligada-e-a-cerveja-gelada/) |

The director of the ONS gives the same explanation as Dona Irene: at halftime, people open the fridge and turn on the microwave.

**What does this prove?** That the effect exists and is big, all over the country. **What it doesn't prove:** that it was the cause at Edifício Maresia. For that, you needed the building's data. It is the two things together that convince.

## Mission 8: tell the residents

![Model dashboard: a title with the verdict, the consumption lines lined up by the minute of the match with the 60 kW limit, the bars with occasions and outages in each situation, the recommendation and the source](images/model-dashboard.png)

**The recommendation, with a number:** the worst moment reached 68 kW. To stay under 60, you need to cut a little more than 8 kW. At 1.2 kW each, that is **seven microwaves** fewer at the same time, and even then the building would be at 59.6 kW, right at the limit. With some slack, **ten**: 56 kW. The party room has already shown it can be done: on December 5, the peak was 32 kW.

**And the final, on Sunday, December 18?** Brazil is already out. During the other teams' matches, the building barely moved. A final may be different, and the data doesn't have one. A big screen in the party room costs little and settles the doubt.

## Model conclusion

> **Why the accusation seemed right:** the outages only came after Tainá did, the oven was on in three of the five, and the rate was 22 times higher.
>
> **The different outage:** November 22. It was the elevator's welding machine.
>
> **The other four:** halftimes of Brazil's matches in the World Cup (Agência Brasil and Canal Solar).
>
> **My comparison:** with the oven on, at halftime of other matches, 13 occasions and no outages. Without the oven, at halftime of a Brazil match, one occasion and one outage.
>
> **If the oven didn't exist:** consumption would still go over 60 kW, and the power would go out.
>
> **My answer to the two arguments:** the match brings the orders and also the rush to the kitchen, and that is why the oven and the outages go together. On December 5, the neighbors were in the party room, with a single popcorn machine.
>
> **The weak point:** only five Brazil matches, and only one without the oven.
>
> **What the official data confirms:** the region stopped in all five matches. **What it doesn't show:** the halftime jump, because it holds hourly averages. The ONS measured that in another way.
>
> **Should Tainá pay the fine?** No.
>
> **My recommendation:** everyone together in the party room, with a big screen. Or some ten fewer microwaves at halftime.
>
> **What would make me change my mind:** an outage with the oven on during an ordinary day, or peaks that stayed under 60 kW without it.
>
> **Confidence:** high for halftime. There are only five matches, but the clues are independent and point the same way.

## What is real and what was made up

| Real | Made up |
|---|---|
| Salvador, the matches and the kickoff times ([open fixtures](https://github.com/openfootball/worldcup.json), converted to Brasília time) | The building, the people, the oven and the outages |
| The load of the Northeast, from the [ONS open data](https://dados.ons.org.br/dataset/curva-carga) (in Portuguese) | The consumption of Edifício Maresia |
| The power jump at halftime, measured by the ONS | The exact minute of each outage, chosen to fall at halftime |

A real breaker doesn't always trip at the same value: it holds more for a short time. The fixed limit of 60 kW simplifies the story.

The sources were checked in December 2026. If any address changes, search for the name of the institution and the date.

## Epilogue

The meeting began at eight and ended at twelve past eight, a record for Edifício Maresia.

Seu Valter looked at the chart on the wall for a good while. Then he took the fine out of his pocket and tore it in four, as he had promised. "The math was right", he grumbled. "It was", said Tainá. "It just wasn't about me."

They voted for the big screen for the final. Edvaldo was put in charge of the only popcorn machine. Dona Irene asked for the minutes to state that her popcorn had been left raw **twice**.

On Sunday, Seu Valter knocked on 302 with a folded sheet of paper. Tainá took a deep breath before opening it. It was an order: a cassava cake, for forty people, to be baked **on Saturday**.

"Just in case", he said.

## What to take from this case

- **Going together isn't causing.** A rate 22 times higher can be true and still mislead.
- **Be suspicious of "it only started after she arrived".** Many things started that month.
- **Fill in the four squares.** The most forgotten one is "the suspect was there, and nothing happened".
- **Look for the third thing.** Here, the match turned on both the oven and the microwaves.
- **Ask: and without it?** If the result would be the same, it didn't decide anything.
- **The case that disproves can teach.** The day without an outage showed that the problem wasn't the match, but everyone in the kitchen.
- **Know what the file is able to show.** An hourly average doesn't see a ten-minute jump.
