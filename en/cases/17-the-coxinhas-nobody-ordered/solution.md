# Solution to Case 17

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

This is one possible path, not the only one. The code follows the order of the missions, and each block uses what came before.

**In short:** Nina didn't walk away from the cell phone. On October 4, 2021, **WhatsApp went down all over the world**. Those who measured the failure say 12:39 or 12:40, Brasília time, one or two minutes after the last order.

## Mission 1: the size of the damage

```python
import sqlite3

import matplotlib.pyplot as plt
import pandas as pd

database = sqlite3.connect("case17.db")
pd.set_option("display.max_colwidth", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

print(pd.read_sql("SELECT * FROM production WHERE strftime('%w', day) = '1'", database))
```

```text
          day  made  sold  left_over
0  2021-09-13   646   637          9
1  2021-09-20   674   662         12
2  2021-09-27   643   632         11
3  2021-10-04   647   487        160
```

The shop made the usual amount: 647 coxinhas. What changed was the **sales**: 487, against 632 to 662 on the other Mondays.

## Mission 2: which channel stopped?

```python
mondays = pd.read_sql("SELECT * FROM orders WHERE strftime('%w', day) = '1'", database)

print(mondays.pivot_table(index="day", columns="channel", values="number", aggfunc="count"))
print(mondays.pivot_table(index="day", columns="channel", values="coxinhas", aggfunc="sum"))
```

```text
channel     counter  message  phone
day                                
2021-09-13       70      120     12
2021-09-20       68      120     12
2021-09-27       69      118     12
2021-10-04       72       34     53
channel     counter  message  phone
day                                
2021-09-13      120      466     51
2021-09-20      111      494     57
2021-09-27      121      454     57
2021-10-04      138      134    215
```

Only the messages dropped: from about 120 orders to 34. The counter stayed practically the same, and the phone **jumped from 12 to 53**. There was no lack of customers. They reached the shop another way.

## Mission 3: what time did it stop, and what time did it come back?

```python
messages = mondays[mondays["channel"] == "message"].copy()
messages["moment"] = pd.to_datetime(messages["day"] + " " + messages["time"])
messages = messages.sort_values("moment")
messages["slot"] = messages["moment"].dt.floor("20min").dt.strftime("%H:%M")

messages.pivot_table(index="slot", columns="day", values="number", aggfunc="count", fill_value=0).plot()
plt.title("Message orders, every 20 minutes")
plt.xlabel("Time")
plt.ylabel("Orders")
plt.show()

messages["wait"] = messages.groupby("day")["moment"].diff()
print(messages.groupby("day")["wait"].max())

oct_4 = messages[messages["day"] == "2021-10-04"]
print(oct_4.loc[oct_4["time"].between("12:20", "19:59"), ["time", "coxinhas", "wait"]])
```

```text
day
2021-09-13   0 days 00:29:00
2021-09-20   0 days 00:33:00
2021-09-27   0 days 00:30:00
2021-10-04   0 days 06:26:00
Name: wait, dtype: timedelta64[us]
      time  coxinhas            wait
646  12:21         2 0 days 00:02:00
648  12:23         5 0 days 00:02:00
649  12:26         5 0 days 00:03:00
651  12:31         4 0 days 00:05:00
652  12:31         4 0 days 00:00:00
654  12:35         6 0 days 00:04:00
655  12:36         5 0 days 00:01:00
657  12:38         2 0 days 00:02:00
658  12:38         5 0 days 00:00:00
749  19:04         4 0 days 06:26:00
758  19:54         4 0 days 00:50:00
```

![Message orders on the four Mondays: on October 4, the line follows the others until around 12:30 and stays at zero until 19:00](images/messages.png)

The last order was confirmed at **12:38**, and the next one, at **19:04**. That is almost six and a half hours, in a channel whose longest silence, on the other Mondays, was at most 33 minutes.

## Mission 4: the suspects in the house

```python
print(pd.read_sql("SELECT time, source, entry FROM log WHERE day = '2021-10-04' ORDER BY time", database))
print(pd.read_sql("""
    SELECT attendant, COUNT(*) AS orders, MIN(time) AS first, MAX(time) AS last
    FROM orders
    WHERE day = '2021-10-04' AND channel = 'phone' AND time BETWEEN '12:39' AND '19:03'
    GROUP BY attendant
""", database))
```

```text
    time                    source                                          entry
0  09:40           shop cell phone                    plugged in, as on every day
1  13:30              card machine                         midday check: all fine
2  14:10                  calendar  Nina left for the dentist; Rui took her place
3  15:00  snack shop on the corner               get 3, pay for 2 promotion began
4  15:05                  calendar                                 Nina came back
  attendant  orders  first   last
0      Nina      42  12:59  18:53
1       Rui       5  14:18  14:56
```

