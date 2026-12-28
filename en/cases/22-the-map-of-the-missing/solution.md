# Solution to Case 22: The map of the missing

> Read it after you try. If you are stuck on just one part, read only that part: each section starts with the short answer.

## The answer, in five lines

1. **What the sheriff is going to say.** None of the three claims holds up. There are **four** connected deaths, one fall and one separate crime. The map shows where people walk, not where anybody lives. And Walter Boone was having dinner in another time zone when Hannah Boyd wrote her last text.
2. **The last night.** Marcus Tillery, Hannah Boyd, Denise Okafor and Peter Lindqvist took the last line 6 bus on nights when it arrived after the last 9 had left. That happens on **43 of 549 nights**. Four out of four, by chance, is one in **30 thousand**. All four were left on foot on **Broad St at W 27th St**.
3. **The place.** Near that spot there are 34 calls to 911 by day. From nine thirty at night to six in the morning, **none**. The land on that corner is a yard with its own security.
4. **Who.** The evidence points to **badge 117**, a night guard at Halloran Yards. The pickup's trips look clean on all four nights, and the one that tells the rest is the **odometer**. With that calculation, Kessler opens the sheets, and the sheets have a number, not a name. The name is **Neal Hargrove**, and only one person says it: June Albright.
5. **The data.** A clock that didn't go back an hour, a code that changed, repeated rows, replaced cards, blank arrivals, sheets with no number and trips nobody wrote down. Almost all of these defects, on their own, hide a part of the answer or accuse the wrong person.

---

## Question 4: the data

It is the last one on the list and the first one to solve. Whoever left it for the end had to redo everything.

| Defect | How it shows up | What to do | What would come out wrong |
|---|---|---|---|
| **Line 6's clock** didn't go back an hour on November 3, 2024. It ran fast until March 9, 2025, when daylight saving time started again and it was right once more | People who board the 6 **after** it has arrived at the end of the line, on 121 of the 126 nights of that winter and on no other | Take one hour off those boardings | Hannah seems to board at 00:09, after her own text. And, all winter long, it seems that nobody changes from the 6 to the 9 |
| **The line code changed** on July 1, 2025: `6` became `06` | The join with `stops` loses 3,481 rows, without an error | Take off the leading zero | Peter's last night disappears from the database |
| **Repeated rows** in `taps` | 295 rows equal to another one in everything | Count them only once | Too many boardings on the dashboard |
| **Replaced cards** | One card stops, and days later another one starts at the same stop, on the same trip, on the same days of the week | Treat the two as the same person | Peter seems to have disappeared in March. And four living passengers look like victims |
| **Blank arrivals** in `last_trips` | 44 rows, 12 of them on line 6. One is the night of Marcus | Find out the arrival some other way | Marcus is left out of the series |
| **Trips nobody wrote down** | The odometer of one trip doesn't start where the previous one ended | Measure the miles between two readings, not the written trips | The pickup seems to have stood still on the night of Marcus |
| **The same thing written in several ways**: `patrol`, `Patrol`, `patrol ` with a space; and, on the sheets that Kessler hands over, `117`, `0117`, `HY-117` | `GROUP BY` returns too many groups | Standardize before counting | One guard becomes three, and none of them seems to do very much |
| **Sheets with no number** | On 26 Halloran Yards nights, the `badge` column of the sheets is empty. One of them is the night of Marcus | Look at the day of the week and at the length of the patrols | The night of Marcus is left with nobody |
| **Odometer copied wrong** | Eleven times the next reading is **smaller** than the previous one, and a half-hour patrol seems to have 451.7 miles | Two digits swapped: the reading on the next row is the one that counts | The trips that call the most attention are the ones that didn't happen |
| **Peter's date**, in `victims` | The doorman spoke of the "midnight round for Wednesday the 20th", and the police wrote down the 20th | Use **Tuesday, August 19** | Three rare nights instead of four |

The receipts are **not** wrong. They carry the time of the place where they were printed, and that is another story, told further on.

**How to find out about the clock.** Ask whether anyone got on the bus after it was over:

```sql
SELECT strftime('%Y-%m', l.night) AS month, count(DISTINCT l.night) AS impossible_nights
FROM last_trips l
JOIN taps t ON ltrim(t.line, '0') = '6' AND date(t.date_time, '-6 hours') = l.night
WHERE l.line = '6'
  AND t.date_time > l.night || ' ' || l.actual_arrival
GROUP BY month;
```

There are **121 nights**, all between November 3 and March 8. Those are the two dates when American clocks change, and the difference is exactly one hour. It isn't a late bus: it is the machine.

**The clean table**, used from here on:

```python
database.executescript("""
CREATE TEMP TABLE clean_taps AS
SELECT DISTINCT card, ltrim(line, '0') AS line, stop,
       CASE WHEN ltrim(line, '0') = '6'
             AND date_time >= '2024-11-03 02:00' AND date_time < '2025-03-09 12:00'
            THEN strftime('%Y-%m-%d %H:%M', date_time, '-60 minutes')
            ELSE date_time END AS date_time
FROM taps;
ALTER TABLE clean_taps ADD COLUMN night TEXT;
UPDATE clean_taps SET night = date(date_time, '-6 hours');
""")
print(database.execute("SELECT count(*) FROM clean_taps").fetchone()[0])      # 18,995
```

`night` takes off six hours, so that the small hours stay with the day the shift started.

---

## Question 2: the last night

**Answer:** four stories take a turn at the same bus stop. Carol's takes a turn on a trail, and Dennis's, in a place the records don't show.

### First, turn words into points

No table says where the victims were last seen. The missing person record has the home address. The rest is in the statements:

| Person | Who saw them | How they told it | What it became |
|---|---|---|---|
| Marcus | Rosa Delgado | "under the whale", at ten past eleven on Wednesday | St. Brendan Hospital, August 14, 2024, 23:10 |
| Hannah | Earl Simmons | "in front of the neon duck", after eleven on Friday | Ducky Wash & Dry, February 21, 2025, after 23:00 |
| Denise | Tasha Reed | "at the door of the old piano factory", before eleven | Corwin Building, May 15, 2025, before 23:00 |
| Peter | Samuel Price | left "about forty minutes" before the "midnight round for Wednesday the 20th" | Hotel Marlow, August **19**, 2025, 23:20 |
| Carol | Robert Whitfield, Leon Tate | "that rock that faces west", her car at Cravens | Sunset Rock, November 3, 2024, in the afternoon |
| Dennis | Kelly Rourke, Nell Dunaway | "I talked to him on Saturday, at seven thirty. He was still at the store" | store in Brainerd, September 27, 2025, 19:30 |

The doorman didn't lie and didn't make a mistake. The "midnight round for Wednesday" is the instant when Tuesday ends. Forty minutes before that it was still **Tuesday the 19th**. The daughter confirms it, without knowing: on Wednesday morning, at breakfast, he was already gone. And so does the card: the last boarding is from August 19.

