# Solution to Case 21: What the ice took

> Read it after you try. If you are stuck on just one part, read only that part: each section starts with the short answer.

## The answer, in five lines

1. **The money.** On September 15, 2025 the ice deduction jumped from **8.9% to 19.7%**, from one day to the next. It took **R$ 673,524.43** from the fourteen vessels in less than two months. The association can claim **R$ 623,522.80**; the rest is ice from illegal cargo.
2. **The cargo.** Between October 4 and November 11, 15 trips brought **271.4 tonnes** declared as "mixed" that never became mixed fish at the plant. They reappeared as **12,355 boxes** of sardine, inside four September lots.
3. **The law.** In Santa Catarina, the Brazilian sardine has a **closed season from October 1 to February 28** (the *defeso*). During it, the plant bought, froze and sold a fish that couldn't be caught, with labels from old lots.
4. **The alibi.** The tracker tells the truth about the **device**. Dorival Küster lies about the **boat**. The device registered to the *Novo Horizonte* is on the *Guarapari*, and the *Guarapari*'s is on his. The registration was never corrected. That night, his boat was at berth 2.
5. **The night.** The records don't support the accident as the police told it. Nivaldo Brum's badge went out at **00:14**, in the middle of a weighing that only ended at 00:40. Inside the plant, with no entry on record, was the badge of **Ivo Haas**, which opened chamber 2, printed 420 labels for a September lot and went out at **00:31**.

