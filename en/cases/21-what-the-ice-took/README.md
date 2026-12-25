# Case 21: What the ice took

**Level:** very hard · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** everything you have learned, plus one new thing: talking to the people who were there

**Before this case:** finish Cases 01 to 20. This is the first of a tougher series. There are no hints and no list of missions. The [preparation](lesson.ipynb) teaches three new techniques, one for each tool, and you decide where to use them.

> **What is real and what isn't:** the story is fictional. The plant, the people, the boats and the death were made up. But the **city exists**, the **law exists** and the **dates are real**. You can, and should, do research on them.

## The story

**Itajaí, Santa Catarina, in the south of Brazil. Monday, December 8, 2025.**

You were hired by the local fishermen's association, with money from a raffle. The request is one line long: since September, the boats have been delivering the same fish as always and getting paid less. Nobody can say why. The plant's answer is that it's the ice.

The plant is **Frigorífico Vanzin**, the biggest buyer on the dock. It receives the fish, deducts the weight of the ice, pays for the rest and freezes it. The person who checked the weight in the small hours was **Nivaldo Brum**, a fish checker for twenty-two years.

Nivaldo died on **November 12**. The guard found the body at 5:40, in the water, by ramp 3. The report says drowning, with a blow to the head consistent with a fall. The police closed it as an accident: he supposedly left early, walked down to the ramp, which is outside the wall, and slipped. Wet ground, dark night, no sign of a struggle. His widow says he carried a notebook with a blue cover in his pocket, where he wrote down the weight of the boats. The notebook never turned up.

The association didn't ask you to investigate the death. It asked you to find the money.

**Your task:** find out where the missing weight went. And follow the records wherever they lead.

## Getting started