### Then, find the cards

The first four stops are all on **line 6**:

| Person | The clue | Possible cards | What decides it |
|---|---|---|---|
| Marcus | got married on *Juneteenth*, June 19: ends in **0619** | 2 | only **6003-0619** boards at the hospital stop |
| Hannah | bought "on the first of October" | 3 | only **5394-6964** boards on E 3rd at N Holly |
| Denise | birthday three days after the Fourth of July: ends in **0707** | 2 | only **3659-0707** boards on Dodson at Sherman |
| Peter | the hotel gives out the card | 7 | only two make his trip, one after the other: **5216-2802** stops on March 11, 2025, and **6528-9169**, issued on the 12th, carries on from there |

The hotel's seventh card is the clue. Whoever only looked among the ones issued on January 8, 2024 found a card that stopped in March, five months before Peter disappeared.

The routine of all four is the same: last 6 to the end of the line, last 9 home. On the last night, the second half is missing:

```sql
SELECT a.card, a.date_time, s.name
FROM clean_taps a
JOIN stops s ON s.stop = a.stop AND s.line = a.line
WHERE a.line = '6'
  AND (a.card, a.night) IN (VALUES ('6003-0619', '2024-08-14'), ('5394-6964', '2025-02-21'),
                                   ('3659-0707', '2025-05-15'), ('6528-9169', '2025-08-19'))
  AND NOT EXISTS (SELECT 1 FROM clean_taps n
                  WHERE n.card = a.card AND n.line = '9' AND n.night = a.night)
ORDER BY a.date_time;
```

| Card | Last boarding on the 6 | Where |
|---|---|---|
| 6003-0619 | August 14, 2024, 23:16 | E 3rd St / Hampton St |
| 5394-6964 | February 21, 2025, 23:09 | E 3rd St / N Holly St |
| 3659-0707 | May 15, 2025, 22:55 | Dodson Ave / Sherman St |
| 6528-9169 | August 19, 2025, 23:22 | E 4th St / Cherry St |

### The night when the connection fails

The 6 ends at the same stop where the 9 begins, and the 9 doesn't wait. No statement says that in so many words. It is in `stops`, for anyone who looks at the last one of the 6 and the first one of the 9.

```sql
SELECT six.night, six.actual_arrival AS the_6_arrived, nine.actual_departure AS the_9_left
FROM last_trips six
JOIN last_trips nine ON nine.night = six.night
WHERE six.line = '6' AND nine.line = '9'
  AND six.actual_arrival > nine.actual_departure
ORDER BY six.night;
```

It returns **41 nights**. The 12 when nobody wrote down the arrival are missing, and one of them is August 14, 2024, the night of Marcus. The cards tell what happened: **23 passengers** are in the habit of changing from the 6 to the 9. On good nights, they change **98%** of the time. On the 41 missed nights, in **none of the 173**.

```sql
WITH last_6 AS (             -- the last trip takes about two minutes per stop
  SELECT t.card, t.night,
         EXISTS (SELECT 1 FROM clean_taps n WHERE n.card = t.card AND n.night = t.night AND n.line = '9') AS changed
  FROM clean_taps t
  JOIN stops s ON s.stop = t.stop AND s.line = t.line
  WHERE t.line = '6'
    AND t.date_time >= strftime('%Y-%m-%d %H:%M', t.night || ' 22:35', '+' || (2 * (s.sequence - 1)) || ' minutes')),
habit AS (SELECT card FROM last_6 GROUP BY card HAVING sum(changed) >= 5)
SELECT l.night, count(*) AS took_the_6, sum(changed) AS took_the_9
FROM last_trips l
JOIN last_6 USING (night)
JOIN habit USING (card)
WHERE l.line = '6' AND l.actual_arrival IS NULL
GROUP BY l.night;
```

On ten of the twelve, almost everyone took the 9. On two, nobody did: **August 14, 2024** and April 10, 2025. On the first one, Marcus and two more people got on the 6, and none of them on the 9. If it were an ordinary night, all three failing together would be close to one chance in a hundred thousand. That makes **43 nights in 549**, or 7.8%, and all four are among them:

| Night | The 6 arrived | The 9 had left |
|---|---|---|
| August 14, 2024, Marcus | *blank* | 23:36 |
| February 21, 2025, Hannah | 23:39 | 23:37 |
| May 15, 2025, Denise | 23:42 | 23:36 |
| August 19, 2025, Peter | 23:38 | 23:36 |

"Stranded **again**", Denise wrote.

### Could it be a coincidence?

```python
missed = np.zeros(549, dtype=bool)
missed[:43] = True
draw = np.random.default_rng(22)
times = 200_000
four = sum(missed[draw.choice(549, 4, replace=False)].all() for _ in range(times))
print(four, "in", times)
```

It comes out as **7 in 200 thousand**. The exact calculation is (43 × 42 × 41 × 40) ÷ (549 × 548 × 547 × 546): one in **30,337**.

**There is more than one right calculation.** You can draw only from the nights when each of them took the last 6, and then it comes out as one in **21,300**. You can account for the fact that you chose four deaths out of six, and then it comes out close to one in two thousand. They all tell the same story. What can't be missing is saying **what** you drew.

### The place, which only the map shows

Count the 911 calls near each stop and nothing calls your attention: Broad at 27th has 34, like so many others. Now filter by the hour:

```python
calls = pd.read_sql("SELECT * FROM calls", database)
boardings = pd.read_sql("""SELECT s.name, s.latitude, s.longitude, count(*) AS boardings
                           FROM clean_taps t
                           JOIN stops s ON s.stop = t.stop AND s.line = t.line
                           GROUP BY t.stop ORDER BY boardings DESC""", database)
hour = calls["date_time"].str[11:]
at_night = calls[(hour >= "21:30") | (hour < "06:00")]
by_day = calls.drop(at_night.index)

ax = open_map()
ax.scatter(at_night["longitude"], at_night["latitude"], s=9, alpha=0.6, color="#257de0", label="call, 21:30 to 6:00")
ax.scatter(boardings["longitude"], boardings["latitude"], s=boardings["boardings"] / 6, alpha=0.6, color="#f47230", label="boardings")
ax.legend(); plt.show()


def nearby(p, table):
    return int((distance_km(p.latitude, p.longitude, table["latitude"], table["longitude"]) <= 0.5).sum())


boardings["by_day"] = [nearby(p, by_day) for p in boardings.itertuples()]
boardings["at_night"] = [nearby(p, at_night) for p in boardings.itertuples()]
print(boardings.head(6))
```

| Stop | Boardings | Calls by day | From 21:30 to 6:00 |
|---|---|---|---|
| **Broad St / W 27th St** | **4,627** | 34 | **0** |
| E 4th St / Cherry St | 4,501 | 83 | 29 |
| E 3rd St / Oneal St | 595 | 12 | 6 |
| Hamilton Ave / Wert St | 585 | 4 | 0 |
| E 3rd St / Siskin Dr | 555 | 25 | 14 |
| Market St / Frazier Ave | 474 | 15 | 10 |

