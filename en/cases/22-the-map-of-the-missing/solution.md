# Solution to Case 22: The map of the missing

> Read it after you try. If you are stuck on just one part, read only that part: each section starts with the short answer.

## The answer, in five lines

1. **The map.** The six points are close together because bodies are found **where somebody walks**. The objects lost on the trails form the same cluster, around the same house. The map says where the people were found. It doesn't say where anybody lives.
2. **The series.** There are **four** deaths, not six: Marcus Tillery, Hannah Boyd, Denise Okafor and Peter Lindqvist. All four took the last line 6 bus on nights when it missed the connection with the last 9. That only happens on **43 of 549 nights**. Four out of four, by chance, is one in **30 thousand**.
3. **The place.** The stop on **Broad St at W 27th St**, on the sidewalk of Halloran Yards. It is the stop with the most boardings of the night, and there isn't **a single** 911 call within 500 meters.
4. **The alibis.** Kimball is in another time zone, one hour behind. Walter Boone's receipt is from **23:58** here, and it clears him. Neal Hargrove's is from **00:58**, and it brings his alibi down.
5. **The name.** The evidence points to **Neal Hargrove**, night guard at Halloran Yards, in the four deaths. **Carol Ann Whitfield** fell from the trail in the dark, on the day the clocks changed. **Dennis Rourke** was killed by someone else, who copied the newspaper, including its mistake.

---

## Question 1: the map

**Answer:** the map proves nothing about Walter Boone. It proves that there are trails there.

The task force's math is right: the center of the six points falls some **80 meters** from his house. The problem is the sentence that came next.

Put on the same map the 240 lost objects that someone found and handed in at the park station:

```python
vic = pd.read_sql("SELECT * FROM victims", database)
obj = pd.read_sql("SELECT * FROM trail_finds", database)
house = pd.read_sql("SELECT * FROM places WHERE place = 'Boone residence'", database).iloc[0]

ax = open_map(frame=[-85.365, -85.315, 34.985, 35.028])
ax.scatter(obj["longitude"], obj["latitude"], s=14, alpha=0.6, color="#257de0", label="lost object")
ax.scatter(vic["longitude"], vic["latitude"], s=120, color="#f47230", edgecolor="white", label="body")
ax.scatter(house["longitude"], house["latitude"], s=120, marker="s", color="#191919", label="Walter's house")
ax.legend(); plt.show()
```

Gloves, caps and bottles make the same cluster. Nobody would say that whoever lost the gloves lives in the middle of them.

**The calculation that confirms it.** Draw six objects from the mountainside, many times, and measure how far from the house the center falls:

```python
hillside = obj[obj["latitude"] < 35.03]                     # 213 of the 240; the others are from a park to the north
near = 0
for n in range(5000):
    six = hillside.sample(6, random_state=n)
    near += distance_km(six["latitude"].mean(), six["longitude"].mean(),
                        house["latitude"], house["longitude"]) < 0.5
print(near / 5000)
```

In **52%** of the draws, six gloves "incriminate" Walter within 500 meters. Falling within 100, like the bodies, is rarer, some 3%. But "within 100" was chosen **after** seeing the result, and the whole mountainside fits inside three kilometers. The center of anything found there falls near the house of whoever lives in the middle of it.

**"He found two of the bodies."** He also found **36 of the 240 objects**, 15% of everything, always between 6:00 and 7:30 in the morning. Whoever walks every day in the same place finds whatever there is to find. With a 15% chance on each one, finding two or more out of six happens one time in every four or five.

**"Five of the six victims lived within minutes of him."** That is true, and it is the only good clue in the memo, read backwards. Four of them didn't live close to **him**: they lived on **line 9**.

---

## Question 2: the series

**Answer:** four deaths tell the same story. The other two got on the list because they were found in the same place.

### First, turn words into points

No table says where the victims were last seen. The missing person record has the home address. The rest is in the statements:

| Person | Who saw them | How they told it | What it became |
|---|---|---|---|
| Marcus | Rosa Delgado | "under the whale", at ten past eleven on Wednesday | St. Brendan Hospital, August 14, 2024, 23:10 |
| Hannah | Earl Simmons | "in front of the neon duck", after eleven on Friday | Ducky Wash & Dry, February 21, 2025, after 23:00 |
| Denise | Tasha Reed | "at the door of the old piano factory", before eleven | Corwin Building, May 15, 2025, before 23:00 |
| Peter | Samuel Price | left forty minutes before the "midnight round for Wednesday the 20th" | Hotel Marlow, August **19**, 2025, 23:20 |
| Carol | Robert Whitfield, Leon Tate | "that rock that faces west", her car at Cravens | Sunset Rock, November 3, 2024, in the afternoon |
| Dennis | Grant Sewell | "We closed the store at seven, on Saturday" | store in Brainerd, September 27, 2025, 19:00 |