The fifth line is the only one where the case doesn't close by itself. See [what goes to the police, and what doesn't](#what-goes-to-the-police-and-what-doesnt).

---

## Question 1: the money

**Answer:** the ice deduction doubled on September 15, 2025, for everybody, on the same day.

```sql
SELECT substr(arrival_local, 1, 10) AS day,
       round(avg(declared_ice_kg * 100.0 / gross_weight_kg), 1) AS ice_pct,
       count(*) AS unloadings
FROM unloadings
GROUP BY day ORDER BY day;
```

| Period | Unloadings | Average ice | Lowest | Highest |
|---|---|---|---|---|
| August 1 to September 14 | 99 | **8.9%** | 7.0% | 10.3% |
| September 15 to November 11 | 125 | **19.7%** | 17.1% | 26.8% |

The change is clean: the last unloading with the old deduction arrived on **September 14, at 20:10**, and the first one with the new deduction on **September 15, at 7:40**. There is no transition. It isn't equipment wear, it isn't the season and it isn't the weather: it's a decision, made on one day.

**Why it isn't the scale.** Edite Fronza says the scale was calibrated on September 10, five days before the change. But that is her word. The argument that stands on its own is another one: a scale out of calibration would get the **gross weight** wrong, not the **proportion** of ice.

### The second piece of evidence: the plant froze more than it paid for

The house rule asks for two sources, and the `unloadings` table is only one. The second is on the production line, which weighs the fish without ice. If the deduction were real ice, the weight paid for and the weight that goes through the line would be almost the same.

Compare without the sardine and without the mixed fish, which have a problem of their own (question 2):

| Period | Paid to the vessels | Went through the line | Line ÷ paid |
|---|---|---|---|
| up to September 14 | 564.0 t | 560.1 t | **99%** |
| from September 15 on | 674.7 t | 757.0 t | **112%** |

Before, the plant froze what it paid for. After, it started freezing **82 tonnes it didn't pay anyone for**. The extra ice it deducted didn't melt: it was fish.

```sql
SELECT sum(tonnes) FROM production
WHERE species NOT IN ('mixed', 'Brazilian sardine')
  AND day > '2025-09-15';        -- the fish goes through the line on the same day or the next
```

### How much each vessel failed to receive

The reference is the ice from before September 15: in the 99 trips up to the 14th, out of every 100 kilos on the scale, **9.00** were ice.

```python
before = d[d["day"] < "2025-09-15"]
base = before["declared_ice_kg"].sum() / before["gross_weight_kg"].sum()      # 0.0900
# for each unloading after the change:
extra_ice = d["declared_ice_kg"] - d["gross_weight_kg"] * base
loss = extra_ice * d["price_per_kg"]
```

| Vessel | Trips | Gross (t) | Ice before | Ice after | Extra ice (t) | Failed to receive | Can be claimed |
|---|---|---|---|---|---|---|---|
| Rainha do Mar | 10 | 129.6 | 9.2% | 18.9% | 12.8 | R$ 106,552.54 | R$ 106,552.54 |
| Pérola Negra | 8 | 96.4 | 8.9% | 19.7% | 10.2 | R$ 76,705.81 | R$ 76,705.81 |
| Netuno | 9 | 84.4 | 9.0% | 19.3% | 8.8 | R$ 60,341.91 | R$ 60,341.91 |
| Novo Horizonte | 9 | 141.5 | 8.5% | 22.2% | 19.2 | R$ 55,908.19 | R$ 38,798.42 |
| São Jorge | 9 | 88.8 | 9.2% | 18.8% | 8.7 | R$ 54,538.32 | R$ 54,538.32 |
| Catarina | 8 | 94.0 | 8.5% | 18.3% | 8.7 | R$ 52,912.87 | R$ 52,912.87 |
| Vitória Régia | 8 | 86.5 | 9.6% | 18.9% | 8.6 | R$ 49,305.71 | R$ 49,305.71 |
| Guarapari | 8 | 108.8 | 9.4% | 19.0% | 11.1 | R$ 48,856.60 | R$ 48,856.60 |
| Andorinha do Mar | 10 | 90.2 | 8.6% | 19.0% | 9.1 | R$ 40,429.45 | R$ 40,429.45 |
| Mar Aberto | 9 | 128.0 | 8.6% | 21.6% | 17.0 | R$ 39,249.80 | R$ 23,461.65 |
| Boa Esperança | 9 | 114.5 | 8.8% | 22.7% | 17.0 | R$ 32,969.98 | R$ 15,866.27 |
| Tainha de Ouro | 7 | 62.9 | 9.1% | 19.3% | 6.0 | R$ 23,269.79 | R$ 23,269.79 |
| Dois Irmãos | 11 | 32.9 | 8.5% | 19.2% | 3.4 | R$ 16,710.52 | R$ 16,710.52 |
| Flor de Maio | 10 | 31.2 | 8.8% | 19.5% | 3.3 | R$ 15,772.93 | R$ 15,772.93 |
| **Total** | **125** | **1,289.8** | | | **143.9** | **R$ 673,524.43** | **R$ 623,522.80** |

**A single reference, or one for each vessel?** The averages per vessel go from 8.5% to 9.6%, and it is tempting to use each one's own. Before that, test whether the difference exists. Each vessel made only 6 to 8 trips before the change, and with so few trips chance alone already produces different averages. Shuffle the 99 deductions among the vessels, many times, and see how many shuffles come up with a difference this big:

```python
def spread(x):
    m = x.groupby("vessel")["ice_pct"]
    return (m.size() * (m.mean() - x["ice_pct"].mean()) ** 2).sum()

shuffled = before.copy()
times = 0
for n in range(500):
    shuffled["ice_pct"] = before["ice_pct"].sample(frac=1, random_state=n).values
    times += spread(shuffled) >= spread(before)
print(times / 500)
```

It happens more than a third of the time. The vessels don't have an ice of "their own": the fleet average, with 99 trips, is firmer. If you used each vessel's own, you didn't get the case wrong, and you get R$ 624.2 thousand to claim.

**Add up before dividing, or take the average of the percentages?** The calculation above adds up all the ice and divides by all the weight: 9.00%. The simple average of the 99 percentages gives **8.92%**, because in it a 3-tonne trip weighs the same as a 20-tonne one, and the claim goes up to **R$ 628,608.72**. The first is firmer, because here the charge is per kilo, not per trip. With any reference that is well explained, the amount lands between **R$ 623 thousand and R$ 629 thousand**.

**The detail that separates two stories.** Eleven vessels ended up between 18% and 20%. Three went over 21%: *Novo Horizonte*, *Boa Esperança* and *Mar Aberto*. But it wasn't on every trip. The three have ordinary trips, with 19% or 20%, and **15 heavy trips of "mixed", with 22% to 27%**. Hold on to those 15: they are question 2.

**The number the association can claim** is the one from the 110 ordinary trips: **R$ 623,522.80**. The other **R$ 50,001.64** is ice deducted from the 15 illegal cargoes, and there is nothing to complain about there. Saying this to the client's face is part of the job. So is not throwing away the 12 honest trips of the three vessels: they are worth R$ 78,126.34.

---

## Question 2: the cargo

**Answer:** 271.4 tonnes of "mixed" came in through the dock and became sardine on paper.

Do the simplest balance there is, species by species: what came in through the dock and what became a box.

```sql
WITH dock AS (SELECT declared_species AS species, SUM(gross_weight_kg) / 1000.0 AS came_in
              FROM unloadings GROUP BY declared_species),
     box  AS (SELECT species, SUM(kg) / 1000.0 AS boxed
              FROM stock WHERE boxes > 0 GROUP BY species)
SELECT species, round(came_in, 1) AS came_in, round(boxed, 1) AS boxed,
       round(100 * boxed / came_in) AS pct
FROM dock JOIN box USING (species)
ORDER BY species;
```

| Species | Came in through the dock (gross, t) | Became boxes (t) | Boxes ÷ gross |
|---|---|---|---|
| Bluefish | 211.2 | 192.0 | 91% |
| Chub mackerel | 526.0 | 476.4 | 91% |
| Croaker | 367.4 | 331.5 | 90% |
| Weakfish | 349.5 | 316.1 | 90% |
| **Mixed** | **365.9** | **85.5** | **23%** |
| **Brazilian sardine** | **557.4** | **752.3** | **135%** |

Four species tell you what is normal: out of every 100 gross kilos come 90 or 91 of boxes, and the rest is real ice. The mixed fish loses three quarters of its weight along the way. The sardine **creates** fish.

The two anomalies are the same size. Some 246 tonnes of mixed boxes are missing and some 248 of sardine are left over. The fish didn't vanish and wasn't born: it changed its name.

### Which trips

Before October, the biggest trip of mixed fish was **3.4 tonnes**. Mixed is small fish, gathered little by little. From October 4 on, three vessels start bringing **16 to 21 tonnes** at once:

```sql
SELECT unloading, vessel, arrival_local, gross_weight_kg, checker
FROM unloadings
WHERE declared_species = 'mixed' AND gross_weight_kg > 5000
ORDER BY arrival_local;
```

They are **15 trips**, five from each vessel, with **271.4 tonnes**. Without those 15, the mixed fish goes back to normal: 94.5 gross tonnes, 85.5 of boxes, 90%.

And they don't have a single row in the `production` table. Fish that doesn't go through the line can't become a box.

### Where it went

```sql
SELECT s.lot, l.production_date, l.initial_boxes, sum(s.boxes) AS came_in_later,
       min(s.date) AS first, max(s.date) AS last
FROM stock s JOIN lots l USING (lot)
WHERE s.boxes > 0 AND s.date > l.production_date
GROUP BY s.lot;
```

| Lot | Born on | With how many boxes | Came in later | When |
|---|---|---|---|---|
| SV-0923 | September 23 | 387 | 4,245 | Oct 7 to Nov 12 |
| SV-0924 | September 24 | 738 | 2,451 | Oct 7 to Oct 27 |
| SV-0929 | September 29 | 1,300 | 2,289 | Oct 8 to Nov 4 |
| SV-0930 | September 30 | 344 | 3,370 | Oct 13 to Nov 12 |
| **Total** | | | **12,355** | |

That is **247.1 tonnes**. Divide it by the 271.4 that came in: **91%**, the same proportion as the other four species. It is the cargo of the 15 trips, now without the ice.

A lot is born on the day the fish is frozen. It can't receive a box later. Of 172 lots, only these four did.

**The independent confirmation** is the printer's log, which knows nothing about the stock:

```sql
SELECT p.lot, sum(p.boxes) AS boxes
FROM labels p JOIN lots l USING (lot)
WHERE substr(p.local_datetime, 1, 10) > l.production_date
GROUP BY p.lot;
```

The same **12,355 boxes**, in the same four lots. In the other 168, every label came out on the day of production.

**And a sign you can see from far away.** On September 30 there were **15,806** boxes of sardine. During the closed season the plant sold **12,157**. On November 12 there were **16,004** left. A stock that sells twelve thousand boxes and doesn't go down is being refilled.

That is what Marlene says in other words: *"a box of fish doesn't age backward"*.

### Marlene's riddle

> "A truck pulled into the yard with twenty tonnes. It left the yard with twenty tonnes. And along the way, three tonnes of sardine were born. Nobody put anything in, nobody took anything out, and the scale is right. How can that be?"

The riddle has two halves, and it is only solved with both.

**First: the name changed.** Nothing was added. The sardine came in through the dock under the name of mixed, at R$ 1.20 a kilo, and left the chamber under the name of September sardine, legal and expensive. The weight never lied; the paper did.

**Second: why three tonnes, and not twenty.** Because three is the fish that the paper had called ice. In a twenty-tonne truck from these trips, the paper takes out almost five of ice and pays for fifteen of fish. The real ice doesn't even reach two. When the cargo becomes boxes, eighteen tonnes show up where only fifteen were paid for. The calculation for the 15 trips, scaled down to one truck:

| In a 20 t truck | Tonnes |
|---|---|
| Fish paid for, on paper | 15.1 |
| Fish that became boxes | 18.2 |
| **Sardine that was "born"** | **3.1** |

These are the two frauds in a single cargo. The ice invents a weight that doesn't exist, to pay the fishermen less; the mixed label hides an expensive fish inside a cheap name. The plant wins on both sides of the same scale.

How much it brought in: the 15 trips were paid for with **R$ 246,391.20**. The same fish, declared as sardine and with 9% ice, would have cost **R$ 938,591.11**. That is a difference of **R$ 692,199.91** in the purchase alone.

### Who checked it

Fourteen of the 15 cargoes have Nivaldo Brum as the checker. This needs to be in your delivery, because the police will ask. The record shows that he opened those unloadings. **It doesn't show whether he knew, whether he was told to, or whether that is why he started taking notes.** Whoever hides this fact from the client to protect the dead man is doing what the plant did.

---

## Question 3: the law

**Answer:** the closed season for the Brazilian sardine, from October 1 to February 28, and a mandatory tracker on twelve of the fourteen vessels.

This part isn't in the data. It has to be looked up, and it has to come from an official source.

**The closed season.** The spreadsheet of closed seasons in force, from the Brazilian Ministry of Fisheries and Aquaculture, has this on row 55:

> Marinho · Sardinha-verdadeira (*Sardinella brasiliensis*) · IN Nº 18, de 10 de junho de 2020 · 01/out · 28/fev · Rio de Janeiro, São Paulo, Paraná e Santa Catarina · Desembarcada · Artesanal e Industrial

In other words: the Brazilian sardine, from October 1 to February 28, in four states, Santa Catarina among them, for both small-scale and industrial fishing.

The full name is *Instrução Normativa SAP/MAPA nº 18*, of June 10, 2020, a federal regulation published in the *Diário Oficial da União*, the official gazette, on June 12, 2020. It changes two articles of IN IBAMA No. 15, of 2009, and the three points that matter here are in them:

- **Catching** it is forbidden from October 1 to February 28, between the parallels 22°00' South, at Cape São Tomé, and 28°36' South, at Cape Santa Marta (art. 4). Itajaí is inside that area.
- **Landing** it is still allowed until **October 3** (sole paragraph of art. 4), for vessels that were already at sea.
- **The stock** that exists on October 3 has to be declared by October 9, and the declaration "must accompany the product to its final destination" (art. 5).

Watch out for old copies of IN 15: the **dates** there are from the previous closed season.

**And the other species?** It is worth checking, so as not to accuse anyone for nothing. The bluefish (*anchova*) also has a closed season in the south, but only from December 1 to March 31 (INI MPA/MMA No. 2, of 2009). The one for the croaker (*corvina*), in the spreadsheet, only applies to the Lagoa dos Patos, a lagoon farther south. None of the other landings in this case is in a closed season.

**Why use a September label.** Fish caught before the closed season can stay in stock and be sold, as long as it is declared. A September box has an explanation. An October box doesn't.

**The document still to be requested.** The stock declaration is the evidence the plant wrote against itself. On October 3 there were **14,993** boxes of sardine. After that day it sold **11,344**. There should be fewer than four thousand left, and there are 16,004. Either the declaration tells the truth, and today's stock has no explanation, or it was false from the start. Sílvia says that it exists.

Confirmation inside the data:

- **No sardine unloading after October 1.** The last one arrived on September 29. And none of the 15 "mixed" cargoes fits in the landing deadline: the first one docked on October 4, at 23:50.
- **No sardine production after October 1.** The last one was on September 30.
- **And even so** chamber 2 received 247 tonnes of it.

**The tracker.** PREPS, the National Program for Satellite Tracking of Fishing Vessels, was created by Joint Regulation No. 2 (*Instrução Normativa Interministerial nº 2*), of September 4, 2006. Participation is mandatory for vessels with a gross tonnage equal to or greater than 50 **or** a total length equal to or greater than 15 meters.

```sql
SELECT vessel, length_m, gross_tonnage, tracker,
       CASE WHEN length_m >= 15 OR gross_tonnage >= 50 THEN 'yes' ELSE 'no' END AS mandatory
FROM vessels ORDER BY length_m DESC;
```

Twelve vessels need one, and have it. Two don't have one, and don't need it: the *Flor de Maio*, 14.2 meters long with a tonnage of 38, and the *Dois Irmãos*, 13.6 meters long with 34. Zenaide is within the law.

Sources to cite in your delivery: the [ministry's spreadsheet of closed seasons](https://www.gov.br/mpa/pt-br/assuntos/pesca/periodo-de-defeso-1/acesse-aqui-a-planilha-com-todos-os-defesos-vigentes), [IN No. 18, of 2020, in the Diário Oficial da União](https://www.in.gov.br/en/web/dou/-/instrucao-normativa-n-18-de-10-de-junho-de-2020-261278240) and the [PREPS page on the Navy's site](https://www.marinha.mil.br/salvamarbrasil/node/25). They are all in Portuguese.

---

## Question 4: the alibi

**Answer:** the tracker really was 38 miles away. The boat wasn't. The device was on another hull.

Whoever accepts the alibi does the right calculation with the wrong data. The registration says that the *Novo Horizonte*'s tracker is **4412**. From 20:00 to 5:00, 4412 stayed between 35.5 and 42.1 nautical miles from the berth, at 2 to 4 knots, which is fishing speed. If that were his boat, the alibi would be perfect.

**The first crack** is that two records from the same night can't both be true. Unloading D0224 says the *Novo Horizonte* docked at 22:10. His tracker says it didn't. One of the two is being read wrong, and you don't choose which one by who you like: you test it.

**The test** is to cross the positions with all the unloadings in November. When a vessel unloads, its device has to be at the berth:

| Unloading | Vessel | Arrival | 4412 was | 7781 was |
|---|---|---|---|---|
| D0204 | Guarapari | November 3, 6:30 | **0 km** away | 80 km away |
| D0206 | Novo Horizonte | November 4, 00:40 | 69 km away | **0 km** away |
| D0218 | Guarapari | November 10, 17:20 | **0 km** away | 53 km away |
| D0224 | Novo Horizonte | November 11, 22:10 | 72 km away | **0 km** away |

The distances are to the berth, at the first position after the weighing started. The calculation is in [Where each tool does its work](#where-each-tool-does-its-work).

Four out of four. The other ten vessels with a tracker match the registration in every November unloading. Only these two are swapped, and one in place of the other: 4412 travels with the *Guarapari*, and 7781 travels with the *Novo Horizonte*. They belong to the same owner.

**When was it?** The positions start on November 1, and at the first unloading of each one they were already swapped. The `tracker_service` table doesn't say there was a swap, but it has only one day when two vessels went through the workshop together: **October 7**, *Guarapari* and *Novo Horizonte*, both with "device removed for inspection and reinstalled". It is the most likely date, and in your delivery it goes in just like that: likely. The swap is proved. The day it happened isn't.

And 7781, that night:

| Time | Where | Speed |
|---|---|---|
| until 18:00 | fishing, more than 25 miles away | up to 4 knots |
| 19:00 to 22:00 | coming back in a straight line | 7 knots |
| **23:00, 00:00 and 1:00** | **less than 50 meters from berth 2** | **zero** |
| 2:00 on | going out again | 6 or 7 knots |

Three independent records put the boat at the dock:

1. **Tracker 7781**, standing still at the berth.
2. **The refueling**: 2,400 liters at pump 2, on November 11, at **22:40**. A dock pump doesn't serve a boat that is 38 miles away.
3. **Unloading D0224**: arrival at 22:10, weighing from 23:05 to 00:40, 19,200 kilos of "mixed" with 26.3% ice. It was the **only unloading that night**.

Notice what these three records prove: where the **boat** was. That Dorival was on board, only he says so, in the interview. Write "the *Novo Horizonte* was at the dock", not "Dorival was at the dock".

**The lesson of this question** matters more than the answer. The tracker wasn't broken, it wasn't tampered with and it didn't lie: it reported the position **of the device** correctly. The mistake was made by whoever read "device 4412" as if it were "*Novo Horizonte*". A correct record, read with one fact missing, clears the wrong person. Keep this in mind: it will happen again in question 5, with a badge.

And note what Dorival's lie was protecting: he landed sardine in the closed season, which would cost the boat, the license and the season of eleven families. His lie hid the **motive**, and that helped keep the case closed as an accident.

---

## Question 5: the night

**Answer:** the records don't support the accident as it was told. Someone used Nivaldo's badge, and the only unexplained presence in the small hours is that of Ivo Haas's badge.

### The timeline

| Time | Record | Source |
|---|---|---|
| 14:52 | Ivo Haas comes in | `badges`, gatehouse |
| **22:05** | **Ivo goes out through the gatehouse** | `badges` |
| 22:10 | *Novo Horizonte* docks at berth 2 | `unloadings`, `positions` |
| 22:40 | 2,400 liters at pump 2 | `fuel` |
| 22:47 | Nivaldo Brum comes in | `badges`, gatehouse |
| 23:05 | the weighing of 19.2 t of "mixed" starts | `unloadings` |
| 23:20 | **high tide**: from here on the tide goes out | `tides` |
| 23:27 | the last of the afternoon crew leaves | `badges` |
| **23:36 to 23:49** | **Ivo's badge in chamber 2** | `badges` |
| **23:58 and 00:06** | **420 labels for lot SV-0930, user Ivo Haas** | `labels` |
| 00:00 to 00:40 | the guard does his round inside, and the booth is empty | guard's statement |
| **00:14** | **Nivaldo's badge records an exit at the gatehouse** | `badges` |
| **00:19 to 00:27** | **Ivo's badge in chamber 2, again** | `badges` |
| **00:31** | **Ivo's badge goes out through the gatehouse** | `badges` |
| 00:40 | last weighing of the unloading | `unloadings` |
| 1:00 to 2:00 | *Novo Horizonte* leaves the berth | `positions` |
| 5:40 | body found at ramp 3 | guard's statement |
| 5:50 | low tide: the tide went out all night | `tides` |

**Which vessel did the 420 boxes come from?** The tempting answer is the *Novo Horizonte*, which was at the berth at that time. It can't be: at 23:58 its cargo was still being weighed. The weight doesn't help, because the last two cargoes are almost the same. The clock does. The only cargo already fully weighed in the plant was the *Mar Aberto*'s, which finished at 9:03 that morning. The 420 boxes from the small hours and the 464 from the next day, from the same lot, add up to 884, or 92% of its gross weight. The *Novo Horizonte*'s only got labels in the afternoon and evening of the 12th, in lot SV-0923. That is why the forklift was working with the line stopped.

### Before you use something strange, measure what is normal

A strange record is only evidence if it is rare. Count each one over the twelve days:

| What happened that night | And on the others? |
|---|---|
| Nivaldo leaves before 6:00 | never: in the other 11 exits, he left after 7:00 |
| The checker leaves before the last weighing | never: 0 in the other 26 unloadings in November |
| A person with two exits in a row at the gatehouse | never: 22 people, only Ivo |
| A badge opens a chamber without having entered the plant | never: only Ivo's, twice |
| Label printed with the owner of the login outside the plant | never: 0 in the other 38 print runs in November |
| Label printed between 22:00 and 7:00 | never: 0 in the other 312 |
| Ivo goes home before 23:00 | never: on the other days, always after 23:00 |

Seven things that never happen, all of them in two and a half hours.

### Three things that don't add up

**1. The exit that wasn't Nivaldo's.** The police version is this: he left early, walked down to the ramp, which is outside the wall, and slipped. The 00:14 record seems to confirm it. But he would have left in the middle of the weighing, 26 minutes before the end, almost seven hours before the end of his shift, on foot, with his motorcycle in the yard, something he didn't do on any of the other 11 nights.

The badge measures the **badge**, not the person. It is the same lesson as the tracker. And the effect of that record was exact: it put Nivaldo outside the wall, and took the plant out of the story.

Nobody saw that exit. The guard says that every night, at midnight, he leaves the booth for some forty minutes. The two exits in the small hours, the one at 00:14 and the one at 00:31, fall inside that round. It is only his word, so it goes into the delivery as a question: who knew about that schedule?

**2. The badge that came back by itself.** Ivo's went out at 22:05 and, with no entry after that, opened chamber 2 at 23:36. It came back in without going through the reader, and the dock gate was open because of the unloading.

His three excuses fall one by one, and **in his own words**:

- *"The badge lives on the table in the scale room."* Not that night. He says he left at ten, and the badge recorded that exit. If it left with him, it wasn't on any table.
- *"The login is shared."* In the other 38 print runs in November, whoever signed the label was always in the plant. And Ivo had never printed anything in more than three months.
- *"I came back for my phone. I went in and out."* He only says this to someone who shows him the 00:31 exit. Between the first record and the last there are **55 minutes**, two visits to chamber 2 and 420 labels. And, by saying it, he contradicts the first excuse.

**3. The tide.** The body was at **ramp 3**, 2,390 meters from the river mouth. The tide went out without stopping from 23:20 to 5:50, and when it goes out the river runs toward the mouth.

| Place | Meters from the mouth |
|---|---|
| berth 2, where he worked | 2,300 |
| gatehouse | 2,360 |
| **ramp 3, where the body was found** | **2,390** |
| chamber door | 2,400 |
| old jetty, behind the chambers | 2,420 |

Whoever falls in at berth 2 is carried **away** from ramp 3. So he went into the water at the ramp itself or upriver from it. The tide doesn't rule out the ramp: the only thing that says he got there is the 00:14 exit, and that one doesn't hold up. Upriver from the ramp, at the water's edge, there is only the old jetty, unused and unlit, thirty meters farther on, behind the chambers.

This doesn't prove a crime. It proves that he didn't fall in where he was working.

### What goes to the police, and what doesn't

**Documentary evidence, which stands on its own:**

- the ice fraud, with the date of the change and the amount per vessel (the September 12 memo is what the manager **says** exists: request the document before you cite it);
- the 12,355 boxes of sardine that entered finished lots, with the label for each one;
- the entry and the sale of sardine during the closed season;
- the swapped trackers, and the *Novo Horizonte* at the berth;
- that Nivaldo's badge went out before the end of the weighing, unlike on every other day;
- that Ivo Haas's badge and login were active inside the plant from 23:36 to 00:31, after he says he had left.

**Strong indications, which need forensics and a detective, not an analyst:**

- that Nivaldo didn't go out through the gatehouse at 00:14, and someone else used his badge;
- that he fell into the water behind the cold chamber;
- that Ivo Haas had anything to do with the death.

**What weakens the suspicion, and has to be written down:**

- The dock gate was open. Someone from outside could come in without leaving a record, and the crew of the *Novo Horizonte* was there.
- Everaldo Rocha is also in cold storage and wears the same jacket. At 23:30, the time of the argument Dorival says he saw, he was on record in chamber 1, and so was Jair Steiner. But between 23:52 and 00:34 there is no record of Everaldo at all.
- If Ivo wanted to disappear, why did he go out through the gatehouse, with his own badge, when the dock gate was open? The records don't answer that.
- Nobody knows what time Nivaldo died. The last person who says they saw him is Dorival, at around 23:30, and he has already lied once.
- A river's current doesn't turn at the very minute of high tide, and rain changes everything. Calculating how a body drifts is a job for a forensic expert.

Everaldo and Jair were in the plant all night. The two of them only opened **chamber 1**, with an entry at the gatehouse and without printing anything. Chamber 2, after 23:00, belonged to Ivo's badge alone.

That is the right answer to question 5: **name what is proved, name what is suspicion, and don't mix the two.** Whoever writes "Ivo Haas is the killer" with this evidence is doing the same thing the police did when they wrote "accident": closing a case with the most comfortable conclusion.

---

## Where each tool does its work

A right conclusion without the path to it doesn't count as a delivery: nobody can check it. These are the points where each tool does what the others would do badly.

### SQL: the whole night in a single query

Each table tells one piece. `UNION ALL` puts them all in the same line:

```sql
SELECT * FROM (
  SELECT local_datetime AS time, 'badges' AS source,
         person || ', ' || reader || ', ' || direction AS record FROM badges
  UNION ALL
  SELECT local_datetime, 'labels', user || ', ' || boxes || ' boxes of ' || lot FROM labels
  UNION ALL
  SELECT arrival_local, 'unloadings', vessel || ' docks' FROM unloadings
  UNION ALL
  SELECT start_local, 'unloadings', vessel || ', weighing starts' FROM unloadings
  UNION ALL
  SELECT end_local, 'unloadings', vessel || ', last weighing' FROM unloadings
  UNION ALL
  SELECT local_datetime, 'fuel', vessel || ', ' || liters || ' liters' FROM fuel
  UNION ALL
  SELECT local_datetime, 'tides', type || ' tide' FROM tides
)
WHERE time BETWEEN '2025-11-11 22:00' AND '2025-11-12 06:00'
ORDER BY time;
```

That result is what becomes the timeline on the dashboard. Keep the query in `query` and save it with `pd.read_sql(query, database).to_csv("dashboard/night.csv", index=False, encoding="utf-8-sig")`. On the dashboard, the `night` table stays loose, with no relationship, so that the vessel filter doesn't erase rows from it.

And the badge that went out twice shows up with `LAG`, without searching for any name:

```sql
SELECT * FROM (
  SELECT person, local_datetime, direction,
         LAG(direction) OVER (PARTITION BY person ORDER BY local_datetime) AS previous
  FROM badges WHERE reader = 'gatehouse'
)
WHERE direction = previous;
```

One row in twelve days: Ivo Haas, November 12, 00:31.

### Python: the alibi, with two clocks

The tracker speaks every hour, and the vessel docks at any minute. `merge_asof` brings to each unloading the first position after the weighing started. Nobody needs to tell you where the berth is: it is where the vessels usually are when they unload.

```python
pos = pd.read_sql("SELECT * FROM positions", database, parse_dates=["local_time"])
nov = pd.read_sql('''SELECT unloading, vessel, tracker, start_local
                     FROM unloadings JOIN vessels USING (vessel)
                     WHERE start_local >= '2025-11-01' AND length_m >= 15''',
                  database, parse_dates=["start_local"])

joined = pd.merge_asof(nov.sort_values("start_local"), pos.sort_values("local_time"),
                       left_on="start_local", right_on="local_time",
                       by="tracker", direction="forward")
berth = joined["latitude"].median(), joined["longitude"].median()
joined["km"] = distance_km(joined["latitude"], joined["longitude"], *berth).round(1)
print(joined.loc[joined["km"] > 1, ["unloading", "vessel", "tracker", "km"]])
```

There are 23 unloadings, and only four don't match: the four from Dorival's two boats. The chart you were asked for is the distance to the berth, hour by hour, for the two devices, in the same figure:

```python
pos["miles"] = distance_km(pos["latitude"], pos["longitude"], *berth) / 1.852
night = pos[pos["local_time"].between("2025-11-11 14:00", "2025-11-12 06:00")]
for device in ["4412", "7781"]:
    one = night[night["tracker"] == device]
    plt.plot(one["local_time"], one["miles"], marker="o", label=device)
plt.ylabel("nautical miles to the berth"); plt.xticks(rotation=45); plt.legend(); plt.show()
```

### Power BI or Tableau: the loss that answers the click

Connect `unloadings` to `payments` by `unloading`, and to `vessels` by `vessel`. **In Power BI,** create the three measures:

```dax
Base ice = CALCULATE(DIVIDE(SUM(unloadings[declared_ice_kg]), SUM(unloadings[gross_weight_kg])), ALL(unloadings), unloadings[arrival_local] < DATE(2025, 9, 15))
```

```dax
Loss = SUMX(FILTER(unloadings, unloadings[arrival_local] >= DATE(2025, 9, 15)), (unloadings[declared_ice_kg] - unloadings[gross_weight_kg] * [Base ice]) * RELATED(payments[price_per_kg]))
```

```dax
Claimable loss = CALCULATE([Loss], FILTER(unloadings, NOT (unloadings[declared_species] = "mixed" && unloadings[gross_weight_kg] > 5000)))
```

The cutoff can be anything between 5 and 16 tonnes: the biggest ordinary trip of mixed fish has 4.3, and the smallest of the 15 has 16.4. For the month filter, create the column `Month = FORMAT(unloadings[arrival_local], "yyyy-MM")`.

**In Tableau,** three calculated fields, `Base ice`, `Loss` and `Claimable loss`, the last two with **Sum**:

```text
{FIXED : SUM(IF [Arrival Local] < #2025-09-15# THEN [Declared Ice Kg] END) / SUM(IF [Arrival Local] < #2025-09-15# THEN [Gross Weight Kg] END)}
```

```text
IF [Arrival Local] >= #2025-09-15# THEN ([Declared Ice Kg] - [Gross Weight Kg] * [Base ice]) * [Price Per Kg] END
```

```text
IF NOT ([Declared Species] = "mixed" AND [Gross Weight Kg] > 5000) THEN [Loss] END
```

**The click test:**

| Question | What to click | Answer |
|---|---|---|
| Zenaide, October only | vessel *Flor de Maio*, month of October | **R$ 11,380.01** |
| The owner who lost the most | loss by owner | **Armação Três Marias**, with three vessels: **R$ 232,564.06** |
| Dorival, what can be claimed | owner Dorival Küster, claimable loss | **R$ 87,655.02**, out of a total of R$ 104,764.79 |
| The species with the biggest loss | loss by species | **weakfish: R$ 155,920.06** |

Only the third question changes depending on the measure: in the other three there is no illegal cargo, and the loss is the same as what can be claimed. If you used another reference, the four values change a little, and that's fine: with the simple average of the percentages, they go up by less than 1%, and no first place changes. What matters is that the dashboard and the notebook say the same thing. If the total loss on your dashboard isn't **R$ 673,524.43**, the most common cause is the price being read with the wrong decimal separator. The second is the base ice vanishing when you filter October: it has to keep looking at what came before September 15.

---

## The three hypotheses

| Hypothesis | Why it is reasonable | What weighs against it |
|---|---|---|
| **Accident.** Wet ground, a ramp with no handrail, a 58-year-old man in the small hours | It is what the report says, it is what the manager believes in good faith, and there have been falls there before | The tide rules out the berth. To fall at the ramp, he would have dropped the weighing halfway and left on foot, without his motorcycle, something he never did |
| **Robbery.** The notebook vanished, and the dock in the small hours is no man's land | The gate was open | The wallet with money and the watch stayed. Only the notebook vanished, and a notebook is worth nothing to a thief. It was taken by someone who cared about what was written in it |
| **Dorival, the captain who fought with him on the radio** | He fought in front of everybody, a week earlier, lied about where he was and **was at the dock** | There is no record that rules him out, and it is honest to say so. But the badge, the login and chamber 2 aren't his, and the lie has another explanation, which can be confirmed: the closed season |

All three deserve a place in your delivery. An investigation that only shows the path that worked shows no work at all.

---

## What the interviews add

None of them carries evidence. All of them point to where to look.

| Person | What they give you | Where to confirm it |
|---|---|---|
| **Sílvia Tomazzoni** | The September 12 memo exists, it is in writing, and **Aldo Vanzin** signed it. The sardine stock declaration also exists. Who has a badge for chamber 2. That the line hasn't processed sardine since October. That Nivaldo asked to talk to her three times | `unloadings`, `production`, `badges` |
| **Dorival Küster** | That the cargo was sardine. That at around 23:30 Nivaldo was arguing at the chamber door with someone in a **blue insulated jacket**. That the **forklift was working** with the line stopped. That Nivaldo **never came back**, and the weighing ended with no checker. That the two devices **came back swapped** from the inspection | `unloadings`, `stock`, `labels`, `badges` |
| **Marlene Cardoso** | That on October 24 they had her print almost a thousand labels for a September lot. That **Nivaldo asked her to count the boxes** in chamber 2. That he asked **how long the printer keeps what it printed**. That **nobody lends their password** for the printer, and she never saw Ivo print. That on the morning of the 12th the **label roll** had shrunk | `labels` (941 for SV-0923 that day, with her user), `stock`, `lots` |
| **Ivo Haas** | Nothing he wants to give. He hands over the fisherman theory, two excuses and one change of story | `badges`, `labels` |

Three of Ivo's lies can be caught with the badges:

- He says Everaldo and Jair go into chamber 2 several times a night. Everaldo does. **Jair's badge never opened chamber 2**, in twelve days.
- He says he left early to make up for **overtime** from the week before. The shift ends at 23:00, and on no other day in November did he leave after 23:32.
- He says he barely knew Nivaldo, because they were on different shifts. When he went home, Nivaldo was already in the plant on eight of the nights on record: the two crossed paths at the change of shift.

And one of Sílvia's sentences isn't a lie, but it misleads. The "protective layer of ice" the buyer asks for exists, and it is called glazing. But it is applied to the **finished product**. It has nothing to do with the ice that comes in the boat's hold, which is what gets deducted from the fishermen.

Two remarks for those who did the interviews:

- **Nivaldo's question about the printer is the whole case in one sentence.** He started out gathering evidence that the fishermen's weight was being stolen, and stumbled onto chamber 2. The log he wanted to know about is the same one that, four weeks later, shows who printed labels in those small hours.
- **Ivo doesn't confess, and he shouldn't.** If your AI made him confess, it broke character. His sheet doesn't say what he did, so a confession there is something the AI made up.

---

## The dashboard

The model is in [images/model-dashboard.png](images/model-dashboard.png). It isn't the only right way, and it is only the image of the page: on yours, the filters for vessel, owner and month sit in a strip at the top.

What a good dashboard for this investigation has:

- **A title that makes a statement**, not a label. "The ice deduction doubled in a single day" says something; "Unloading analysis" says nothing.
- **The change in the ice over time**, with the September 15 line marked. It is the chart that convinces on its own.
- **The money per vessel**, in sorted bars, with the part the association can claim separated from the closed-season cargo.
- **The balance of the mixed fish**: 271.4 t came in, none of it went through the line, 247.1 t showed up in finished lots.
- **The timeline of the night**, from 22:00 to 1:00, with each record at its time.
- **Nobody accused by name.** The model uses the badge number, not the person's name. "Badge C-087 opens chamber 2" is a record. "So-and-so killed him" is an accusation, and it isn't a dashboard's job.

The most common mistake here is to make six pretty charts of true things and not a single sentence. A one-page dashboard has one message; the rest is evidence for that message.

---

## Common mistakes

1. **Delivering only the conclusion.** Without the notebook and without a dashboard that recalculates, nobody can check your numbers, and the plant will say you made them up.
2. **Using 9% without showing where it came from.** Or using each vessel's average without asking whether the difference between them is real. A reference is a choice, and it is exactly what the plant will attack.
3. **Handing the association the total of R$ 674 thousand**, or cutting the three vessels entirely. The first claims ice from illegal cargo; the second throws away 12 honest trips. The separation is by trip, not by vessel.
4. **Proving the ice with a single table.** The second piece of evidence is in the production, and almost nobody looks.
5. **Accepting the tracker**, which is what Dorival wants you to do. Or dismissing it as broken, which is the same mistake from the other side.
6. **Stopping at the ice fraud.** It is big, it has evidence and it is what the client asked for. It is also the part that doesn't explain why someone died.
7. **Calling something evidence when it happens every day.** Before you write "strangely", count.
8. **Closing with "Ivo is the killer".** Or with "it was an accident". Both skip the same step.
9. **Taking what Marlene said for evidence.** She says they had her print. The log is what proves they printed.
10. **Hiding that Nivaldo checked 14 of the 15 cargoes.** It is uncomfortable, and for that very reason it has to be in the delivery.

---

## What this case teaches

It was built on five ideas that you will meet again in the next ones:

1. **The riddle that only makes sense at the end.** Marlene's truck sounds like a guessing game from someone who doesn't want to talk. It is the blueprint of the whole crime, told by someone who couldn't accuse anyone.
2. **The reasonable hypothesis that loses to a detail.** Three good explanations, each one facing the records.
3. **The correct evidence that points the wrong way.** Twice: a tracker that wasn't on the boat, and a badge that wasn't with its owner.
4. **The clue of absence.** The mixed fish that didn't go through the line. The badge entry that doesn't exist. The checker who didn't come back. What is missing speaks as loudly as what is there.
5. **The human ending.** A man wrote down the weight of the boats in a notebook with a blue cover, saying it was fishermen's accounts. He asked to talk to the manager three times, and she put him off all three.

If you got here with the five answers and with the difference between evidence and suspicion written in your delivery, you did the work of a real analyst. The rest is up to the police.