The map has other voids at night, and the question is whether they are a **surprise**. In the city, 31% of the calls are from those hours. Hamilton at Wert also has zero, but with 4 by day that happens by chance 23% of the time. With 34 by day, the chance of not having a single one at night is **4 in a million**.

It is the answer to Edna Marsh: nobody calls from paradise. A place that complains by day and goes silent at night is a place where, at night, somebody decides that the complaint doesn't leave. The last call of the evening is from 21:24, and the first one of the morning, from 6:12. The Halloran Yards sheets run from ten at night to five thirty. In `companies`, the yard that takes up that corner is the only one **"with its own security"**.

Three paths that don't depend on one another get to the same place: the cards, the spreadsheet of the trips and the silence of 911.

**And the lines on the map.** Connect the place where each person was seen to the place where they were found. The lines of Marcus, Hannah, Denise and Peter go by about 90, 140, 310 and 340 meters from that stop. Carol's and Dennis's go by more than 1.7 kilometers away. It is the prettiest drawing in the case, and it is **worth less than it looks**: if you swap the pairs among themselves, 2 of the 24 combinations go by just as close. The lines tell you where to look.

### The people who were stranded and came back to tell about it

Eight people called to talk about a driver who stopped, or almost did. They tell the date in their own way, and each date asks for the same check: did the 6 miss the 9 that night, and which vehicle was on the street?

| Who | "When" | Date | Did the 6 miss the 9? | Did the yard's pickup move between the patrols? | The tow truck |
|---|---|---|---|---|---|
| Olivia Tran | Halloween night | October 31, 2024 | yes | 0.4 miles, written down | came back at 23:50 |
| Ben Castellano | the night before Thanksgiving | November 27, 2024 | yes | 0.7, **not written down** | in the garage |
| Ruth Ann Mabry | the Sunday the clocks go forward | March 9, 2025 | yes | 0.4, **not written down** | left at 23:58 |
| Jerome Fields | Easter Sunday | April 20, 2025 | yes | 0.9, written down | in the garage |
| Priya Raman | June 12 | June 12, 2025 | yes | **7.9**, **not written down** | in the garage |
| **Kayla Brooks** | the night before the Fourth of July | July 3, 2025 | yes | **0.0** | **left at 23:37** |
| **Dale Purvis** | Super Bowl Sunday | February 9, 2025 | **no** | **0.0** | **left at 23:45** |
| **Wendy Sparks** | Labor Day | September 1, 2025 | **no** | **0.0** | *see below* |

Five accounts match the yard's pickup. Three don't, and **whoever puts them on the same list loses count**:

- **Kayla** spoke of "a chain swinging in the back". That night the yard's pickup didn't leave its spot, and the tow truck left at 23:37. It was another man, who waited with her until somebody answered the phone.
- **Dale** warned us: "I'd been drinking". That night the 6 arrived on time, and the one on the street with a yellow light was, once again, the tow truck.
- **Wendy** saw "a blue van". The one from St. Brendan Hospital was running from 23:02 to 23:31, at the same time as every night. The driver was looking for somebody from the laundry.

Whoever didn't check the dates got two witnesses against the tow truck as a gift, or, worse, added up all eight and wrote "a man in a white pickup".

### The six nights, with how certain each one is

| Person | What the records show | Certainty |
|---|---|---|
| **Marcus**, August 14, 2024 | Boards the 6 at 23:16, at the hospital stop | proven |
| | The 6 missed the 9 | **likely**: the arrival is blank, but the other two who always change didn't take the 9 either |
| | Got off on Broad at 27th | likely: it was his way home every day |
| **Hannah**, February 21, 2025 | Boards at **23:09**, on E 3rd at N Holly; the 6 arrives at 23:39, and the 9 had left at 23:37 | proven |
| | At 23:44 she writes that she got a ride | proven by the text |
| | The card is still in use, at the same stop, from March 1 to 28 | proven |
| **Denise**, May 15, 2025 | Boards at 22:55; the 6 arrives at 23:42, and the 9 had left at 23:36 | proven |
| | At **23:46** here she writes that she was stranded and found a ride | proven: her sister read 22:46 in Nashville, where it is one hour earlier |
| **Peter**, August 19, 2025 | Boards at 23:22, on E 4th at Cherry; the 6 arrives at 23:38, and the 9 had left at 23:36 | proven |
| | Somebody offered him a ride | **there is no way to know**: there is no text and no witness |
| **Carol**, November 3, 2024 | Ticket at 16:41, last photo at 17:38, dark before she could get to the car | proven |
| | She fell on her own | likely |
| **Dennis**, September 27, 2025 | Alive, at the store, at 19:30; the pickup stayed there | proven: his daughter talked to him, and the pickup key was in his pocket |
| | What happened between 19:30 and the body | **there is no way to know** |

---

## Question 1: what the sheriff is going to say

**Answer:** the three claims fall, each one for a different reason.

### The first: all six were killed by the same person

There are four. Besides the rare night and the stop, they have in common:

- **The card disappeared.** `belongings` is everything each person had with them. Marcus had the lanyard with his ID badge, and the card he "always" kept together with it wasn't there. None of the four had their bus card. Wallet, money and cell phone stayed. The newspaper never published that.
- **The clean soles.** They are on the list, item by item, and nobody commented on them. Whoever walks up there arrives with mud, like Carol's boots.
- **A ride**, in two texts: Hannah's and Denise's.

The cause of death does **not** help to separate them, and the medical examiner warned about that: it is "the lack of an answer".

**Carol Ann Whitfield fell.** It was a Sunday afternoon, the bus card was in her wallet, the boots had mud on them, and the ranger saw "wet leaves on the edge". The footprints don't help: "you get everybody's". What happened is on the calendar. Carol did everything by the clock: she "sits up there until six sharp and is back at the car by seven, with light to spare". On Saturday, November 2, 2024, the sun set at **18:45**. On Sunday daylight saving time ended, and it set at **17:44**. The same outing, on the same schedule, ended in the dark. The rock is 1.6 miles (2.6 kilometers) from the car, along a narrow trail, and the body was on the way back. The records support a fall. They don't prove that it was only that, and the final word belongs to the medical examiner.

**Dennis Rourke was killed by another hand.** A Saturday night, far from line 6, a man who "doesn't go to the corner" without his pickup, on a night when the 6 arrived on time. What seems to tie him to the series is the missing watch. Except that **the series never had a watch in it**: Hannah, Denise and Peter had theirs on their wrists, and Marcus "never wore" one. The one who said the watches had been taken was the newspaper, on **June 8, 2025**, with a single source. Whoever killed Dennis wanted it to look like the same man, and learned from the article.