**Peter's date is wrong in the police file.** The doorman didn't lie and didn't make a mistake. The midnight that opens Wednesday is the instant when Tuesday ends. Forty minutes before that it was still **Tuesday the 19th**. The police copied "Wednesday the 20th" into `missing_on`. The daughter confirms it, without knowing: on Wednesday morning, at breakfast, he was already gone. And so does the bus card: its last tap is from August 19, at 23:23.

Whoever didn't correct the date ended up with three nights instead of four, and the series lost its strength.

### Then, find the cards

The first four stops above are all on **line 6**. The statements tell which card belongs to each person:

| Person | The clue | Possible cards | What decides it |
|---|---|---|---|
| Marcus | "ends in 0619" | 2 | only **2520-0619** boards at the hospital stop |
| Hannah | bought "on the first of October" | 3 | only **3864-4993** boards on E 3rd at N Holly |
| Denise | "ended in 0707" | 2 | only **6087-0707** boards on Dodson at Sherman |
| Peter | the hotel gives out the card | 6 | only **1186-3116** stops being used in August |

The routine of all four is the same: last 6 to the end of the line, last 9 home. On the last night, the second half is missing:

```sql
SELECT t.card, t.date_time, s.name
FROM taps t
JOIN stops s ON s.stop = t.stop AND s.line = t.line
WHERE t.card IN ('2520-0619', '3864-4993', '6087-0707', '1186-3116')
  AND t.line = '6'
  AND date(t.date_time) IN ('2024-08-14', '2025-02-21', '2025-05-15', '2025-08-19')
  AND NOT EXISTS (SELECT 1 FROM taps n
                  WHERE n.card = t.card AND n.line = '9'
                    AND n.date_time > t.date_time
                    AND n.date_time <= datetime(t.date_time, '+60 minutes'))
GROUP BY t.card HAVING t.date_time = max(t.date_time)
ORDER BY t.date_time;
```

| Card | Last boarding on the 6 | Where |
|---|---|---|
| 2520-0619 | August 14, 2024, 23:16 | E 3rd St / Hampton St |
| 3864-4993 | February 21, 2025, 23:09 | E 3rd St / N Holly St |
| 6087-0707 | May 15, 2025, 22:55 | Dodson Ave / Sherman St |
| 1186-3116 | August 19, 2025, 23:23 | E 4th St / Cherry St |

They got on the 6 and never got on the 9. Why?

### The night when the connection fails

"The last bus leaves on time, with or without whoever was about to arrive", Renata Prado explained. The 6 ends at the same stop where the 9 begins. Join the table with itself:

```sql
SELECT six.night, six.actual_arrival AS the_6_arrived, nine.actual_departure AS the_9_left
FROM last_trips six
JOIN last_trips nine ON nine.night = six.night
WHERE six.line = '6' AND nine.line = '9'
  AND six.actual_arrival > nine.actual_departure
ORDER BY six.night;
```

There are **43 nights in 549**, or 7.8%. All four are among them:

| Night | The 6 arrived | The 9 had left |
|---|---|---|
| August 14, 2024, Marcus | 23:40 | 23:36 |
| February 21, 2025, Hannah | 23:39 | 23:37 |
| May 15, 2025, Denise | 23:42 | 23:36 |
| August 19, 2025, Peter | 23:38 | 23:36 |

"Got stranded **again**", Denise wrote.

### Could it be a coincidence?

```python
missed = np.zeros(549, dtype=bool)
missed[:43] = True
draw = np.random.default_rng(22)
times = 200_000
four = sum(missed[draw.choice(549, 4, replace=False)].all() for _ in range(times))
print(four, "in", times)
```

It comes out as **7 in 200 thousand**. The exact calculation is (43 × 42 × 41 × 40) ÷ (549 × 548 × 547 × 546): one in **30,337**. Even if you tested twenty ideas before this one, it is still far too unlikely for chance.

