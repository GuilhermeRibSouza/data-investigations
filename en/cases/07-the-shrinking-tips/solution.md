# Solution to Case 07

> **Stop here if you haven't written your conclusion yet.** This file gives away the ending.

The code below is one possible path. If yours reaches the same answers, it is also right. Run it in order, because each mission uses what came before.

## Mission 1: get to know the files

```python
import pandas as pd

checks = pd.read_csv("checks.csv")
tables = pd.read_csv("tables.csv")
report = pd.read_csv("report.csv")
statements = pd.read_csv("statements.csv")

print(checks.shape)
print(report)
```

```text
(1172, 10)
   server  august  september
0   Carol    18.3       16.2
1    Dana    19.0       17.3
2   Lívia    19.5        9.5
3  Marcus    17.6       16.9
4    Pete    17.9       17.4
```

There are 1,172 checks. The statements offer three explanations to test:

| Who | Explanation |
|---|---|
| Lívia | The customers don't like her anymore |
| Carol | Her customers started paying in cash |
| Marcus | The back room got dark after the paint job |

And three facts that seem unrelated: large parties ask for Lívia (Dana), the register system changed on September 1 (Pete) and the check for a family party came "with everything included" (Joan).

## Mission 2: redo a check

```python
checks["total"] = (checks["subtotal"] + checks["tax"]
                   + checks["service_charge"] + checks["tip"]).round(2)
checks["percentage"] = (100 * checks["tip"] / checks["subtotal"]).round(1)

print(checks[["check", "subtotal", "tax", "service_charge", "tip", "total", "percentage"]].head(4))
```

```text
   check  subtotal    tax  service_charge    tip   total  percentage
0      1     37.60   2.63             0.0   7.24   47.47        19.3
1      2    165.95  11.62             0.0  32.01  209.58        19.3
2      3     63.75   4.46             0.0   8.70   76.91        13.6
3      4     44.75   3.13             0.0    NaN     NaN         NaN
```

On the first check, 37.60 + 2.63 + 0.00 + 7.24 = 47.47 dollars, and the tip is 19.3% of the subtotal.

The total of the fourth check is blank because the tip is too. pandas doesn't make things up: without one of the values, there is no sum.

## Mission 3: reproduce the report

```python
card = checks[checks["payment"] == "card"]
september = card[card["date"] >= "2026-09-01"]

summary = september.groupby("server")[["subtotal", "tip"]].sum()
summary["percentage"] = (100 * summary["tip"] / summary["subtotal"]).round(1)

print(summary.sort_values("percentage"))
```

```text
        subtotal     tip  percentage
server                              
Lívia    7784.12  736.15         9.5
Carol    4519.19  733.37        16.2
Marcus   5054.02  853.53        16.9
Dana     4628.40  800.11        17.3
Pete     4835.08  839.54        17.4
```

The numbers match the report. **Its math is right**, and the drop is real. What remains is to find out what it measures.

**The traps:**

| Mistake | Lívia's percentage in September |
|---|---|
| Averaging the `percentage` column | 13.8% |
| Using every check, even the ones paid in cash | 7.8% |
| Dividing by the subtotal **with** tax | 8.8% |
| The report's calculation | **9.5%** |

The difference between 13.8% and 9.5% is already a clue: the low tips are on the **larger** checks.

## Mission 4: the blank tips

```python
print(checks["tip"].isna().sum())

blank = checks[checks["tip"].isna()]
print(blank["payment"].value_counts())
```

```text
224
payment
cash    224
Name: count, dtype: int64
```

All 224 checks without a tip were paid in cash. If there was a tip, it stayed on the table and never went through the register. The blank means "we don't know", not "zero".

Did Lívia's customers start paying in cash more often?

```python
checks["month"] = checks["date"].str[:7]
checks["in_cash"] = checks["payment"] == "cash"

livia = checks[checks["server"] == "Lívia"]
print((100 * livia.groupby("month")[["in_cash"]].mean()).round(1))
```

```text
         in_cash
month           
2026-08     15.0
2026-09     17.7
```

Barely: from 15.0% to 17.7%. Besides, the report **only uses checks paid by card**, so paying in cash doesn't even enter the percentage. Carol's explanation doesn't hold.

Compare with her coworkers too:

```python
checks["is_livia"] = checks["server"] == "Lívia"
print((100 * checks.groupby(["is_livia", "month"])[["in_cash"]].mean()).round(1))
```

```text
                  in_cash
is_livia month           
False    2026-08     16.3
         2026-09     23.2
True     2026-08     15.0
         2026-09     17.7
```

Cash went up **more** among her coworkers, from 16.3% to 23.2%, and their percentage fell much less.

## Mission 5: what changed for Lívia?

```python
print(livia.groupby("month").agg(
    checks=("check", "count"),
    people=("party_size", "mean"),
    subtotal=("subtotal", "mean"),
).round(1))
```