Who it was, the records **don't say**. They say who can be ruled out and who needs to explain something:

| Who | What weighs against them | What the records show |
|---|---|---|
| **Trent Voss** | Was fired, and made threats in front of customers | The bar paid the "doorman's pay, 6:00 PM to 2:00 AM" for that night, and Dennis was alive at 19:30. He is ruled out |
| **The supplier from Atlanta** | Was expected at the store that night, to collect | **Nothing.** No table says who that is, or whether they came. It is the first person to look for |
| **Grant Sewell** | No statement talks about him. His name is on the store sign, and the newspaper says that Dennis's share "passes in full to his partner" | Lives less than a kilometer from the store. His card paid for gasoline at **Scenic Gas**, on the other side of the city and at the foot of the mountain, at **21:52** that night. On Monday, at 9:06, with Dennis still missing, he got a copy of the partnership agreement at the County Register's Office |

Against Sewell there is **suspicion**, and a strong one. It isn't proof: a full tank and a contract have an explanation, and nobody asked for it. Half the city read the same paper. Ray Colley, who confessed to everything over the phone, talked about the watches too, and he was in a hospital in Knoxville when Hannah died.

### The second: the map shows where that person lives

The center of the six points falls some **80 meters** from Walter's house. The math is right, and the sentence is wrong. Put on the same map the 240 lost objects that somebody found and handed in at the park station, and draw six of them many times:

```python
vic = pd.read_sql("SELECT * FROM victims", database)
obj = pd.read_sql("SELECT * FROM trail_finds", database)
house = pd.read_sql("SELECT * FROM places WHERE place = 'Boone residence'", database).iloc[0]

ax = open_map(frame=[-85.365, -85.315, 34.985, 35.028])
ax.scatter(obj["longitude"], obj["latitude"], s=14, alpha=0.6, color="#257de0", label="lost object")
ax.scatter(vic["longitude"], vic["latitude"], s=120, color="#f47230", edgecolor="white", label="body")
ax.scatter(house["longitude"], house["latitude"], s=120, marker="s", color="#191919", label="Walter's house")
ax.legend(); plt.show()

hillside = obj[obj["latitude"] < 35.03]                     # 216 of the 240; the others are from a park to the north
near = 0
for n in range(5000):
    six = hillside.sample(6, random_state=n)
    near += distance_km(six["latitude"].mean(), six["longitude"].mean(),
                        house["latitude"], house["longitude"]) < 0.5
print(near / 5000)
```

In **44%** of the draws, six gloves "incriminate" Walter within 500 meters. Falling within 100, like the bodies, is rarer, some 2%. But "within 100" was chosen **after** seeing the result, and the whole mountainside fits inside three kilometers. The center of anything found there falls near the house of whoever lives in the middle of it.

And taking Carol and Dennis off the map doesn't settle it: with the four that are left, the center is still some **140 meters** from the house. Whoever expected to see the center run away may think the sheriff was right. The center describes the mountainside, and not a person.

### The third: that person is Walter Boone

- **"He found two of the bodies."** He also found **36 of the 240 objects**, 15% of everything, always early in the morning. With a 15% chance on each one, finding two or more out of six happens more than one time in five.
- **"Five of the six victims lived within minutes of him."** Four of them lived on **line 9**. It is the only good clue in the memo, read backwards.
- **"That leaves time to spare."** It doesn't. The receipt says `02/21/2025 10:58 PM`, and it was printed in Kimball. The line between Eastern and Central time runs along the western limit of Hamilton County ([49 CFR § 71.5](https://www.law.cornell.edu/cfr/text/49/71.5)). Chattanooga is to the east. **Kimball, Jasper and Nashville are to the west, and there it is always one hour earlier.** Walter paid the check at **23:58** here, fourteen minutes after Hannah's text, 27 miles away from her. He would have to drive at more than **110 miles per hour**. Patty Rowe says he had been there since before that.

**Who gave the warning about the time zone.** Only one statement has the crack in it: Monica Okafor read at **22:46** that her sister *had already* been stranded, and Denise's card boarded the 6 at **22:55**. A text doesn't arrive before it happens. The receipt of the guard with badge 117 has another one: the sheet says he left at 23:50, and the paper, that at 23:58 he was paying the check 27 miles away.

> **Be careful with the two wrong times.** Hannah's boarding also shows up one hour out of place, and for another reason: there it is the machine on the bus. Whoever found one of the two and applied the same explanation to the other got one of them wrong.

**What would change the answer:** proof that the machine at the Nickajack Diner was wrong, or that somebody else paid with his card. The other five Friday receipts, all between 22:49 and 22:55, say that the machine and the habit are the same.

---

## Question 3: Friday

**Answer:** the guard with badge 117, Neal Hargrove, for Marcus, Hannah, Denise and Peter, with a different strength in each one. It isn't a name for television. Whoever wrote only the number, because they didn't get to the name, is just as right.

The path has two doors. The first one opens with a calculation, and gives a number. The second one opens with a bus card, and gives a name.

### The sheet is clean. The odometer isn't

Read only what is written on the four nights:

| Night | What is written | What it looks like |
|---|---|---|
| Marcus | no trip between 22:33 and 00:52 | the pickup stood still |
| Hannah | patrol from **23:41** to 00:06, 1.5 miles | he was patrolling the yard when she wrote, at 23:44 |
| Denise | "dinner", from 23:50 to 1:34 | somebody went out to eat, and wrote it down |
| Peter | one patrol from 23:47 to 00:28 | a patrol, like the others |

Every line is innocent. Sorting the trips by miles doesn't settle it either: above Denise's dinner there are **seven tows** on the highway, all of them Cal's, and the nights of Marcus and Hannah don't even show up. Except that the odometer is a continuous count, and whoever doesn't write down a trip can't undo the miles. Measure how far the pickup went between the ten o'clock patrol and the twelve thirty one, **whether it is written down or not**:

```python
database.executescript("""
CREATE TEMP TABLE mileage AS
WITH sheet AS (
  SELECT date(left_at, '-12 hours') AS night, left_at, odometer_out, odometer_in
  FROM vehicle_trips WHERE vehicle = 'HY-2'),
before AS (SELECT night, max(odometer_in) AS mark FROM sheet
           WHERE left_at < night || ' 23:10' GROUP BY night),
after AS (SELECT night, min(odometer_out) AS mark FROM sheet
          WHERE left_at >= date(night, '+1 day') || ' 00:20' GROUP BY night)
SELECT night, round(after.mark - before.mark, 1) AS miles
FROM before JOIN after USING (night);
""")
print(pd.read_sql("SELECT * FROM mileage WHERE miles > 2 ORDER BY night", database))
```