**There is more than one right calculation.** You can draw only from the nights when each of them took the 6, and then it comes out as one in **15,084**. You can account for the fact that you chose four deaths out of six, and then it comes out close to one in a thousand. They all tell the same story. What can't be missing is saying **what** you drew.

And the habit is the opposite. On normal nights, people who usually change from the 6 to the 9 do so **98%** of the time.

### What else the four have in common

- **The card disappeared.** `belongings` is everything each person had with them. Marcus had the lanyard with his ID badge, but not the card he "always" kept together with it. None of the four had their bus card. Wallet, money and cell phone stayed. The newspaper never published that, because nobody had noticed.
- **A ride.** Hannah and Denise said so by text.
- **The clean soles.** "Take a look at the shoes", the medical examiner asked. Whoever walks up there arrives with mud, like Carol's boots. They didn't walk up there.

The cause of death does **not** help to separate them: it mixes the groups, and the medical examiner warned about that.

### Carol Ann Whitfield: a fall

Nothing in the series matches her. It was a Sunday afternoon, the bus card was in her wallet, the boots had mud up to the ankles, and there were "only her footprints".

What happened is on the calendar. Carol did everything by the clock: she went up at half past four, stayed on the rock until six and got to the car by seven, "with light to spare". On Saturday, November 2, 2024, the sun set at **18:45**. On Sunday daylight saving time ended, and the sun set at **17:44** (17:45 in some sources). The same outing, on the same schedule, ended in the dark.

Her last photo is from **17:38**, with the sun touching the horizon. The rock is 2.6 kilometers from the car, along a narrow trail, almost an hour on foot. The body was on the way back. She had no flashlight. At 18:10, Leon Tate got to the parking lot: "It was already dark", and the Subaru was the only car.

"People set their clocks at home and don't set their hike", said Dana Pruitt, who had asked for a sign.

The records support a fall. They don't prove that it was only that, and the final word belongs to the medical examiner.

### Dennis Rourke: another hand

It doesn't match either: a Saturday, at seven in the evening, far from line 6, a man who never "set foot" on a bus, on a night when the 6 arrived on time and the truck didn't leave the yard between 23:00 and midnight.

What seems to tie him to the series is the missing watch. Except that **the series never had a watch in it**. Hannah, Denise and Peter had theirs on their wrists. Marcus never wore one. The one who said the watches had been taken was the newspaper, on **June 8, 2025**, with a single source. Whoever killed Dennis wanted it to look like the same man, and learned from the article. The article also had the map.

Grant Sewell, the business partner, repeats the newspaper's line: "he took Dennis's watch, like he took the others'". He says he went straight home at seven and didn't go out again. A receipt from **Scenic Gas**, at the foot of the mountain, was printed at **21:52** that night, with his card. And by the contract he kept the whole store, if Dennis died before Monday.

That is **suspicion**, and a strong one. It isn't proof: a man can fill up his car and be ashamed to say so, and half the city read the same paper. Ray Colley, who confessed to everything over the phone, talked about the watches too. He was in a hospital in Knoxville when Hannah died.

---

## Question 3: the place

**Answer:** the sidewalk of Broad St at W 27th St, in front of the gate of Halloran Yards, where line 6 ends and line 9 begins.

Three paths get there without depending on one another.

**1. The cards.** It is the last stop of the 6 and the first of the 9. The four of them got on a bus that ends there, and didn't get on the one that leaves from there.

**2. The void.** Draw the 1,400 calls and, on top, the boardings, with the size of the point standing for the count:

```python
calls = pd.read_sql("SELECT * FROM calls", database)
boardings = pd.read_sql("""SELECT s.name, s.latitude, s.longitude, count(*) AS boardings
                           FROM taps t
                           JOIN stops s ON s.stop = t.stop AND s.line = t.line
                           GROUP BY t.stop ORDER BY boardings DESC""", database)

ax = open_map()
ax.scatter(calls["longitude"], calls["latitude"], s=9, alpha=0.5, color="#257de0", label="911 call")
ax.scatter(boardings["longitude"], boardings["latitude"], s=boardings["boardings"] / 6, alpha=0.6, color="#f47230", label="boardings")
ax.legend(); plt.show()

boardings["calls_500m"] = [int((distance_km(s.latitude, s.longitude, calls["latitude"], calls["longitude"]) <= 0.5).sum())
                           for s in boardings.itertuples()]
print(boardings.head(6))
```