**In your browser, with nothing to install:** open the [preparation in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/21-what-the-ice-took/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` (if Windows can't find the command, use `py -m pip install pandas matplotlib ipykernel`) and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the files. If it shows `All set!`, you can start. Set aside eighteen to twenty-four hours, including the dashboard, over five or six days.

> Don't open `solution.md`, `generate_data.py`, `verify.py` or the `images` folder before you finish: they give away the ending. The files in `interviews` are for your AI to read, not you. `reserve-rule.md` is a plan B. Only open it if you **already know** which rule you are looking for and the official site doesn't respond.

## The three tools

You will need all three. An answer without the calculation that leads to it isn't finished.

| Tool | What it does in this case | What goes in your delivery |
|---|---|---|
| **SQL** | Crosses the tables, adds things up, and puts records from different sources on the same timeline | The queries, in the notebook |
| **Python** | Joins different clocks, measures distance and speed, counts what is normal and draws | The calculations and at least three charts, in the notebook |
| **Power BI or Tableau** | Connects the tables and redoes the calculation with every click | The dashboard file |

The notebook is the [lesson](lesson.ipynb) itself: it ends with an empty cell for each question, and another one that takes the tables to the dashboard.

## The data

The database [case21.db](case21.db) has fifteen tables. The purchases, the stock and the production cover August 1 to November 12, 2025. The badge records and the vessels' positions only cover November 1 to 12, from midnight on the first day to the end of the last one.

| Table | What it contains |
|---|---|
| `unloadings` | 224 rows, one per trip: `unloading`, `vessel`, the three times of the docking, `declared_species`, `gross_weight_kg`, `declared_ice_kg` and `checker` |
| `payments` | 224 rows: `unloading`, `paid_weight_kg`, `price_per_kg` and `amount_reais` |
| `vessels` | 14 rows: `vessel`, `owner`, `captain`, `length_m`, `gross_tonnage` and `tracker` |
| `positions` | 3,456 rows: `tracker`, `local_time`, `latitude` and `longitude`, every hour, from November 1 to 12 |
| `tracker_service` | 6 rows: `date`, `vessel` and `service` |
| `fuel` | 8 rows: `local_datetime`, `vessel`, `liters` and `pump` |
| `lots` | 172 rows: `lot`, `production_date`, `species` and `initial_boxes` |
| `stock` | 490 rows: `date`, `chamber`, `lot`, `species`, `boxes`, `kg`, `operation` and `document`. What was received is positive, what was sold is negative |
| `production` | 172 rows, one per species and working day: `day`, `line`, `species`, `hours` and `tonnes` |
| `labels` | 314 rows from the label printer's log: `local_datetime`, `lot`, `boxes` and `user` |
| `badges` | 870 rows: `local_datetime`, `person`, `reader` and `direction` |
| `tides` | 12 rows from the tide table: `local_datetime`, `height_m` and `type` |
| `places` | 8 rows: `place`, `meters_from_mouth` and `description` |
| `people` | 22 rows: `name`, `role`, `shift` and `badge` |
| `statements` | 8 rows: `person`, `role` and `statement` |

How the dock works:

- **The unloading.** There is only one unloading berth, berth 2, and one vessel at a time, big or small. The whole cargo is weighed, ice included, and the result is `gross_weight_kg`. The office enters `declared_ice_kg` later, deducts it and pays for what is left, at the price of the declared species. The checker on shift opens the unloading with their own password; `end_local` is the last weighing, which the scale records by itself.
- **The shifts.** Morning, from 7:00 to 15:00. Afternoon, from 15:00 to 23:00. Night, from 23:00 to 7:00. The production line and shipping don't work on Sundays; the checker comes in if there is a vessel.
- **The line.** The fish that was bought goes through the line, is weighed without ice in the `production` table, is frozen and becomes a box in the stock.
- **The prices per kilo** come from the species: bluefish is worth ten times more than mixed. **Mixed** is small, assorted fish, which becomes fish meal or bait.
- **The chambers.** Chamber 1 holds everything; chamber 2, only sardine. Both were empty on August 1, after the yearly cleaning. Each box holds 20 kilos and carries a label with the lot. A lot is born on the day the fish is frozen, and there is only one per species per day.
- **The badge** opens the gatehouse and the chambers. It records the direction, but it doesn't take a picture, and the gatehouse is the same for people and for cars. During an unloading, the dock gate stays open for the crew, and there is no reader there. The guard doesn't use the badge on the rounds, which are inside.
- **The trackers** are satellite devices that the law requires on large vessels. They send the position every hour. The device number is in the vessel's registration.
- **The time** in the plant's records and in the positions is already Itajaí local time, on a 24-hour clock.
- **The river.** The plant is on the bank of the Itajaí-Açu, near where it meets the sea. The `places` table tells how far each spot is from the river mouth. When the tide goes out, the water in the river runs toward the mouth; when it comes in, it runs upriver. The tide table is the case's own: don't use the real one.
- **The units.** Money is in reais (R$), the Brazilian currency. A tonne is 1,000 kilos.

The species in the data have common English names. If you do research, the official sources use the Portuguese ones. The first two letters of each lot come from them:

| In the data | In Portuguese | Lot |
|---|---|---|
| `Brazilian sardine` | *sardinha-verdadeira* | SV |
| `croaker` | *corvina* | CV |
| `weakfish` | *pescada-olhuda* | PO |
| `bluefish` | *anchova* | AN |
| `chub mackerel` | *cavalinha* | CA |
| `mixed` | *mistura* | MX |

## The interviews

Four people agreed to talk to you: Sílvia Tomazzoni, Dorival Küster, Marlene Cardoso and Ivo Haas. In the [interviews](interviews/) folder there is one file for each of them.

**How it works:** send **one file per conversation** to your AI, whether paid or free, and talk. Send it without reading it: the file says how that person reacts, and reading it first spoils the conversation. The AI answers as that person. Read [how-to-use.md](interviews/how-to-use.md) first.

The rules of the game:

- **Each person answers a fixed number of questions** and then ends the conversation. The number is in `how-to-use.md`. A badly asked question uses up an answer.
- **Nobody knows the whole case.** Each one knows their own piece, and will say "I don't know" about the rest.
- **They may lie**, out of fear, shame or calculation. Nothing they say is evidence.
- **Nothing is solved by an interview alone.** Every clue that matters can be confirmed in the records. If all you have is someone's word, you don't have anything yet.
- If you demand the answer to the case, you will get what that person believes. That isn't the same as the truth.

You don't need all four. A good detective asks three right questions and leaves.

## What the association needs to know

Answer in any order you like:

1. **The money.** Why have the boats been getting paid less since September? Show when it started, how you know, how much each vessel failed to receive, in reais, and how much of that the association can claim. The ice you take as normal is your choice: say which one it was and why. Do this calculation twice, along separate paths: in Python, in the notebook, and as a measure, on the dashboard. The two have to match.
2. **The cargo.** Is the fish in the chambers the fish the plant bought at the dock? If it isn't, say what changed, how much, on which trips, and where it went.
3. **The law.** Part of this story only becomes a problem for someone who knows the law, and the law isn't in the data. Find out which one it is, and bring the rule by name and number, with the dates and the area it covers. Also say which vessels on this list must have a tracker, and why. The official sources are in Portuguese, and your browser can translate them.
4. **The alibi.** Dorival Küster, captain of the *Novo Horizonte*, says that on the night of November 11 to 12 he was fishing 38 nautical miles offshore, and tells you to check the tracker. The tracker confirms it. Does it really? Show the calculation and a chart, made in Python.
5. **The night.** Do the records support the conclusion that it was an accident? Build the timeline of the night of November 11 to 12, say who was in the plant after midnight and what each record shows they did. Separate what goes to the police from what is still only suspicion, and explain the difference.

**The house rule:** no name is pointed at based on a single source. For each person, machine or event you claim, bring at least **two independent pieces of evidence**, that is, ones where a mistake in the first wouldn't cause the same mistake in the second. Two calculations on the same table count as one. A witness's word, on its own, doesn't count as evidence. And a strange record is only worth something if you show that it does **not** happen on the other days.

## Your dashboard

Besides the conclusion, make **a one-page dashboard** in Power BI or Tableau, which goes along with the association's complaint:

- it starts from the **tables of the case**, connected to each other, and the loss is a measure or a calculated field, never a number you pasted;
- it has filters for vessel, owner and month, and the loss changes with them;
- someone from outside should understand the main message in **one minute**;
- the missing money, vessel by vessel, has to fit on the page;
- the night of November 11 to 12 has to appear as a timeline. It comes from question 5: save the result of your query as one more CSV and take it along;
- no accusations on the page: only what the records show.

**The click test.** At the association's meeting, everyone will ask about what is theirs, and nobody will wait for you to go back to the notebook. With the dashboard open, answer only by clicking, and write down the four values in your delivery. **The loss** is everything the extra ice took; **what can be claimed** is only the part the association can complain about. Check which of the two each question asks for:

1. Zenaide, from the *Flor de Maio*: "How much did I lose just on the trips that arrived in October?"
2. Someone at the back: "Which owner lost the most, adding up all their vessels, and how much?"
3. Dorival: "Putting my two vessels together, how much can be claimed?"
4. The treasurer: "In which declared species was the loss biggest, and how much was it?"

## What to deliver

1. **A one-page conclusion**, in writing, answering the five questions, with the sources. Next to each number, say which question in the notebook it came from.
2. **The notebook**, with the queries, the calculations and the charts. Anyone who clicks **Run All** has to get the same numbers.
3. **The dashboard**: the tool's file (`.pbix` or `.twbx`), an image of the page and the four answers to the click test.
4. **The list of questions you asked in the interviews** and what each answer changed in your investigation. Including the questions that led nowhere.

When you finish, compare it with [solution.md](solution.md).

---

The characters, the plant and the vessels are fictional. Itajaí is a real city, and nothing here describes residents or businesses there.