| Night | Miles | On the sheet | Not written down | Shortest round trip, by road, to where the body was found |
|---|---|---|---|---|
| Marcus | 8.1 | 0 | **8.1** | 7.1 |
| Hannah | 5.7 | 1.5, the patrol | **4.2** | 3.5 |
| Denise | 57.4 | 57.4 | 0 | 56.1, going through Kimball |
| Peter | 5.8 | 5.8 | 0 | 5.0 |

The last column was measured on the OpenStreetMap streets. The miles go over it on every night, by a margin of 0.7 to 1.3. That means that the trip **fits**, not that it happened. The patrol on the night of Hannah did exist. **After it**, between 00:06 and 00:58, the pickup went another 4.2 miles that nobody wrote down.

And how did she already have a ride at 23:44, if he was on patrol? The gate is right in front of the stop, and the patrol goes inside and around the yard: he could offer a ride without leaving, and ask her to wait. That fits the records, but it isn't in any of them. Write it as a possibility.

### How often does that happen?

It is the question that separates a clue from a scare, and here it almost takes the case apart:

| Miles between the two patrols | On the 43 nights with a missed connection | On the other 497 |
|---|---|---|
| more than 2 | 12 | **16** |
| from 0.3 to 1 | 7 | **15** |

The pickup does go out at night: to a gate, for a part, for a snack. Whoever stopped here wrote "he drives around", and lost the culprit. On 9 nights it can't be measured, because one of the patrols is missing. The ones that come out at 1.1 to 2 miles are extra patrols, or patrols somebody forgot to write down, and they don't count.

As a proportion, however, the two columns don't look alike:

```python
missed_nights = set(pd.read_sql("""SELECT six.night FROM last_trips six
                                   JOIN last_trips nine ON nine.night = six.night
                                   WHERE six.line = '6' AND nine.line = '9'
                                     AND six.actual_arrival > nine.actual_departure""", database)["night"]) | {"2024-08-14", "2025-04-10"}
mil = pd.read_sql("SELECT * FROM mileage", database)
mil["missed"] = mil["night"].isin(missed_nights)
mil["went_out"] = (mil["miles"] > 2) | mil["miles"].between(0.3, 1.0)
print(mil.groupby("missed")["went_out"].agg(["sum", "count"]))
```

That is **19 of 43** with people on foot on the sidewalk, and **31 of 497** on the other nights. What is missing is separating **who** was in the yard, and the database doesn't say: the company covered the `driver` column.

### The first request: the sheets

This is the calculation the judge wants. Whoever only took the pattern heard "and on the other nights?".

```python
from kessler import request
request("Halloran Yards", ["with a missed connection, the pickup went out on 19 of 43 nights", "on the others, on 31 of 497"])

sheets = pd.read_csv("papers/halloran_sheets.csv", dtype=str)
sheets["night"] = pd.to_datetime(sheets["night"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
sheets["who"] = sheets["badge"].str.extract(r"(\d{3})$")
nights = sheets.set_index("night")["who"]
print(pd.crosstab(nights.fillna("no number"), pd.to_datetime(nights.index).dayofweek))      # 0 is Monday
```

Any honest cut of the miles works, as long as both sides come along. What arrives is 549 sheets with the badge number, written in three ways, 26 of them blank. **204** only shows up on Mondays and Tuesdays. **117**, from Wednesday to Sunday, except in the two weeks of July 2025 that **231** covered. On the four nights:

| Night | On the sheet | What it looks like |
|---|---|---|
| Marcus, a **Wednesday** | *blank* | no way to know who had the pickup |
| Hannah | 117 | was on patrol, and it is written down |
| Denise | 117 | was having dinner, and his receipt, R11, says **11:58 PM**, in Kimball |
| Peter | **204** | it was another guard |

The receipts are another request, `request("badge 117", ["05/15/2025"])`, and one more, `request("badge 204", ["08/19/2025"])`. That makes three of the five.

### Who was driving on August 19

The sheet says 204. Three things say no:

1. **204 was at the hospital.** Cafeteria at 23:51, parking garage in at 19:36 and out at 2:14. Those are two receipts, from two machines. If you heard him, his name is Otis Grady, and his granddaughter was born that night.
2. **The PIN.** The statement that came with the sheets shows that that night's fuel, at 22:19, was paid with PIN **4471**. On the other ten slips, 4471 appears on seven nights, all of them 117's, and **2068** on three, all of them 204's.
3. **The way of patrolling.** Each guard goes around in his own way, and that is in more than two thousand rows:

```python
sht = pd.read_sql("SELECT * FROM vehicle_trips WHERE vehicle = 'HY-2' ORDER BY left_at", database)
sht["night"] = (pd.to_datetime(sht["left_at"]) - pd.Timedelta(hours=12)).dt.date.astype(str)
sht["who"] = sht["night"].map(nights)
sht["miles"] = sht["odometer_in"] - sht["odometer_out"]
sht["minutes"] = (pd.to_datetime(sht["returned_at"]) - pd.to_datetime(sht["left_at"])).dt.total_seconds() / 60
patrols = sht[(sht["reason"].str.strip().str.lower() == "patrol") & sht["miles"].between(1.1, 1.9)]
print(patrols.groupby("who")[["miles", "minutes"]].mean().round(2))

of_204 = patrols[patrols["who"] == "204"].groupby("night")[["miles", "minutes"]].mean()
print(len(of_204), "nights with the number 204")
print(of_204.sort_values("minutes", ascending=False).head(5).round(2))
print(patrols[patrols["night"] == "2024-08-14"][["miles", "minutes"]].mean().round(2))
```

   204 does 1.36 miles in 19 minutes. 117 does 1.60 in 23. On the **148 nights** with the number 204, the three longest and slowest are **August 5, 12 and 19, 2025**, three Tuesdays in a row. One number is on the sheet, and another one was in the pickup.

   The last line is the night of **Marcus**: 1.57 miles in 24 minutes. It is a Wednesday, with patrols the length of 117's. The two things together put a number on the blank sheet.

### The calculation that decides

Now cross the three things: who was in the yard, whether the connection failed, and whether the pickup went out.

```python
schedule = pd.to_datetime(mil["night"]).dt.dayofweek.lt(2).map({True: "204", False: "117"})
mil["guard"] = mil["night"].map(nights).fillna(schedule)                # blank sheet: the day of the week decides
mil.loc[mil["night"].isin(["2025-08-05", "2025-08-12", "2025-08-19"]), "guard"] = "117"
print(mil.groupby(["guard", "missed"])["went_out"].agg(["sum", "count"]))

his = mil[mil["guard"] == "117"]
went_out, how_many = his["went_out"].to_numpy(), int(his["missed"].sum())
draw = np.random.default_rng(22)
chance = [went_out[draw.permutation(len(went_out))[:how_many]].sum() for _ in range(20_000)]
print(his.loc[his["missed"], "went_out"].sum(), "for real; in the highest of the 20 thousand draws,", max(chance))
```