```text
         checks  people  subtotal
month                            
2026-08     120     4.3      75.0
2026-09     124     4.3      75.6
```

Almost nothing changed: 120 checks in August and 124 in September, with parties of the same size and similar subtotals. **The customers didn't drift away.**

## Mission 6: large and small parties

```python
with_service = checks[checks["service_charge"] > 0]
print(len(with_service), with_service["date"].min(), with_service["party_size"].min())
print((with_service["service_charge"] / with_service["subtotal"]).round(3).unique())

september = checks[checks["month"] == "2026-09"]
print(september.groupby("party_size").agg(
    checks=("check", "count"),
    lowest_charge=("service_charge", "min"),
    highest_charge=("service_charge", "max"),
))
```

```text
50 2026-09-01 6
[0.18]
            checks  lowest_charge  highest_charge
party_size                                       
1               54           0.00            0.00
2              190           0.00            0.00
3              134           0.00            0.00
4              108           0.00            0.00
5               63           0.00            0.00
6               18          15.84           22.34
7                4          20.21           23.46
8               16          20.26           26.93
9                8          27.58           31.81
10               4          29.70           37.35
```

The service charge starts on **September 1**, the day of the new system, and is always 18% of the subtotal. `unique` shows the different values in a column.

The table shows the limit. Up to **five** people, the highest charge is zero: nobody paid it. From **six** on, the lowest is already above zero: everyone paid it. The rule holds for all 50 parties of six or more, with no exceptions.

Now use that limit to separate the parties, using only the checks paid by card:

```python
checks["large_party"] = checks["party_size"] >= 6
card = checks[checks["payment"] == "card"]

def calculate(data, columns):
    summary = data.groupby(columns)[["subtotal", "tip"]].sum()
    summary["percentage"] = (100 * summary["tip"] / summary["subtotal"]).round(1)
    return summary

print(calculate(card, ["month", "large_party"]))
```

```text
                     subtotal      tip  percentage
month   large_party                               
2026-08 False        23017.22  4246.78        18.5
        True          5662.31  1072.44        18.9
2026-09 False        21132.61  3904.47        18.5
        True          5688.20    58.23         1.0
```

For small parties, nothing changed: 18.5% in both months. For large ones, the tip almost disappeared: from 18.9% to **1.0%**.

This explains Joan's check, which came "with everything included". Customers saw the 18% and didn't leave a tip on top of it. They kept paying for the service, just **in another column**.

> **If your small parties came to 15.7% and 14.1%:** you used every check. For the ones paid in cash, the subtotal goes into the division, but the tip doesn't show up.

And why does this hit Lívia harder?

```python
print(checks.groupby(["month", "server"])[["large_party"]].sum())
```

```text
                large_party
month   server             
2026-08 Carol             4
        Dana              1
        Lívia            38
        Marcus            2
        Pete              5
2026-09 Carol             5
        Dana              3
        Lívia            38
        Marcus            3
        Pete              1
```

Dana was right: large parties ask for Lívia. In September, she served 38 of the 50, more than all her coworkers combined. In August, it was also 38: the parties kept coming.

> **A service charge is not a tip.** In the United States, the customer chooses the tip, and it belongs to the people who serve. A mandatory service charge, common for large parties, is something else: in general, the money belongs to the restaurant, which decides whether to pass it on. The rules vary from place to place. That is why the house rule Walt mentions matters so much. In Brazil, a 10% service charge usually comes on the check too, but customers may decline it and, by law, it is meant for the workers.

## Mission 7: the room or the size?

```python
combined = card.merge(tables, on="table")
print(len(card), len(combined))
print(calculate(combined, ["month", "room"]))
```

```text
948 948
               subtotal      tip  percentage
month   room                                
2026-08 back    6940.78  1314.25        18.9
        front  21738.75  4004.97        18.4
2026-09 back    6756.98   817.97        12.1
        front  20063.83  3144.73        15.7
```

Marcus seems to be right: in the back room, tips fall from 18.9% to 12.1%. But the front room fell too, and nobody painted it. Split by party size:

```python
print(calculate(combined, ["month", "room", "large_party"]))
```

```text
                           subtotal      tip  percentage
month   room  large_party                               
2026-08 back  False         4578.62   867.16        18.9
              True          2362.16   447.09        18.9
        front False        18438.60  3379.62        18.3
              True          3300.15   625.35        18.9
2026-09 back  False         4160.74   795.01        19.1
              True          2596.24    22.96         0.9
        front False        16971.87  3109.46        18.3
              True          3091.96    35.27         1.1
```

In September, the **small parties in the back room** left 19.1%, a little more than those in the front. And the **large parties in the front room** left almost no tip either. **What makes the difference is the size of the party, not the room.** The back room only looked worse because it has more large parties.

The most direct proof is in Lívia's checks:

```python
print(calculate(combined[combined["server"] == "Lívia"], ["room", "month"]))
```

```text
               subtotal     tip  percentage
room  month                                
back  2026-08   3985.69  770.18        19.3
      2026-09   4703.98  460.54         9.8
front 2026-08   3821.28  751.77        19.7
      2026-09   3080.14  275.61         8.9
```

In the front room, where nobody painted anything, her tips fell even a little more than in the back.

## Mission 8: redo the September numbers

```python
def calculate_all(data, columns):
    summary = data.groupby(columns)[["subtotal", "tip", "service_charge"]].sum()
    summary["tip_only"] = (100 * summary["tip"] / summary["subtotal"]).round(1)
    summary["with_service"] = (100 * (summary["tip"] + summary["service_charge"]) / summary["subtotal"]).round(1)
    return summary

print(calculate_all(card, ["server", "month"])[["tip_only", "with_service"]])
```

```text
                tip_only  with_service
server month                          
Carol  2026-08      18.3          18.3
       2026-09      16.2          18.7
Dana   2026-08      19.0          19.0
       2026-09      17.3          18.4
Lívia  2026-08      19.5          19.5
       2026-09       9.5          19.3
Marcus 2026-08      17.6          17.6
       2026-09      16.9          18.3
Pete   2026-08      17.9          17.9
       2026-09      17.4          17.8
```

With the service charge, Lívia goes from 19.5% in August to **19.3%** in September. It is the highest percentage on the staff in both months.

How much was left out, in dollars? Here **every** check counts, because customers who paid in cash also paid the service charge:

```python
owed = checks.groupby("server")[["service_charge"]].sum().round(2)
print(owed.sort_values("service_charge", ascending=False))
print(checks["service_charge"].sum().round(2))
print(card.groupby("server")[["service_charge"]].sum().round(2))
```

```text
        service_charge
server                
Lívia           906.24
Carol           130.11
Dana             73.48
Marcus           72.68
Pete             22.34
1204.85
        service_charge
server                
Carol           109.64
Dana             51.76
Lívia           767.48
Marcus           72.68
Pete             22.34
```

**The traps:**

- **Using only card payments.** That is the second table: Lívia would get 767.48 dollars, 138.76 less.
- **Adding `tip + service_charge` row by row.** On the eight cash checks with a service charge, the tip is blank, so the sum is too. That would hide 180.95 dollars. Add up each column first.

## Model conclusion

> **What changed:** on September 1, the new system started adding an 18% service charge for parties of six or more. The amount goes into the `service_charge` column, and the report only adds up `tip`.
>
> **Evidence:** the service charge appears for all 50 large parties in September, and only for them. None of the 63 parties of five paid it. For large parties, the tip fell from 18.9% to 1.0%; for small ones, it didn't change. Joan's check confirms it by another route.
>
> **Why Lívia:** large parties ask for her. In September, she served 38 of the 50.
>
> **Explanations ruled out:** the customers didn't drift away, because business is the same. Cash doesn't explain it, because the report only uses card payments. The paint job doesn't explain it, because small parties in the back room tipped normally.
>
> **What to do now:** pay the staff 1,204.85 dollars: 906.24 to Lívia, 130.11 to Carol, 73.48 to Dana, 72.68 to Marcus and 22.34 to Pete. The tables show how much was charged. That this money belongs to the staff comes from the house rule, as told by Walt. After that, add tips and service charges together in the report and tell the staff whenever the system changes a rule.
>
> **What the data does not show:** the tips left in cash, what each customer thought of the service and who set up the system. We know the service charge wasn't passed on because Walt said so, not from the tables.
>
> **Confidence:** high on the cause of the drop, because the amount that vanished from one column shows up in the other. Also high on the amount owed, as long as Walt's information is right.
>
> **What I would tell Lívia:** your customers still like you. It was the spreadsheet that looked in the wrong place.

## Epilogue

On Tuesday, Walt gathered the staff before opening the doors. He explained the mistake, apologized for not having checked the new system and handed each server an envelope. Lívia's was the thickest.

She went through the table line by line, as she had promised. Only then did she smile and ask whether table 13 was booked for Saturday. It was: a birthday party of ten, with a request in the notes field: "with Lívia, please".

The apron stayed. On Friday, the pão de queijo was gone before seven.

## What to take away from this case

- **A correct number can answer the wrong question.** The report added things up properly, but only part of what the customer paid.
- **When something drops suddenly, ask what changed in the records.** Not every drop happened in the real world.
- **Blank is not zero.** Find out why something is missing before filling it in.
- **Compare things of the same kind.** The room looked guilty until the parties were split by size.
- **The average of the percentages is not the percentage of the total.** When the two are very different, something is going on in the larger checks.
- **Behind every metric there is a person.** Check before you conclude, especially when the conclusion weighs on someone.
