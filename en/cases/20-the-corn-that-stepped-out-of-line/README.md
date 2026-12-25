# Case 20: The corn that stepped out of line

**Level:** hard · **Tools:** SQL, Python and Power BI or Tableau

**You will practice:** everything you have learned so far, with the data and outside it

**Before this case:** solve Cases 16 to 19. This is the final exam for the three tools together: there are no new commands, no hints and no list of missions. If you want to warm up, start with the [preparation](lesson.ipynb).

> **What is real and what isn't:** the story is fictional. The co-op, the people and the fields were made up. But the **city exists**, and the dates are real. You can, and should, do research on them.

## The story

Monday, June 17, 2024. In Kearney, Nebraska, a small co-op planted corn for its neighbors between April and May. Now the plants are tall enough to be seen from above, and the drone brought bad news: of the 72 fields, **16 have crooked rows**.

The owners are asking for **9,060 dollars** in discounts. The manager, **Ruth Hadley**, already knows who to charge. She took the time each field was finished, checked the schedule to see who was working that shift, and the name of **Cody Barnes**, the youngest operator, came up in **10 of the 16** fields. He says he planted with care. But, about one of the fields, he won't talk.

The meeting with the owners is on Thursday. Ruth is tough, but fair: she handed you all the records and promised to change her mind, if someone gives her a reason to.

**Your task:** find out what made each field crooked and who should pay the bill.

## Getting started

**In your browser, with nothing to install:** open the [preparation in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/20-the-corn-that-stepped-out-of-line/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib ipykernel` (if Windows can't find the command, use `py -m pip install pandas matplotlib ipykernel`) and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the files. If it shows `All set!`, you can start. Set aside nine to twelve hours, over two or three days.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending. `reserve-measurement.csv` is a plan B. Only open it if you **have already found out** which measurement you are looking for and the official site didn't work.

## The data

The database [case20.db](case20.db) covers the planting, from April 22 to May 18, 2024, and the drone flight, in June. The instruments record in meters and centimeters: you don't need to convert anything.

| Table | What it contains |
|---|---|
| `fields` | 72 rows: `field` (the code), `owner`, `acres` (the size) and `discount_requested`, in dollars, empty when nobody complained |
| `strips` | 878 rows, sent by the tractors: `tractor`, `field`, `strip`, `start_utc`, `end_utc` and `steering` (`automatic`, or `manual` if the operator took the wheel at some stretch) |
| `measurements` | 7,776 rows, from the drone: `field`, `strip`, `point_m` (the distance from the start of the row, in meters) and `deviation_cm` |
| `schedule` | 72 rows, written by hand, in local time: `day`, `shift`, `tractor` and `operator` |
| `workshop` | 3 rows: `day`, `tractor` and `service` |
| `weather` | 27 rows: `day`, `rain_mm` and `wind_kmh` |
| `statements` | 8 rows: `person`, `role` and `statement` |

How the planting works:

- **A field** is a square some 400 meters on each side. It is divided into 12 **strips**, planted one after the other. Each strip takes some 25 minutes, because the tractor goes back and forth several times inside it. The drone measured one row per strip. A single operator plants the whole field, with the same tractor, within the shift.
- **The shifts** are `morning`, from 7:00 to 13:00, `afternoon`, from 13:00 to 19:00, and `night`, from 19:00 to 1:00. The night carries the date on which it **starts**.
- **Tractors 1, 2 and 3** have autopilot. The GPS calculates the position with satellite signals, received by an antenna on top of the cab, and the tractor follows the planned line with almost no one touching the wheel. The operator keeps an eye on it through a screen.
- **Tractor 4** is old, has no GPS and is always driven by hand.
- **The tractors** record the time in UTC, universal time. Sometimes they send the same row again.
- **The deviation** is the distance between where the row came up and where it should be. It is **positive** when the row came out to the right of the tractor, in the direction it was moving, and **negative** when it came out to the left.
- **It is normal** to be off by up to some 3 centimeters on autopilot, and a little more at the wheel.

The contract with the owners says:

- **A crooked field** is one where the average deviation, **ignoring the sign**, is over 10 centimeters. Its owner can ask for a discount.
- **Machine failure after a service:** the workshop pays, with a 90-day warranty.
- **Operating mistake:** comes out of the operator's bonus.
- **What the team had no way to avoid:** the co-op's emergency fund pays.
- **Two causes in the same field:** half for each, even if one alone would have been enough to make it crooked.
- **Change of plan decided by the operator:** it isn't a mistake, if they tell the management on the same day. Without the notice, the management decides who pays. In that case, list the amount as "to be decided" and say what you recommend.

## What Ruth needs to know

Answer in any order you like:

1. What made the fields crooked? Show how you know, field by field.
2. Is Ruth's count right? How many crooked fields did Cody plant, and what does that number prove?
3. What happened **outside** the co-op? Bring two sources and an official measurement. What does that measurement show, and what doesn't it show?
4. What happened in the field Cody won't talk about?
5. Who pays each of the 9,060 dollars? What goes on the wall on Thursday, and what should be discussed beforehand, in private?

**The house rule:** no name goes to the meeting based on a single source. For each person, machine or event you point to, bring at least two independent pieces of evidence, that is, ones where a mistake in the first wouldn't cause the same mistake in the second. Two calculations on the same records count as one.

## Your dashboard

Besides the conclusion, make **a one-page dashboard** in Power BI or Tableau for the meeting. The field owners will see it on the wall of the shed:

- someone should understand the main message in **one minute**;
- use three charts at most;
- the title should say what you found out, not just the subject;
- the parts of the bill should add up to 9,060 dollars;
- cite the outside source.

## Your conclusion

Copy the template and answer in your own words:

```text
The causes, and how many fields in each:
How I told one cause from another:
Ruth's count, and what was wrong with it:
What happened outside the co-op, with the sources:
What the official measurement shows, and what it doesn't:
The field Cody wouldn't talk about, with which independent evidence:
An explanation I tested and ruled out:
Who pays how much, adding up to 9,060 dollars:
What I corrected in the data, and how I know the correction is right:
My confidence (low, medium or high) in each answer, and why:
What the data doesn't show:
What the co-op should change, and what I would leave off the wall:
```

Finished? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, the co-op and the fields are fictional. Kearney is a real city, and nothing here describes residents or businesses there.