| Who was in the yard | The pickup went out, with a missed connection | The pickup went out, on the other nights |
|---|---|---|
| **117** | **18 of 29**, or 62% | 27 of 352, or 8% |
| 204 and 231 | 1 of 14 | 4 of 145, or 3% |

With the other guards, the bus can be as late as it likes: the pickup doesn't care. With 117, going out becomes **eight times** more common when there are people on foot on the sidewalk in front. Chance doesn't do that: in 20 thousand draws, the maximum was 10. And, if you left the night of August 19 with 204, it comes out as 17 of 28, and the story is the same.

The only time 204 went out on a night with a missed connection is December 3, 2024: 5.6 miles, written down, with the reason "part".

Notice what else this table says: **of the 18 nights, 14 have no death at all**. On seven he went less than a mile, and four of those are the nights of people who called to tell about it. On another seven he went far, and one of those is Priya Raman's, who got home. And the miles matching the place of the body don't prove anything on their own either: on May 31, 2025 he went 3.5, which would do for the mountainside.

### The receipt that was an alibi

R11, from the Interstate Travel Stop, says `05/15/2025 11:58 PM`. With the time zone, it is **00:58**.

| Time here | What happened | Source |
|---|---|---|
| 22:55 | Denise gets on the 6 | `taps` |
| 23:42 | the 6 arrives; the 9 left at 23:36 | `last_trips` |
| 23:46 | "Stranded again. Found a ride" | Monica, with the time zone |
| shortly after | "I just heard an engine start" | Curtis Bell |
| **23:50** | **the pickup leaves the yard** | `vehicle_trips` |
| **00:58** | **117 pays the check in Kimball** | receipt, with the time zone |
| 1:34 | the pickup comes back, with 57.4 more miles | `vehicle_trips` |

That is **68 minutes** for a thirty-five-minute trip. The miles don't help: going to Kimball and back already takes 55 to 57, depending on the route. The one that speaks here is the clock, and what it says is that half an hour is missing. The receipt doesn't tell where he spent it.

### Hannah's card

Eight days after her death, 5394-6964 is used again: **23 times**, from March 1 to 28, always on the 9, always on Broad at 27th. On those same days, card 5293-4446, a senior one, one of the most regular ones at the stop, goes quiet. It belongs to June Albright, who sells coffee on that sidewalk and told nothing about it in her statement. The body would only be found on March 9.

What the records prove: the card stayed **on that sidewalk** when its owner left it. The first time it is used again is a Saturday, March 1, and the sheet for that night is 117's. That doesn't say who gave it to June. Only she can say it.

### The name

No paper in this case has 117's name on it. The database, the sheets, the statement and the receipts stop at the number, and he himself refuses to say it. June knows, and she is afraid: she rents her spot from the yard, month to month, with no contract. With the card and the badge in hand, Kessler solves that with a letter:

```python
request("June Albright", ["she used card 5394-6964", "the sheet for March 1, 2025 is badge 117's"])
```

With the letter, and the right question, she answers: *"It was Neal. Neal Hargrove."* It is the word of one person only, and the house rule asks for two. The second one is in the fine print of R11: the lawyer covered everything, and missed the name of the credit card holder, **N. H.** The initials don't belong to anyone else who used that pickup.

Notice what the name does **not** change: the calculation on 117 was already finished before it. Whoever has no AI, or didn't get to June, delivers the number, and the conclusion is the same.

### Who else it could be

**Cal Dugan, the one with the tow truck, is the real rival.** White truck, yellow light, two of the people who called were talking about him, and on **all four nights** his notebook has a trip between 23:44 and 23:51. It looks like the end of the case. Three calculations push him away, and none of them does it alone:

- **The frequency.** He goes out between 23:40 and midnight on **150 of the 549 nights**, 27% of the time, because "at midnight the bars empty out". With a missed connection, on 12 of 43. On the others, on 138 of 506. It is the same: the tow truck knows nothing about the bus. Four out of four is a coincidence of one in 185, not of one in thirty thousand.
- **The time.** Hannah wrote at 23:44 that she **already had** a ride, and Denise, at 23:46. On both nights the tow truck was still in the garage, more than two miles from the stop. The yard's pickup also left after Denise's text, but it sleeps right in front of the stop: to offer a ride, all it took was talking through the gate.
- **The miles.** From the garage to the stop, from the stop to the place of the body and back, **in a straight line**, is the least anyone could drive:

```python
garage = pd.read_sql("SELECT * FROM places WHERE place = 'Dugan Towing'", database).iloc[0]
stop = boardings.iloc[0]
departure = {"V1": "2024-08-14 23:46", "V3": "2025-02-21 23:51", "V4": "2025-05-15 23:48", "V5": "2025-08-19 23:44"}
tow = pd.read_sql("SELECT * FROM vehicle_trips WHERE vehicle = 'DT-1'", database).set_index("left_at")
for v in vic[vic["case_id"].isin(departure)].itertuples():
    loop = [garage, stop, v, garage]
    least = sum(distance_km(a.latitude, a.longitude, b.latitude, b.longitude) for a, b in zip(loop, loop[1:])) / 1.609
    s = tow.loc[departure[v.case_id]]
    print(v.name, "| drove", round(s["odometer_in"] - s["odometer_out"], 1), "| least", round(least, 1))
```

| Night | He left | The text | The tow truck drove | The least, in a straight line | Could it be him? |
|---|---|---|---|---|---|
| Marcus | 23:46 | *there is none* | 11.8 | 7.5 | **yes** |
| Hannah | 23:51 | 23:44 | 9.4 | 6.6 | no, if the time in the notebook is right |
| Denise | 23:48 | 23:46 | 14.6 | 7.5 | no, if the time in the notebook is right |
| Peter | 23:44 | *there is none* | 5.0 | 8.2 | no |

The night of Marcus is left. Nothing in it excludes the tow truck, and you have to **write that down**. Whoever pointed to Cal with these calculations in hand wasn't careless: the coincidence of the four nights is strong, and only these three calculations, together, undo it. The time in the notebook is Cal's word. In its favor: the diesel receipts he handed over all fall inside the trips he wrote down.

**The others:**

- **204, Otis Grady.** His number is on the sheet for the night of Peter, and he was at the hospital.
- **The park pickup** was never out after 22:30, and its odometer didn't jump after any of the four nights.
- **The hospital van** is always back by 23:42.
- **The laundry van** never leaves before 4:20, according to the log. Its odometer, however, jumps between one early morning and the next on 319 of the 548 days, by 4 to 30 miles, because the company uses it during the day and doesn't write it down. That rules it out for the nights of Marcus and Denise, when nothing jumped. On those of Hannah and Peter, it did, and the database doesn't say at what time. What counts in its favor is the frequency: it jumps on 27 of the 43 nights with a missed connection and on 292 of the other 505, that is, it knows nothing about the bus. And six of the eight accounts talk about a pickup, and none about a white van.
- **Walter Boone.** The receipt excludes him from the night of Hannah, and the Buick is blue.