| Stop | Boardings | Calls within 500 m |
|---|---|---|
| **Broad St / W 27th St** | **4,617** | **0** |
| E 4th St / Cherry St | 4,191 | 90 |
| Hamilton Ave / Wert St | 778 | 2 |
| McCallie Ave / Magnolia St | 711 | 27 |
| E 4th St / Lindsay St | 650 | 70 |
| E 3rd St / Hampton St | 623 | 8 |

The map has other voids: the river, the mountain, the bend with no houses to the north. They all have an explanation, and nobody goes through any of them at night. This is the only place where **thousands of people** wait for a bus in the dark and nobody ever called the police. Victor Halloran says why. His security takes care of the yard "and of everything around it, from the freeway to the creek. Whatever happens there, my men handle it."

It is the answer to Edna Marsh's riddle. **Every place that people pass through complains about something. She never took a call from paradise** because the place with no complaints at all isn't paradise: it is the place where somebody decides that the complaint doesn't leave.

**3. The people who were stranded and came back to tell about it.** Six people called to talk about a white pickup with a yellow light, or about the man who drove it. They tell the day and the place in their own way:

| Who | "When" | Date | "Where" |
|---|---|---|---|
| Olivia Tran | Halloween night | October 31, 2024 | "at the end of the line" |
| Ben Castellano | the night before Thanksgiving | November 27, 2024 | "The kiosk was already closed" |
| Ruth Ann Mabry | the Sunday the clocks go forward | March 9, 2025 | |
| Jerome Fields | Easter Sunday | April 20, 2025 | "containers stacked up behind me" |
| Priya Raman | June 12 | June 12, 2025 | |
| Kayla Brooks | the night before the Fourth of July | July 3, 2025 | |

All **six dates** are among the 43 nights when the 6 missed the 9. And on all six the Halloran Yards sheet shows the truck leaving between 23:46 and 23:51. Cal Dugan's tow truck, also white and with a yellow light, was in the garage on three of them.

**And the lines on the map.** Connect the place where each person was seen to the place where they were found. The lines of Marcus, Hannah, Denise and Peter go by about 90, 140, 310 and 340 meters from that stop. Carol's and Dennis's go by more than 1.7 kilometers away. It is the drawing that makes anyone get up from their chair, and it is **worth less than it looks**: if you swap the pairs among themselves, 2 of the 24 combinations go by just as close. The lines tell you **where to look**. What proves it are the cards, the times and the void.

---

## Question 4: the alibis

**Answer:** Walter's holds. Neal's doesn't. It is the same fact that does both.

**The fact that isn't in the data.** The line between Eastern and Central time runs along the western limit of Hamilton County ([49 CFR § 71.5](https://www.law.cornell.edu/cfr/text/49/71.5)). Chattanooga is to the east. **Kimball, Jasper and Nashville are to the west, and there it is always one hour earlier.** The store's machine prints the store's time.

**Who gave the warning.** The statements have three cracks, and any one of them is enough:

- **Monica Okafor** read her sister's text at **22:46**, in Nashville. But Denise got on the bus at **22:55**, and the text says she **had already** been stranded. A text doesn't arrive before it happens. With the time zone, it is 23:46: four minutes after the bus arrived.
- **Patty Rowe** complains that the investigator "said he'd call me at eight and he called at seven".
- **Neal Hargrove** says that at 23:58 he was paying the check in Kimball, 27 miles away. His own sheet says he left the yard at **23:50**.

### Walter Boone, night of February 21, 2025

The receipt from the Nickajack Diner says `02/21/2025 10:58 PM`. Paul Renner read 22:58, added thirty-five minutes on the road and concluded that it "leaves time to spare".

| Time here | What happened | Source |
|---|---|---|
| 23:09 | Hannah gets on the 6 | `taps` |
| 23:39 | the 6 arrives at the end of the line; the 9 left at 23:37 | `last_trips` |
| **23:44** | "got a ride, wait up for me" | Brianna Cole |
| 23:52 | the truck leaves the yard | `vehicle_trips` |
| **23:58** | **Walter pays the check in Kimball** | receipt, with the time zone |

To be with Hannah at 23:44 and pay in Kimball at 23:58, he would have to drive 27 miles in 14 minutes: **more than 110 miles per hour**, from the gate to the stool. And Patty says he had been there since nine thirty, her time.

These are two pieces of evidence that don't depend on each other: a card machine and a person.

### Neal Hargrove, night of May 15, 2025

