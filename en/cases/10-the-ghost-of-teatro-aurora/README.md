# Case 10: The ghost of Teatro Aurora

**Level:** hard · **Tool:** Python (pandas and matplotlib)

**You will practice:** everything you have learned so far

**Before this case:** solve Cases 06 to 09. This is the final exam for Python: there are no new commands, no hints and no list of missions. If you want to warm up, start with the [preparation](lesson.ipynb).

## The story

Monday, November 23, 2026. Teatro Aurora, in Brazil, is 102 years old and has 180 seats and one ghost.

Since October, the piano on the stage has been playing by itself in the middle of the night. The computer shows **6 degrees below zero** on the stage, in the middle of spring. And dozens of visitors swear they saw a woman in white behind the curtain. The theater was about to close for lack of an audience. Now the night tours have a line that reaches the square.

Otília Campos, chair of the board, doesn't believe in ghosts. She believes in Benício Rocha, the night doorman for 40 years, who always said he would do anything to keep the theater from closing. She did the math: of the 24 nights when the piano played, he was on duty for **18**. When they asked him what he knew, Benício answered that some things were not his to tell.

On Friday, the board votes on firing him. Otília is tough, but she is fair. She handed you all the theater's records and asked that someone read them before the vote.

**Your task:** find out who, or what, is the ghost of Teatro Aurora.

> **Local customs:** *teatro* is Portuguese for theater. Brazil is in the Southern Hemisphere, so spring runs from September to December. Temperatures are in Celsius: water freezes at 0 °C, and a comfortable room is at about 20 °C.

## Getting started

**In your browser, with nothing to install:** open the [preparation in Google Colab](https://colab.research.google.com/github/GuilhermeRibSouza/data-investigations/blob/main/en/cases/10-the-ghost-of-teatro-aurora/lesson.ipynb). To keep your work, use **File > Save a copy in Drive**.

**On your computer:** download the case folder, install the libraries with `pip install pandas matplotlib` and open [lesson.ipynb](lesson.ipynb) in VS Code or JupyterLab.

The first cell prepares the files. If it shows `All set!`, you can begin.

> Don't open `solution.md`, `generate_data.py` or the `images` folder before you finish: they give away the ending.

## The data

The records run from September 1 to November 22, 2026.

| File | What it contains |
|---|---|
| [sound_september.csv](sound_september.csv), [sound_october.csv](sound_october.csv), [sound_november.csv](sound_november.csv) | What the stage microphone picked up: start, duration or end, type of sound and volume. The device changed version every month |
| [climate.csv](climate.csv) | Temperature (°C) and humidity (%) in the auditorium and on the stage, hour by hour, as the program shows them |
| [doors.csv](doors.csv) | Every time a door opened: `street`, `stage` or `workroom` |
| [keys.csv](keys.csv) | The key notebook, exactly as it was handwritten |
| [shifts.csv](shifts.csv) | Who was at the front door each night |
| [reports.csv](reports.csv) | What the public told the theater: when they sent it, which night it was about and the text |
| [box_office.csv](box_office.csv) | Tickets sold per day and per type of session |
| [maintenance.csv](maintenance.csv) | The work done in the building |
| [purchases.csv](purchases.csv) | What the theater bought |
| [statements.csv](statements.csv) | What people said |

How the theater works:

- **Dates with slashes** have the day first, as is usual in Brazil: `05/10/2026` is October 5. The devices write `2026-10-05`. All times use the 24-hour clock.
- **A shift** runs from 22:00 to 06:00 and carries the date on which it **starts**. What happens at 02:00 on the 11th belongs to the shift of the 10th. The reports use the same rule.
- **The doorman** stays at the entrance, by the street.
- **The stage** can only be reached through the `stage` door, in the hallway, or through the `workroom` door, which leads to the sewing workroom's inner staircase. The sensor records that the door opened, but doesn't say who went through.
- **The night tours** are on Fridays and Saturdays, from 22:00 to 23:00. Visitors stay in the auditorium.
- **The microphone** hears the stage, but doesn't know where the sound comes from. Music from a rehearsal and music from a ghost are recorded the same way.
- **The devices** sometimes lose their connection and send the same row again.

## What Otília needs to know

Answer in any order you like:

1. Why does the piano play by itself? Does the same explanation work for **every** night?
2. Where does the cold on the stage come from? What was the real temperature?
3. Who is the figure? Which reports can be trusted?
4. What is the evidence against Benício, and what is left of it after your investigation?
5. What should the board be told on Friday, and what does **not** need to be said?

**The house rule:** no name goes to the meeting based on a single source. For each person you point to, bring at least two independent pieces of evidence, meaning that a mistake in the first would not cause the same mistake in the second. Two calculations on the same records count as one. The rule applies to the person, not to each night, but say which nights each piece of evidence covers: your confidence may change from one to another.

## Your conclusion

Copy the template and answer in your own words:

```text
Why the piano plays, and how I tested that explanation:
The nights that explanation does not cover:
Where the cold comes from, and the real temperature:
Who the figure is, with which independent evidence:
Which reports I trust, and why:
What I would say about Benício, with numbers:
What I corrected in the data, and how I know the correction is right:
My confidence (low, medium or high) in each answer, and why:
What the data does not show:
What the theater should do, and what I would leave out of the meeting:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, theater and data are fictional.