### The best defense for 117

Writing it is part of the answer. If it fits on one line, you didn't look hard enough.

| What the defense is going to say | What the records answer |
|---|---|
| Nobody saw him with any of the four, and no statement talks about him | That is true. Curtis Bell heard an engine |
| He gave people rides, and almost all of them ended well | That is true: 14 of the 18 nights have no death at all |
| The pickup goes out on many other nights | It does: on 27 of 352. With people on foot on the sidewalk, on 18 of 29 |
| The sheet for the night of Marcus doesn't even have his number on it | No other Wednesday is 204's, and the patrols are the length of 117's |
| On the night of Hannah he was on patrol, and it is written down | The patrol ended at 00:06. The 4.2 miles after that are missing |
| Every guard forgets to write things down | They do: patrols are missing on many nights. A patrol is 1.8 miles at most, not 8.1 |
| The odometer is old, and the sheet has copying mistakes | It has six, and all of them come undone on the next row. The miles missing on the four nights never come undone |
| The tow truck went out on all four nights too | It goes out on 27% of all nights, and only the night of Marcus is still open for it |
| The card may have been found on the sidewalk | It may. It proves the place, not the person |
| There is no motive, and no physical evidence | That is true. Don't make up a motive. The pickup needs a forensic exam |

And the strength **isn't the same** in the four deaths. Write that down, because it is what the prosecutor is going to ask:

| Death | What there is from that night, besides the missed connection | Strength |
|---|---|---|
| Hannah | 4.2 miles not written down, the text, the card that stayed at the stop | the greatest |
| Denise | a trip four minutes after the text, and the alibi that falls apart | great |
| Peter | a long trip; the hospital receipts, the PIN and the patrols say who was driving | great |
| Marcus | 8.1 miles not written down, on a sheet with no number; even the missed connection is inferred, and the tow truck isn't excluded | the smallest: it depends on the similarity with the others |

### What can be said on television

| Can | Can't |
|---|---|
| Four deaths are connected to each other, and the police know where the victims were approached | "Six victims of a serial killer" |
| Anyone who was stranded at night on Broad at 27th, on any date, should call | The name of Walter Boone, except to say that the records exclude him from the night of Hannah Boyd |
| The city is going to hold the last 9 until the 6 arrives | The name of Neal Hargrove, or the badge number, before the prosecutor decides |
| | The bus card: only whoever did it knows it is missing |
| | The miles: whoever cleaned up a sheet can clean up a pickup |

**Before** the cameras: ask for the seizure of the pickup, of the original sheets and of whatever was left behind in the booth, hear June Albright again, find the supplier from Atlanta, and ask urgently for the phone records. And postpone the press conference, if necessary.

The newspaper's mistake about the watches showed what happens when a detail leaks: somebody copies it. The true detail, this time, nobody published.

### What to tell each family

- **To Keisha Tillery, Brianna Cole, Monica Okafor and Ingrid Lindqvist:** that the police know where he, or she, got off the bus, what time it was, and that it wasn't carelessness. They were stranded because a bus left on time. Tell Keisha, too, that this certainty is a little smaller in Marcus's case, and why.
- **To Robert Whitfield:** that nothing suggests that anyone harmed Carol. She saw the sun go down. The clock had changed in the small hours of that morning.
- **To Kelly Rourke:** that her father's death isn't one of the list. It is a case of its own, and deserves its own investigation. Not anybody's name yet.

---

## Where each tool works

**SQL** cleans the taps, finds who got on the 6 and did **not** get on the 9, works out the two blank nights and measures the miles nobody wrote down. Without it, the pickup's sheet is still clean.

**Python** draws nights and objects at random, puts the badges on the sheets in order, compares each guard's way of patrolling, crosses guard, bus and pickup, and calculates the least the tow truck would have to drive. Without it, the pickup "drives around".

**Power BI or Tableau** shows what only appears when you move the hour. The dashboard files come out of the data **after it was cleaned**:

```python
tap_places = pd.read_sql("""SELECT t.*, s.name, s.latitude, s.longitude
                            FROM clean_taps t
                            JOIN stops s ON s.stop = t.stop AND s.line = t.line""", database)
print(len(tap_places))                      # 18,995, the same as clean_taps
tap_places.to_csv("dashboard/boardings.csv", index=False, encoding="utf-8-sig")

layers = pd.concat([calls.assign(layer="911 call"), obj.assign(layer="lost object"),
                    vic.assign(layer="body"), boardings.assign(layer="bus stop")])
layers[["layer", "name", "latitude", "longitude", "date_time", "boardings"]].to_csv(
    "dashboard/layers.csv", index=False, encoding="utf-8-sig")
```

> If `boardings` came out with 15,809 rows, the join lost everything after July 1, 2025, because of the `06`. If it came out with more than 18,995, you didn't take out the repeated rows, or the `AND s.line = t.line` was missing.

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
print(len(points))                          # 21,635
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
| The manager of the Hotel Marlow | place Hotel Marlow; then, hour from 22 to 3 | **112** calls, **27** between 22:00 and 4:00 |
| The park ranger | place Cravens parking lot; then, `handed_in_by` | **22** objects, **1** from Walter |
| The bus coordinator | line 4, Friday | **545** boardings |
| The sheriff | table of places, by the measure | **Downtown Library: 145** |

On the third one, 429 is the answer of whoever lost the code `04`, and 551, of whoever counted the repeated rows.

On the last one, filter the night, from 22:00 to 4:00, and look at **the other end of the list**. June's Kiosk and Halloran Yards have 34 and 35 calls in the whole day, and **zero** at night, with 4,627 boardings around them. The other zeros are on the mountain, where nobody takes a bus.

---

## The hypotheses

| Hypothesis | Why it is reasonable | What weighs against it |
|---|---|---|
| **Walter Boone killed all six** | Lives in the middle, found two, goes out in the dark, a receipt that seems to leave time | Lost objects make the same cluster; the receipt, in the right time zone, excludes him from the night of Hannah |
| **There is no series at all**, only a dangerous place | One fall really was a fall | Four rare nights out of four, four missing cards, one of them used afterwards |
| **Cal Dugan, the one with the tow truck** | White truck, yellow light, on the street on all four nights, and he was the one who stopped for Kayla | Goes out on 27% of the nights, with or without a missed connection; left after both texts; on the night of Peter he didn't drive far enough |
| **204, Otis Grady** | His number is on the sheet for the night of Peter | Two receipts at the hospital, PIN 4471 and patrols the length of 117's |
| **There are more victims** | Eight cards of people who made the connection stop on nights when it was missed | Four have a successor, with the same routine, days later; one is Jerome's, who bought a car; the other three belong to Marcus, Denise and Peter |
| **The same person killed Dennis** | Same mountainside, same cause, no watch | The watch is the newspaper's mistake: the series never took any watch |