The receipt from the Interstate Travel Stop says `05/15/2025 11:58 PM`. Read the wrong way, it is a perfect alibi: at that time Denise had been stranded for sixteen minutes, and he was 27 miles away.

| Time here | What happened | Source |
|---|---|---|
| 22:55 | Denise gets on the 6 | `taps` |
| 23:42 | the 6 arrives; the 9 left at 23:36 | `last_trips` |
| 23:46 | "Got stranded again. Found a ride" | Monica, with the time zone |
| shortly after | "I heard an engine start" | Curtis Bell |
| **23:50** | **the truck leaves the yard, with Neal** | `vehicle_trips` |
| **00:58** | **Neal pays the check in Kimball** | receipt, with the time zone |
| 1:34 | the truck comes back, with 56.3 more miles | `vehicle_trips` |

He left at 23:50 and paid at 00:58: **68 minutes** for a thirty-five-minute trip. The receipt he kept "for taxes" doesn't say where he was. It says that half an hour is missing.

### Who else had an alibi

- **Otis Grady.** The sheet for August 19 has his name on it, and the truck left at 23:47. But he was at the hospital: a receipt from the cafeteria at 23:51 and one from the parking garage, in at 19:36 and out at 2:14. The sheet comes already printed, and nobody changed the name.
- **Cal Dugan**, the one with the white tow truck. His notebook shows a job in progress on all four nights, between 23:40 and midnight. It is his word on paper, and it isn't enough on its own. What rules him out is the rest: he drives just the same on the good nights and on the bad ones, he wasn't on the street on several of the nights of the reports, and nothing connects him to the booth where the card came from.
- **The park pickup** was never out after 22:30.
- **Grant Sewell.** The 21:52 receipt contradicts his "didn't go out again", but only for the night of Dennis.

---

## Question 5: the name

**Answer:** Neal Hargrove, for Marcus, Hannah, Denise and Peter.

### The evidence

**1. The truck goes out right after each missed connection.** On the Halloran Yards sheet, an ordinary patrol is 1.2 to 1.8 miles. On the four nights there was one extra trip:

```sql
SELECT left_at, returned_at, driver, reason,
       round(odometer_in - odometer_out, 1) AS miles
FROM vehicle_trips
WHERE company = 'Halloran Yards' AND time(left_at) BETWEEN '23:40' AND '23:59'
ORDER BY left_at;
```

| Night | The 6 arrived | The truck left | Came back | Miles | Round trip by road to where the body was found |
|---|---|---|---|---|---|
| Marcus | 23:40 | 23:49 | 00:36 | 7.2 | 7.1 |
| Hannah | 23:39 | 23:52 | 00:28 | 3.6 | 3.5 |
| Denise | 23:42 | 23:50 | 1:34 | 56.3 | 56.1, going through Kimball |
| Peter | 23:38 | 23:47 | 00:28 | 5.1 | 5.0 |

The last column was measured on the OpenStreetMap streets. Any map service gives a similar value. In a straight line it comes out lower, and that is the floor: the odometer can never be below it.

**Now what is normal.** Trips between 23:40 and midnight happened on **16 of the 43** nights with a missed connection, and on **2 of the other 506**. The truck doesn't go out at that time as a routine. It goes out when people are stranded. And only with one guard: on the 13 nights when somebody else was on duty, it didn't go out a single time.

The window wasn't handpicked. Count only the long trips, of more than two miles:

| Window | On the 43 nights with a missed connection | On the other 506 |
|---|---|---|
| 23:40 to 23:59 | 11 | 2 |
| 23:35 to 23:59 | 11 | 3 |
| 22:30 to 1:00 | 11 | 4 |

**And the odometer isn't "old".** Neal claims that in the interview. On the same truck, with the same numbers, **2,196 patrols** came out at 1.2 to 1.8 miles. A faulty odometer would be wrong on any night.

**2. Hannah's card.** Eight days after her death, 3864-4993 is used again: **22 times**, from March 1 to 28, always on the 9, always at that stop. On exactly those days, card 3068-5634, one of the most regular ones at the stop, goes quiet. That is June. She says she was given a card from the **box in the booth**, "on the first Saturday of March". That is the **1st**, the same day as the first boarding, and the sheet says who was on duty: N. Hargrove. Hannah's body would only be found on the 9th.

**3. The alibi that falls apart**, in question 4.

