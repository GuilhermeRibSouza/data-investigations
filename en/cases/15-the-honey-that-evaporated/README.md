# Case 15: The honey that evaporated

**Level:** hard · **Tool:** Power BI or Tableau

**You will practice:** everything you have learned so far, and a dashboard to show to other people

**Before this case:** solve Cases 11 to 14. This is the final exam for Power BI and Tableau: there are no new commands, hints or list of missions. If you want to warm up, start with the [preparation](lesson.md).

## The story

Monday, October 18, 2027. In Clover Ridge, a small town in Vermont, in the United States, 24 beekeepers take their honey to the same co-op. It weighs the buckets, fills the jars and shares out the money.

This year, the numbers don't add up. According to the records, **794 more pounds of honey** came in than went out in jars.

Harold Finch, the treasurer, put together a dashboard and found someone to blame. **June Hollis**, who has run the reception desk for 20 years, changed 14 deliveries after they were finished. She admits she changed them, but won't say why. Around town, the joke is that it was the bear.

![Harold's dashboard: 794 pounds are missing; June made 14 changes, which add up to 568 pounds](lesson-images/harolds-dashboard.png)

The meeting is on Saturday, and that dashboard will be on the big screen. Harold is tough, but fair: he said he will replace it if someone brings him a better one.

**Your task:** find out where the honey went and redo the dashboard the meeting is going to see.

## Getting started

1. Download the eight `.csv` files to one folder.
2. Open your tool, Power BI Desktop or Tableau. If you haven't installed it yet, see how in [Case 11](../11-the-grape-popsicles/README.md).
3. If you like, go through the [preparation](lesson.md). It shows how to link the tables and where to review each feature, without giving any clues.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending.

## The data

There are two seasons: 2026 and 2027, always from June to October.

| File | What it contains |
|---|---|
| [old_scale.csv](old_scale.csv) | 508 rows: the deliveries until July 31, 2027. `record`, `delivery`, `beekeeper`, `date`, `received_by` and `pounds` |
| [new_scale.csv](new_scale.csv) | 191 rows: the deliveries from August 2, 2027 on. `record`, `delivery`, `member`, `date`, `received_by` and `weight`, also in pounds |
| [bottling.csv](bottling.csv) | 690 rows: each bucket that was turned into jars. `delivery`, `bottling_date`, `days_in_shed`, `mark` (the one on the lid) and `pounds_in_jars` |
| [beekeepers.csv](beekeepers.csv) | 24 rows: `beekeeper` (the code), `name`, `lid_mark`, `years_in_coop`, `hives_2026` and `hives_2027` |
| [days.csv](days.csv) | 306 rows: `day`, `season` and `month` |
| [shed.csv](shed.csv) | 137 rows, 2027 only: `night`, `fence`, `buckets_evening` and `buckets_morning` |
| [changes.csv](changes.csv) | 21 rows, 2027 only: `change`, `delivery`, `date`, `time` (on a 24-hour clock), `who` and `field` |
| [statements.csv](statements.csv) | 9 rows: `person`, `role` and `statement` |

How the co-op works:

- **A delivery** is one bucket of honey, with a code of its own, such as `E0001`. The `record` is the number of the row the scale sent to the system.
- **The lid** of each bucket has the beekeeper's mark painted on it. The list of marks is in `beekeepers`.
- **The reception desk** weighs the bucket and writes down whose it is. On the new scale, the beekeeper's code is typed by hand.
- **The shed** keeps the buckets until bottling, for a few days. At night, an electric fence surrounds it. Someone counts the buckets at the end of the day and again in the morning.
- **Bottling** opens one bucket at a time, empties it and weighs the honey once it is in the jars. The last season ended on October 15, with the shed empty.
- **The system** stores who changed a delivery and which field changed. It doesn't store what was written before.
- **The payment** is 4 dollars per pound recorded under each person's name. The one for 2027 only goes out after the meeting.

> **A pound** (`lb`) is about 450 grams. It is the everyday unit of weight in the United States. Since everything here is in pounds, you don't need to convert anything.

## What Harold needs to know

Answer in any order you like:

1. Why don't the numbers add up? Does the same explanation work for the **whole** difference?
2. How much honey was really lost?
3. Does the bear have anything to do with it?
4. What did June do, and what happened to the honey from those 14 deliveries?
5. What should go on the big screen on Saturday, and what should be talked about first, in private?

**The house rule:** no name goes to the meeting based on a single source. For each person (or bear) you point to, bring at least two independent pieces of evidence, meaning that a mistake in the first wouldn't cause the same mistake in the second. Two calculations on the same records count as one.

## Your dashboard

Besides the conclusion, make **a one-page dashboard** to replace Harold's. It is going on a big screen, in front of people who have never opened a spreadsheet:

- someone should understand the main message in **one minute**;
- use three charts at most;
- the title should say what you found out, not just the topic;
- the parts should add up to the total. If any pounds fit in two parts, choose one and say which.

## Your conclusion

Copy the template and answer in your own words:

```text
The parts of the difference, in pounds, adding up to 794:
How I tested each part:
How much honey was really lost, and how:
The bear, with which independent evidence:
What June did, with which independent evidence:
Why Harold's dashboard was convincing, and where it was wrong:
What I corrected in the data, and how I know the correction is right:
My confidence (low, medium or high) in each answer, and why:
What the data doesn't show:
What the co-op should change, and what I would keep off the big screen:
```

Done? Compare it with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, the co-op and the data are fictional.