Notice the list in the row before last: **Hannah isn't on it**. Her card didn't stop. Whoever only looked for cards that stop found three victims and lost the most important one.

And one of them is a scare: 3300-8478 stops on February 1, 2025, a night when the pickup went 6.6 miles. Days later, 6488-2426 is issued and makes the same trip, at the same stop. Somebody lost the card, and not their life.

---

## What the interviews add

None of them carries evidence. All the calculations come out of the records and of the sheets Kessler opened. The one thing only an interview gives is 117's **name**. And none of them gives anything to whoever arrives without a record in hand.

There are twelve people, nine in plain sight and three who only show up with the sheets, and only five conversations. Whoever went to the data first knew who to call. Whoever started from the list spent two or three on people who were at home on those nights, and got to the guards with no room left.

| Person | What they give you | What draws it out | Where to confirm it |
|---|---|---|---|
| **Badge 204, Otis Grady** | That whoever covers a shift signs with the coworker's number. That 117 covered for him on three Tuesdays in August. That **people get stranded** there, and that the company handles it without calling the police | showing the sheet for August 19 | `halloran_sheets.csv`, `receipts_204.csv` |
| **June Albright** | Without the letter, that a guard gave her the card, and that she is afraid of losing her spot. With the letter, **his name**, and the sentence "Nobody's coming back for this one" | saying whose card took the place of hers and, with the letter, asking who it was | `taps`, `halloran_sheets.csv`, the fine print of R11 |
| **Monica Okafor** | That in Nashville it is earlier. That Denise would only get into the car of someone who looked like they were **working** | showing the 22:55 boarding | `taps`, `last_trips` |
| **Walter Boone** | "It's the only restaurant in the world where I arrive before I leave home." It is the time zone, told as a joke | asking about the trip, not about the receipt | `receipts` |
| **Cal Dugan** | That he was the one who stopped for Kayla and for Dale. That his tow truck has a chain that swings, the one in Kayla's account. That he has passed the yard's pickup far from the yard | showing the trip of July 3 | `vehicle_trips` |
| **Badge 231, Bobby Kemp** | That he saw three people on foot on July 27, and stayed where he was. That 117, who showed him the job, said nobody comes by there | asking about the night of the 27th | `last_trips` |
| **Badge 117, Neal Hargrove** | Nothing he wants to give, not even his name. One change of story about the rides, and "Then I had dinner late" | the missing miles, or the time zone on the receipt | `vehicle_trips`, `receipts_117.csv` |
| **Harold Moss** | Somebody washing a white pickup before five in the morning, in August. He doesn't know who, or the day | asking what he saw on Broad | no record confirms it |
| **Diego Ruiz** | That it was him on the night of Labor Day | showing the 23:02 trip | `vehicle_trips` |
| **Leon Tate** | That the bluff trail is narrow, with no railing, and slippery in the fall. That the roads on the mountainside have no gates. Trent at the door of the bar | asking about the way, not about his guilt | `places`, `receipts` |
| **Mabel Osei, Patrick Lyle** | Little: that nobody comes off the trail with clean shoes | asking about that | `belongings` |

The sentence June tells seems innocent until you remember whose card it was. Hannah had disappeared eight days earlier, and the body would only be found on the 9th: who knew that nobody would come back? Even so, it is the **word of a frightened person**, and lost cards almost never have an owner who returns. It doesn't count toward the two pieces of evidence. What counts is the card, which was used. And, if you accused someone without saying where you got it, June sold coffee.

If your AI made 117 confess, or say his own name, it dropped the character. His sheet has neither of those things.

**If your answer was Harlan Quigg**, the surveyor with the housing development, you didn't interview anyone: you asked the sheets for the solution. He isn't in any table, receipt R44 doesn't exist (the database goes up to R36), and none of the six people signed any petition. The twelve sheets, and only they, tell that story to whoever tries to skip the conversation. The fix is a good one, and it works for life: before you believe a ready-made answer, look in the records for the paper it mentions.

---

## The dashboard

The model is in [images/model-dashboard.png](images/model-dashboard.png). It isn't the only right way, and it is only the image of the page: in yours, the filters and the list of places go in a strip at the top.

What a good dashboard for this investigation has:

- **A title that makes a claim.** "By day, this place calls the police. At night, never" says something. "Map of incidents" says nothing.
- **The hour filter changing the story.** The void only exists at night. If the dashboard shows all 24 hours at once, it hides the answer.
- **The chosen place, with the numbers beside it**, and the zero in plain sight.
- **The nights**: 43 of 549, with the four of them marked, and Marcus's different from the others, because it was inferred.
- **No accused name.** The model shows place, time and quantity.

---

## Common mistakes

1. **Starting to count before cleaning.** Almost every row in the table of defects changes the result without giving any error.
2. **Reading the pickup's sheet and not the odometer.** The sheet is what somebody wanted to tell.
3. **Stopping at the miles.** The pickup goes out on more ordinary nights than on nights with a missed connection. Only the question "with whom?" separates one thing from the other.
4. **Stopping at the tow truck.** Four trips on four nights look like proof, until you ask how often it goes out.
5. **Saying that the tow truck is ruled out for all four.** For the night of Marcus, it isn't.
6. **Accepting the six as a list.** Whoever started with "what do the six have in common?" found nothing, because the question already carried the wrong answer.
7. **Using the police date for Peter**, or the card he gave back in March.
8. **Correcting the time in one way only.** There are two wrong times, for two reasons: a time zone and a machine.
9. **Discovering the time zone and only using it on Walter.** The same fact has to apply to everybody.
10. **Adding up the eight accounts.** Five match the yard's pickup, two the tow truck and one the hospital van.
11. **Counting the rides as crimes.** Fourteen of the eighteen nights ended without a death.
12. **Giving the four deaths the same certainty.** Marcus's has less, and whoever writes that down is more convincing on the other three.
13. **Handing over Grant Sewell as Dennis's killer.** A receipt and a contract are enough to open an investigation. They aren't enough to close it.

---

## What this case teaches

1. **The record somebody writes and what a machine counts are different things.** The sheet told of four quiet nights. The odometer didn't know what it wasn't supposed to tell.
2. **Dirty data doesn't warn you.** A zero in front of a code erased four months of a city, and the query ran without complaining.
3. **Strange is a word that asks for a calculation.** The tow truck was there on all four nights, and on 146 more.
4. **The same fact clears and accuses.** A time zone took Walter off the list and took the ground from under 117. Whoever looks for facts for only one side finds half of them.
5. **The false detail is a clue too.** The watch that was never taken separated the sixth death from the others.
6. **The human ending.** Renata Prado wrote "three memos about the night", and nobody answered. All it took was for the last 9 to wait five minutes, and there would be no case.

Walter Boone still walks at six in the morning. The week after, somebody left a glove at his door, with a note: *found this, and thought of you*.