**4. The night that doesn't have his name on it.** On August 19 the sheet says O. Grady. But two receipts put him at the hospital that night, and his statement says why: in August he became a grandfather. The sheet comes already printed with the name on the schedule. Who was in the truck? That night's fuel, at 22:19, was paid with **N. Hargrove's PIN**. On the other eight slips, the PIN always belongs to whoever is on the sheet.

**5. What he said.** "After eleven nobody else comes by here, the stop is empty." On 43 nights, in eighteen months, people were left on that sidewalk. In the interview, Otis talks about it as something everybody knows. And two people who don't know each other, Olivia and Ruth Ann, heard almost the same sentence from the man in the pickup: **nobody else comes by at this hour**.

### What weakens it, and has to be written down

- **Nobody saw him with any of the four.** Curtis Bell heard an engine.
- **The rides existed, and almost all of them ended well.** Of the 16 trips on nights with a missed connection, 12 have no death at all. On five of them he came back within minutes, and those are the nights of the people who called the tip line. On seven he went far. One of those is Priya Raman's, who got home and defends him. The truck going out, on its own, doesn't accuse anyone. It is the sum that weighs.
- **The odometer measures the truck**, not the driver. And it measures miles, not the route.
- **The rides he admits to don't explain two of them.** Pressed in the interview, Neal talks about "an older lady or a young woman on her own". Marcus and Peter were men. For them, there are only the records.
- **The strength isn't the same in the four deaths.** Write that down, because it is what the prosecutor is going to ask:

| Death | What there is from that night, besides the missed connection | Strength |
|---|---|---|
| Hannah | long trip, and the card that came out of the booth | the greatest |
| Denise | long trip, and the alibi that falls apart | great |
| Peter | long trip, the PIN, and the sheet with another name | great |
| Marcus | only the long trip | the smallest: it depends on the similarity with the others |

- **The cigar box** was within reach of more people. A lost card may simply have been found on the sidewalk.
- **There is no motive** in the records. Don't make one up.
- **There is no physical evidence.** The truck exists, and it needs a forensic exam before somebody washes it.

### What can be said on Friday

| Can | Can't |
|---|---|
| Four deaths are connected to each other, and the police know where the victims were approached | "Six victims of a serial killer" |
| Anyone who was stranded at night on Broad at 27th, on any date, should call | The name of Walter Boone, except to say that the records exclude him from the night of Hannah Boyd |
| The city is going to hold the last 9 until the 6 arrives | The name of Neal Hargrove, before the prosecutor decides |
| | The bus card: only whoever did it knows it is missing |

What should happen **before** the cameras: ask for the seizure of the truck, of the cigar box and of the original sheets, and ask urgently for the phone records. And postpone the press conference, if necessary.

Notice the last row of the table. The newspaper's mistake about the watches showed what happens when a detail leaks: somebody copies it. The true detail, this time, nobody published.

### What to tell each family

- **To Keisha Tillery, Brianna Cole, Monica Okafor and Ingrid Lindqvist:** that the police know where he, or she, got off the bus, what time it was, and that it wasn't carelessness. They were stranded because a bus left on time, and they got into the car of someone who looked like they were working.
- **To Robert Whitfield:** that nobody harmed Carol. She saw the sun go down. The clock had changed in the small hours of that morning.
- **To Kelly Rourke:** that her father's death isn't one of the list. It is a case of its own, and deserves its own investigation. Not anybody's name yet.

---

## Where each tool works

**SQL** asks the two questions nobody asked: who got on the 6 and did **not** get on the 9 (`NOT EXISTS`), and on which nights one arrived after the other had left (the table joined with itself).

**Python** draws the three maps (bodies and objects, calls and boardings, the six lines), measures distances and draws nights at random. The lines:

```python
seen = pd.DataFrame({
    "case_id": ["V1", "V2", "V3", "V4", "V5", "V6"],
    "place": ["St. Brendan Hospital", "Cravens parking lot", "Ducky Wash & Dry", "Corwin Building",
              "Hotel Marlow", "Rourke & Sewell Hardware"],
}).merge(pd.read_sql("SELECT place, latitude AS lat1, longitude AS lon1 FROM places", database))
six = seen.merge(vic)

ax = open_map()
for s in six.itertuples():
    series = s.case_id in ("V1", "V3", "V4", "V5")
    ax.plot([s.lon1, s.longitude], [s.lat1, s.latitude], color="#f47230" if series else "#666666",
            linestyle="-" if series else ":")
ax.scatter(boardings.loc[0, "longitude"], boardings.loc[0, "latitude"], s=160, color="#191919", zorder=4)
plt.show()
```

