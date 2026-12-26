# Case 22: The map of the missing

**Level:** very hard · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** everything you have learned, plus one thing the course hasn't asked for yet: investigating with a map

**This case is a challenge.** Finish Cases 01 to 21 first. There is no lesson here: you get the database, an almost blank [notebook](notebook.ipynb) and the sergeant's questions. Choosing the tool and the path is part of the work.

> **What is real and what isn't:** the story is fictional. The people, the deaths, the companies, the bus lines and the newspaper were made up. But the **city exists**, the **streets and the trails exist**, and the **calendar is real**. You can, and should, do research on them.

> **About the subject:** the case deals with deaths. There are no violent scenes, and the victims appear through what they did in life.

## The story

**Chattanooga, Tennessee. Monday, November 17, 2025.**

Sergeant Joanne Kessler, from the county, called from inside her own car, with the windows up. She wanted someone from outside, who could read data and didn't owe anybody a favor.

Six people were found dead on the side of Lookout Mountain, between August 2024 and October 2025. One washed hospital sheets, another had taught school for thirty-one years. One waited tables, one answered phones, one welcomed hotel guests, one sold tools. The newspaper put the six points on a map, and the city stopped going out at night.

On Friday the 21st, at ten in the morning, the sheriff is going on television to say that there is a serial killer on the mountain. And to say a name: **Walter Boone**, 63, who lives alone in the middle of the map and found two of the bodies.

"I'm not saying he's innocent," Kessler said. "I'm saying nobody checked. Everybody looked at the same map and saw the same thing."

**Your task:** check, before Friday.

## Getting started