| Suspect | Time | Can it be the cause? |
|---|---|---|
| Nina at the dentist | 14:10 to 15:05 | No. The messages had already stopped an hour and a half earlier, and they didn't come back with her |
| The competitor's promotion | 15:00 | No. It began later. And the counter and the phone didn't lose customers |
| Dead cell phone battery | - | Unlikely. It was plugged in, as on every day |

Nina answered 42 of the 47 phone orders in that period. Rui took the other five, while she was at the dentist. That shows she **was working**. It doesn't yet show why the cell phone went silent.

## Mission 5: what the data doesn't tell

> **The data shows that** the messages stopped at 12:38 and came back at 19:04, while the other channels were working.
>
> **The data doesn't explain why** the shop's cell phone went mute.

Anyone who searches for `October 4 2021` with `messages` or `cell phone` finds the **WhatsApp, Instagram and Facebook** outage, which lasted for hours and hit the whole world. Some sources, all in Portuguese, because they give Brazilian times:

| Source | Start | End |
|---|---|---|
| [CNN Brasil](https://www.cnnbrasil.com.br/tecnologia/whatsapp-volta-a-funcionar-apos-7-horas-fora-do-ar/) | "Around 12:30" | Speaks of 7 hours down |
| [Tecnoblog](https://tecnoblog.net/especiais/o-dia-em-que-o-facebook-caiu-e-todo-o-mundo-foi-afetado/) | "Around 12:50" | - |
| [Diário do Nordeste](https://diariodonordeste.verdesmares.com.br/ultima-hora/tecnologia/confira-o-que-se-sabe-sobre-a-queda-do-whatsapp-e-outros-aplicativos-nesta-segunda-4-1.3143951) | "Around 12:50" | - |
| [Itatiaia](https://www.itatiaia.com.br/ciencia-e-tecnologia/whtaapp-fora-do-ar-relembre-queda-das-redes-sociais-que-assustou-o-mundo-ha-dois-anos/) | - | More than 8 hours, with the first people getting back in "around 19:00" |

None of them is lying. They round, and they don't all talk about the same thing: one counts until the first people got back in, another, perhaps, until everything was back to normal.

## Mission 6: Dona Cotinha's reply

Her argument is good: if the outage was at 12:50, the orders stopped twelve minutes **earlier**. It has two weak points.

**1. "Around 12:50" isn't a measurement.** Another story, just as serious, says 12:30. With that one, the orders would have stopped eight minutes **later**. A rounded time is no good for arguing over twelve minutes.

**2. Someone did measure it.** Two companies that track internet traffic published what their devices recorded:

| Source | What it measured | UTC | Brasília |
|---|---|---|---|
| [Cloudflare](https://blog.cloudflare.com/october-2021-facebook-outage/) | The peak of changes in Facebook's routes, "at around 15:40" | 15:40 | 12:40 |
| [Kentik](https://www.kentik.com/blog/facebooks-historic-outage-explained/) | The drop in traffic volume and the changes in the routes | 15:39 | 12:39 |

```python
for time in ["15:39", "15:40"]:
    print(pd.Timestamp("2021-10-04 " + time, tz="UTC").tz_convert("America/Sao_Paulo"))
```

```text
2021-10-04 12:39:00-03:00
2021-10-04 12:40:00-03:00
```

The last order went in at 12:38. The outage began at 12:39 or 12:40. **The orders didn't stop earlier. They stopped together.**

And the minute or two that are left? That is the normal wait between one order and the next. At lunch on the other Mondays, more than half of the waits were two minutes or longer:

```python
lunch = messages[(messages["day"] != "2021-10-04") & messages["time"].between("12:00", "13:59")]
print(round((lunch["wait"] >= pd.Timedelta(minutes=2)).mean() * 100), "% of the waits")
```

```text
59 % of the waits
```

> **Watch out for Cloudflare's other number.** The same page mentions 15:50 UTC, which becomes 12:50 and seems to prove Dona Cotinha right. But it marks something else: when Facebook's **address** stopped answering on Cloudflare's servers. The routes had already gone down ten minutes earlier. The first time is the start of the problem. The second is a consequence.

> Cloudflare rounds too. But it shows the chart the number came from, and Kentik gets to almost the same minute on its own. That is what gives confidence, not the size of the company.

And why 12:50? The news story doesn't explain. One hypothesis is that this is when the complaints took off: first the service goes down, then people notice, and only then does someone write about it. It is an **interpretation**, but it fits what you learned in Stage 6.

The return matches too: Itatiaia says the first people got back in around 19:00, and the shop got its first order at 19:04.

## Mission 7: how much did it cost?

```python
table = mondays.pivot_table(index="day", columns="channel", values="coxinhas", aggfunc="sum")
ordinary = table.drop("2021-10-04")
print((table.loc["2021-10-04"] - ordinary.mean()).round())

total = table.sum(axis=1)
losses = total.drop("2021-10-04") - total["2021-10-04"]
print("Likely:", round(losses.mean()), "| Lowest:", losses.min(), "| Highest:", losses.max())
```

```text
channel
counter     21.0
message   -337.0
phone      160.0
dtype: float64
Likely: 157 | Lowest: 145 | Highest: 175
```

Looking only at the messages, the loss seems to be **337** coxinhas. But the phone sold 160 more, and the counter, 21 more. In total, the calculation gives some **157** coxinhas, between 145 and 175.

Except that 175 is **impossible**: 160 were left over, and nobody sells a coxinha that wasn't made. So the answer is: some **157**, between **145 and 160**. At 5 reais each, that is about 785 reais.

(The three channels add up to 156, not 157, because of rounding.)

The shop was 100 short of its goal. Even with the **lowest** value, 145, it would have made it. So it is very likely that it would have reached the goal without the outage. It isn't certain: nobody knows how the rest of the month would have gone.

Notice who answered those phone calls. Without Nina's work, the loss would have been much bigger.

## Mission 8: tell Dona Cotinha

![Model dashboard: a title with the answer, the message line with the outage marked at 12:40, the bars by channel, a sentence about Nina and the source of the time](images/model-dashboard.png)

The first chart marks the **measured** time of the outage, with the source. That is what answers the "twelve minutes earlier". The second one shows that the customers went to the phone, where Nina was.

## Model conclusion

> **What the data shows:** on October 4, the message orders stopped at 12:38 and came back at 19:04. The counter stayed the same, and the phone got more than four times the normal number of orders.
>
> **What it doesn't explain:** why the cell phone went silent.
>
> **What happened:** WhatsApp, Instagram and Facebook went down all over the world.
>
> **The sources and the times:** CNN Brasil, around 12:30. Tecnoblog and Diário do Nordeste, around 12:50. Cloudflare, 12:40. Kentik, 12:39.
>
> **Which ones I trusted:** Cloudflare and Kentik, because they measured the traffic and show the charts. The two agree, one minute apart.
>
> **My answer to Dona Cotinha:** 12:50 is a rounded time. By the measured time, the orders stopped together with the outage, not twelve minutes earlier.
>
> **What I ruled out:** the dentist and the promotion, because they began later. And a lack of customers, because they called.
>
> **How many coxinhas were lost:** some 157, between 145 and 160.
>
> **Does Nina deserve the bonus?** Yes. The silence wasn't her fault, and the shop would very likely have reached the goal.
>
> **Confidence:** high for the outage and for the time. Medium to high for the goal, because it is an estimate.

## What is real and what was made up

| Real | Made up |
|---|---|
| Belo Horizonte | The snack shop, the people and the orders |
| The outage of October 4, 2021, and the times in each source | The 12:38 and the 19:04, chosen to match those times |
| The cause: a wrong command during [routine maintenance](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/) disconnected the company's network | Dona Cotinha's message |
| Small businesses that [lost sales](https://istoedinheiro.com.br/sem-aplicativo-de-mensagens-negocios-tem-dia-perdido) that day (page in Portuguese) | The size of this shop's loss |

The sources were checked in December 2026. If an address changes, search for the name of the institution and the date.

## Epilogue

Dona Cotinha read the page twice. Then she asked to see the 12:40 line again.

"One minute," she said. "I was going to take the girl's bonus away because of one minute."

Nina got her bonus, with an apology and a box of coxinhas. She then told them what nobody had asked: that afternoon, with the phone ringing nonstop, she had written the orders down on the back of a calendar. It was still in the drawer, with 42 scribbles.

The shop printed the landline's number on its packaging, in case it happens again. And the 160 coxinhas? Rui confessed that he took a tray to the neighborhood indoor soccer team. They played very badly that night.

## What to take from this case

- **Finding the event is half the work.** The other half is showing that it fits.
- **"Around" is a warning.** Don't argue over minutes with a rounded time.
- **Prefer those who measured.** And see whether someone else, measuring on their own, came close.
- **Convert the time zone before you compare.** And read what each time marks.
- **Ask whether the number is possible.** The average doesn't know how many coxinhas were in the warmer.
- **A good argument deserves a good answer.** Dona Cotinha was wrong, but she made you prove it.
- **See where the customers went.** The channel that dropped overstates the loss.