The time on the receipts, with the time zone:

```python
rec = pd.read_sql("SELECT * FROM receipts", database)
rec["here"] = pd.to_datetime(rec["printed"], format="%m/%d/%Y %I:%M %p")
central = rec["city"].isin(["Kimball, TN", "Jasper, TN"])
rec.loc[central, "here"] += pd.Timedelta(hours=1)
print(rec.loc[rec["receipt"].isin(["R04", "R11"]), ["person", "city", "printed", "here"]])
```

**Power BI or Tableau** puts the void in the hands of whoever clicks. The two files that were missing from `dashboard`:

```python
tap_places = pd.read_sql("""SELECT t.*, s.name, s.latitude, s.longitude
                            FROM taps t
                            JOIN stops s ON s.stop = t.stop AND s.line = t.line""", database)
print(len(tap_places))                      # 18,879, the same as taps
tap_places.to_csv("dashboard/boardings.csv", index=False, encoding="utf-8-sig")

layers = pd.concat([calls.assign(layer="911 call"), obj.assign(layer="lost object"),
                    vic.assign(layer="body"), boardings.assign(layer="bus stop")])
layers[["layer", "name", "latitude", "longitude", "date_time", "boardings"]].to_csv(
    "dashboard/layers.csv", index=False, encoding="utf-8-sig")
```

> If `boardings` came out with more than 18,879 rows, the `AND s.line = t.line` was missing. The stop on E 4th at Cherry serves three lines, and each of its boardings went in three times.

The measures are three copies of the same one, changing the table. It is explained, with an example, in [help/dashboard.md](help/dashboard.md). **In Power BI:**

```dax
Calls nearby =
VAR la = SELECTEDVALUE(places[latitude])
VAR lo = SELECTEDVALUE(places[longitude])
RETURN COUNTROWS(FILTER(calls, SQRT(((calls[latitude] - la) * 111) ^ 2 + ((calls[longitude] - lo) * 111 * COS(RADIANS(la))) ^ 2) <= 0.5)) + 0
```

`Boardings nearby` uses `boardings`, and `Finds nearby` uses `trail_finds`. How to put the map on the page, with each kind of account, is in [map-on-the-dashboard.md](map-on-the-dashboard.md).

**In Tableau,** stack the three files into one:

```python
points = pd.concat([pd.read_csv("dashboard/calls.csv").assign(layer="call"),
                    pd.read_csv("dashboard/boardings.csv").assign(layer="boarding"),
                    pd.read_csv("dashboard/trail_finds.csv").assign(layer="object")])
print(len(points))                          # 20,519
points.to_csv("dashboard/points.csv", index=False, encoding="utf-8-sig")
```

Relate `places` to `points` by `1 = 1` and make three fields, changing the layer:

```text
SUM(IF [Layer] = "call"
    AND DISTANCE(MAKEPOINT([Latitude], [Longitude]),
                 MAKEPOINT([Latitude (Points.Csv)], [Longitude (Points.Csv)]), 'km') <= 0.5
    THEN 1 ELSE 0 END)
```

**The click test:**

| Question | What to click | Answer |
|---|---|---|
| The manager of the Hotel Marlow | place Hotel Marlow; then, hour from 22 to 3 | **89** calls, **18** between 22:00 and 4:00 |
| The park ranger | place Cravens parking lot; then, `handed_in_by` | **24** objects, **2** from Walter |
| The bus coordinator | line 4, Friday | **532** boardings |
| The sheriff | table of places, by the measure | **Downtown Library: 97** |

The last question is a good trap. To answer it, you sort the places from highest to lowest. If you look at **the other end of the list**, there are four places with zero calls. Two are on the mountain, where there are no boardings at all: Cravens and Sunset Rock. The other two are June's Kiosk and Halloran Yards, with **4,617 boardings**. The dashboard that hides the zero hides the case.

---

## The hypotheses