**In your browser, with nothing to install:** open the [notebook in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/22-the-map-of-the-missing/notebook.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` (if Windows can't find the command, use `py -m pip install pandas matplotlib ipykernel`) and open [notebook.ipynb](notebook.ipynb) in VS Code or JupyterLab.

The first cell prepares the files. If it shows `All set!`, you can start. Set aside at least twenty hours, including the dashboard, over six or seven days.

> Don't open `solution.md`, `generate_data.py`, `texts.py`, `verify.py` or the `images` folder before you finish: they give away the ending. The files in `interviews` are for your AI to read, not you.

**If you get stuck and want to give up,** the [help](help/READ-FIRST.md) folder is for that moment, and only for it. It has nudges and examples of commands. No file in there tells the answer, but the case is better without them.

## The three tools

You will need all three. An answer without the calculation that leads to it isn't finished.

| Tool | What it does in this case | What goes in your delivery |
|---|---|---|
| **SQL** | Crosses the tables and counts | The queries, in the notebook |
| **Python** | Draws the maps, measures distance and time, and tests what could be a coincidence | The calculations and at least three charts, two of them maps, in the notebook |
| **Power BI or Tableau** | Puts everything on the same map and redoes the calculation with every click | The dashboard file |

The [notebook](notebook.ipynb) opens the database and the map, has a blank cell for each question, and takes the tables to the dashboard.

## The data

The database [case22.db](case22.db) has fifteen tables and covers May 1, 2024 to October 31, 2025.

| Table | What it contains |
|---|---|
| `victims` | 6 rows: `case_id`, `name`, `age`, `occupation`, `missing_on`, `found_on`, `latitude` and `longitude` of where the body was found, and `cause` |
| `belongings` | 35 rows: `case_id`, `item` and `note`. It is everything each person had with them |
| `statements` | 38 rows: `statement`, `taken_on`, `person`, `role` and `text` |
| `news` | 8 rows from the *Chattanooga Ledger*: `date`, `title` and `text` |
| `places` | 26 rows: `place`, `type`, `description`, `latitude` and `longitude` |
| `missing_persons` | 66 rows, one per missing person record: `record`, `recorded_on`, `name`, `age`, `home_latitude`, `home_longitude`, `outcome`, `located_on`, `located_latitude` and `located_longitude` |
| `calls` | 1,400 rows: `call`, `date_time`, `type`, `latitude` and `longitude` |
| `trail_finds` | 240 rows, one per object found on the city's trails, on both sides of the river: `find`, `date_time`, `object`, `latitude`, `longitude` and `handed_in_by` |
| `stops` | 74 rows, one per stop on each bus line: `stop`, `line`, `sequence`, `name`, `latitude` and `longitude` |
| `cards` | 718 rows: `card`, `type`, `issuer` and `issued_on` |
| `taps` | 18,879 rows: `card`, `date_time`, `line` and `stop` |
| `last_trips` | 2,745 rows, one per bus line and per night: `night`, `line`, `scheduled_departure`, `actual_departure`, `scheduled_arrival` and `actual_arrival` |
| `companies` | 5 rows: `company`, `business`, `place`, `vehicle`, `description` and `how_recorded` |
| `vehicle_trips` | 7,267 rows, one per trip: `company`, `vehicle`, `driver`, `left_at`, `returned_at`, `odometer_out`, `odometer_in` and `reason` |
| `receipts` | 33 rows: `receipt`, `person`, `store`, `city`, `printed`, `amount_usd`, `items` and `payment` |

How the records work:

- **The address** in `missing_persons` is the home of whoever disappeared, copied from their ID. Where the person was **last seen**, and at what time, nobody put in any table: it is in the statements, in words. The `places` table helps you turn the words into points on the map.
- **`missing_on`** is the date the police wrote down, in the first conversation with whoever noticed the absence.
- **The calls** are a sample of 1,400 calls to 911, the emergency number, answered by the city's call center.
- **The bus.** There are five lines, with the same schedule every night of the year. The `taps` table has the boardings on the last three trips of each line. Passengers tap their card when they get **on**, on each bus they take, and don't tap it when they get off. `sequence` gives the order of the stops, and one stop can serve more than one line.
- **The regular cards** are bought from a machine and carry no name. Companies also give cards to their employees.
- **`last_trips`** only has the last trip of the night: when it left the first stop and when it arrived at the last one.
- **The vehicles.** In October, the task force asked for the records of five companies that drive at night. The driver is the one who fills them in. The odometer is in **miles**.
- **The receipts** were handed in by the people themselves or requested from the stores. `printed` is what is on the paper, the way each store's machine prints it: month first, and `AM` or `PM` at the end.
- **The time** in the other tables is on a 24-hour clock.
- **What doesn't exist:** the phone companies' records depend on a judge and won't arrive before Friday. The lab found nothing that points to anyone.

[map-background.png](map-background.png) is a map of the city for you to put your points on. It goes from latitude **34.982** to **35.080** and from longitude **-85.385** to **-85.235**, with no margin.

## The statements

In this case they are half of the investigation. There are 38 of them, taken by different people, over fifteen months, and none was checked against another.

- **Almost everyone tells the truth they know.** That doesn't mean they are right: honest people get dates, times and places wrong.
- **Some of them lie**, and not everyone who lies did something.
- **Date and place come the way people talk**: a holiday, a birthday, a painted wall. Turning that into a day, a time and a point on the map is your job.
- Read all of them once before you query any table. And read them again halfway through: several only make sense later.

## The interviews

Five people agreed to talk to you again: Walter Boone, Monica Okafor, June Albright, Otis Grady and Neal Hargrove. In the [interviews](interviews/) folder there is one file for each of them.

**How it works:** send **one file per conversation** to your AI, whether paid or free, and talk. Send it without reading it: the file says how that person reacts, and reading it first spoils the conversation. Read [how-to-use.md](interviews/how-to-use.md) first.

The rules of the game are the same as in Case 21: each person answers a fixed number of questions, nobody knows the whole case, they may lie, and **nothing is solved by an interview alone**. You don't need all five.

## What the sergeant needs to know

Answer in any order you like:

1. **The map.** The six points are close together, and Walter Boone's house is in the middle of them. The sheriff says that incriminates him. Does it? Show it with a map and with a calculation.
2. **The deaths.** The sheriff is going to say "serial killer". What connects these deaths, if anything does? Whatever you claim, show in Python that it isn't a coincidence, and explain the calculation. Also say what the records show about each of the six.
3. **The place.** The newspaper marked where each person was found. What is missing is the place that matters: where it all began. Point to it on the map and say how you got there.
4. **The alibis.** Check Walter Boone's for the night of Hannah Boyd, and every other one that comes up in the statements. Show the timeline, with the time of each record.
5. **The name.** If the records support a name, say which one, with what evidence and how far it goes. If they don't, say so. Then write what can be said on television on Friday, what can't, and what Kessler should tell each of the six families.

**The house rule:** no name is pointed at based on a single source. For each person or event you claim, bring at least **two independent pieces of evidence**, that is, ones where a mistake in the first wouldn't cause the same mistake in the second. Two statements from people who talked to each other count as one. Not everything you need to know is in the database: when you use a fact from outside, bring the source. And a strange record is only worth something if you show that it does **not** happen on the other nights.

## Your dashboard

Besides the conclusion, make **a one-page dashboard** in Power BI or Tableau, for the sergeant to open at Thursday's meeting:

- the center of the page is **a map** with more than one layer, and whoever opens it can turn each one on and off. Power BI's map visual only works with a work or school account. If yours is a personal one, or if you don't have one, see the other ways in [map-on-the-dashboard.md](map-on-the-dashboard.md): they count just the same;
- whoever opens it chooses a place from the `places` list, and the dashboard says **how many calls, how many boardings and how many objects found** there are within 500 meters. They are measures or calculated fields, never numbers you pasted;
- it has a filter for the hour of the day and one for the day of the week;
- someone from outside should understand the main message in **one minute**;
- no accusations on the page: only what the records show.

**The click test.** At the meeting, everyone will ask one thing, and nobody will wait for you to go back to the notebook. With the dashboard open, answer only by clicking, and write down the four values in your delivery. The day of the week is that of the record's date: 00:10 on Saturday is already Saturday.

1. The manager of the Hotel Marlow: "How many calls were there within 500 meters of us? And only between 22:00 and 4:00?"
2. The park ranger: "How many objects were found within 500 meters of the Cravens parking lot? And how many of those did Walter hand in?"
3. The bus coordinator: "How many boardings did line 4 have on Fridays?"
4. The sheriff: "Of all the places on the list, which one has the most calls within 500 meters, and how many?"

## What to deliver

1. **A conclusion of up to two pages**, in writing, answering the five questions, with the sources. The lists in items 4 and 5 go separately, and don't count toward those pages. Next to each number, say which question in the notebook it came from.
2. **The notebook**, with the queries, the calculations and the charts. Anyone who clicks **Run All** has to get the same numbers.
3. **The dashboard**: the tool's file (`.pbix` or `.twbx`), an image of the page and the four answers to the click test. If you opened the help folder, say what you opened.
4. **The statements you used**, with what each one became: which day, which time, which point on the map. Also say which ones you discarded, and why.
5. **The list of questions you asked in the interviews** and what each answer changed in your investigation. Including the ones that led nowhere.

When you finish, compare it with [solution.md](solution.md).

---

Map: streets, trails and rivers © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the ODbL license. The coordinates in the tables were drawn or chosen on that map, and `base_map.json` is an excerpt of it.