| Hypothesis | Why it is reasonable | What weighs against it |
|---|---|---|
| **Walter Boone killed all six** | Lives in the middle, found two, goes out in the dark, a receipt that "leaves time" | Lost objects make the same cluster; he finds 15% of everything; the receipt, in the right time zone, excludes him from the night of Hannah |
| **There is no series at all**, only a dangerous place | One fall really was a fall | Four rare nights out of four, four missing cards, one of them used afterwards |
| **Cal Dugan, the one with the tow truck** | White truck, yellow light, drives at night | He was on a job on all four nights, with time and miles |
| **Otis Grady** | His name is on the sheet for the night of Peter | Two receipts at the hospital, and the fuel PIN is Neal's |
| **The same person killed Dennis** | Same mountainside, same cause, no watch | The watch is the newspaper's mistake: the series never took any watch |

---

## What the interviews add

None of them carries evidence. All of them point to where to look.

| Person | What they give you | Where to confirm it |
|---|---|---|
| **Walter Boone** | The restaurant riddle: "It's the only restaurant in the world where I arrive before I leave home". He leaves at 21:55 and gets there at 21:30. It is the time zone, told as a joke. That the two bodies he found were close to the road. And that he told Renner about the pickup, and Renner stopped writing | `receipts`; `victims`, on the map |
| **Monica Okafor** | That in Nashville it is earlier, if they ask her for the time. That Denise would only get into the car of someone who looked like they were **working** | `taps`, `last_trips` |
| **June Albright** | That the one who picked the card was Neal, with the sentence "The owner isn't coming back". That four of the victims were customers of the kiosk | `taps`, `vehicle_trips` |
| **Otis Grady** | That a patrol is a mile and a half. That **people get stranded** there, and everybody knows it. That the company prefers to handle things without calling the police, and hence the void on the map. That the odometer is fine. That Neal covered for him on the Tuesdays in August | `vehicle_trips`, `receipts` |
| **Neal Hargrove** | Nothing he wants to give. One change of story about the rides, and "Then I had dinner late" | `vehicle_trips`, `receipts` |

The sentence June tells is the most serious one in the case, and it is the **word of a frightened person**. It doesn't count toward the two pieces of evidence. What counts is the card, which was used.

If your AI made Neal confess, it dropped the character. His sheet doesn't say what he did.

---

## The dashboard

The model is in [images/model-dashboard.png](images/model-dashboard.png). It isn't the only right way, and it is only the image of the page: in yours, the filters and the list of places go in a strip at the top.

What a good dashboard for this investigation has:

- **A title that makes a claim.** "The busiest stop of the night is the only one that never called the police" says something. "Map of incidents" says nothing.
- **A map with two layers that contradict each other**: the calls and the boardings. The void only shows up when the two are together.
- **The chosen place, with the three numbers beside it**, and the zero in plain sight.
- **The nights**: 43 of 549, with the four of them marked.
- **No accused name.** The model shows place, time and quantity.

---

## Common mistakes

1. **Reading the map as an address.** Where a body is found depends on who searches, on who goes for walks and on who left it there. It isn't where someone lives.
2. **Accepting the six as a list.** Whoever started with "what do the six have in common?" found nothing, because the question already carried the wrong answer.
3. **Using the police date for Peter.** Three nights out of six don't catch anybody's attention.
4. **Separating the deaths by cause.** The medical examiner warned you.
5. **Reading `10:58 PM` as the time here.** It is the task force's mistake, and it clears one man and accuses the other, the wrong way around.
6. **Discovering the time zone and only using it on Walter.** The same fact has to apply to everybody.
7. **Using the lines on the map as evidence.** They are pretty, and 2 of the 24 combinations do just as well.
8. **Counting the rides as crimes.** Twelve of the truck's trips ended without a death.
9. **Joining `taps` with `stops` only by the code**, and tripling the downtown boardings.
10. **Handing over Grant Sewell as Dennis's killer.** The receipt and the sentence are enough to open an investigation. They aren't enough to close it.

---

## What this case teaches

1. **Every map is a map of whoever marked the points.** The one of bodies belongs to those who walk. The one of calls belongs to those who pick up the phone. What is missing from one of them is information too.
2. **A witness who is right can lead to a wrong date.** The doorman told the truth. It was whoever copied it that didn't ask which side of midnight he was on.
3. **The same fact clears and accuses.** A time zone took Walter off the list and took the ground from under Neal. Whoever looks for facts for only one side finds half of them.
4. **The false detail is a clue too.** The watch that was never taken separated the sixth death from the others.
5. **The human ending.** For eighteen months, one person wrote memos asking for five minutes of tolerance for the last bus. If anybody had read them, there would be no case.

Walter Boone still walks at six in the morning. The week after, somebody left a glove at his door, with a note: *found this, and thought of you*.
