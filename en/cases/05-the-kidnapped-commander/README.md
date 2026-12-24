# Case 05: The kidnapped Commander

**Level:** hard · **Tool:** SQL (SQLite)

**You will practice:** everything you have learned so far

**Before this case:** solve the first four. This is the final exam for SQL: there are no new commands, no hints and no list of missions. If you want to warm up, read the [preparation](lesson.md).

## The story

In the early hours of Sunday, October 18, 2026, Commander Alcides, garden gnome and mascot of the Jabuticabeira Building, vanished during Dona Zulmira's 80th birthday party, which had started on Saturday evening. In his place, only an empty pedestal was left. In the elevator, a note appeared:

> *I have the Commander. I want 30 brigadeiros on the ground-floor stairs by 18:00. No beijinhos.*
>
> *The Kidnapper*

The garden has only one way in, a gate that opens with an electronic key fob. Eunice, the building manager, pulled the night's report: **nobody went through the gate between midnight and one in the morning.** And yet a photo taken at 00:10 still shows the Commander, and by 00:41 he was gone.

Eunice can't explain the gate, but she has already settled on a culprit. Valdir, from 302, complained about the gnome at three residents' meetings, and the note was printed under his username. The next residents' meeting is set for 11:00.

**Your task:** find out what happened to the Commander before the meeting.

> **Local vocabulary:** *brigadeiros* are chocolate fudge balls served at every Brazilian birthday party. *Beijinhos* are the coconut version. *Dona* is a respectful title used before a woman's first name.

## Getting started

1. Download the file [case05.db](case05.db).
2. Open it in [DB Browser for SQLite](https://sqlitebrowser.org/).
3. Run a test query:

```sql
SELECT * FROM people;
```

If you get 20 rows, you are all set.

> Don't open `solution.md` or `generate_database.py` before you finish: both give away the ending.

## The data

The data runs from September 21, 2026 to October 18, 2026, at 10:00, when it was extracted.

| Table | What it contains | Columns |
|---|---|---|
| `people` | Residents and the night doorman | `id`, `name`, `birth_year`, `apartment`, `role` |
| `fob_notebook` | The key fob handovers, copied exactly from the handwritten notebook | `id`, `date` (`DD/MM/YYYY`), `fob` (the number), `given_to`, `reason` |
| `access_log` | Records from the fob readers | `id`, `reader` (`entrance`, `garden`, `office` or `workshop`), `logged_at`, `fob`, `direction` (`in` or `out`) |
| `elevator` | The elevator's trips | `id`, `logged_at`, `fob`, `origin`, `destination`, `weight_kg` (the total load in the elevator) |
| `print_jobs` | What came out of the office printer | `id`, `logged_at`, `username`, `pages` |
| `photos` | Photos from the party and the following morning | `id`, `taken_at`, `author_id`, `description` |
| `inventory` | The building's belongings | `id`, `item`, `location`, `weight_kg`, `since` |
| `statements` | What people said | `id`, `person_id`, `text` |

How it works:

- **Dates in `fob_notebook`** have the day first, as is usual in Brazil: `03/10/2026` is October 3.
- **Times** are in the format `YYYY-MM-DD HH:MM`. Photos use the phone's clock, which is synced over the internet.
- **Fobs** change hands. When one fails, the person returns it and gets another; the old one is repaired and goes back into circulation. Each handover is valid from the day written in the notebook until the same fob is given to someone else.
- **For the `entrance` reader**, `in` means entering the building. For the others, it means entering the garden, the office or the workshop.
- **In the elevator**, floors go from 1 to 6, `0` is the ground floor and `-1` is the basement, where the workshop is. The garden and the office are on the ground floor. The first digit of the apartment number is the floor. The elevator only runs with a fob, and the weight can vary by 1 kg either way.
- **The stairs** go from the basement to the 6th floor and have no reader.
- **At the printer**, each person types their own username. There is no password.

## What Eunice needs to know

Answer in any order you like:

1. When did the Commander leave the garden, and how did someone get through the gate if the report shows nobody?
2. Who had the fob that was used to take him?
3. Where is he probably now, at 10:00?
4. Who probably printed the note? Is it the same person who took the Commander?
5. What is the evidence against Valdir, and how much of it still holds up?

**The house rule:** no name goes to the meeting based on a single source. For each accusation, bring at least two independent pieces of evidence, meaning that a mistake in the first would not cause the same mistake in the second. Two queries on the same records count as one.

## Your conclusion

Copy the template and answer in your own words:

```text
What happened to the Commander, in order:
Why the gate report showed nobody:
Who had the fob, and which independent evidence supports that:
Where the Commander probably is:
Where the note came from:
What I would say about Valdir at the meeting:
What I corrected in the data, and how I know the correction is right:
My confidence (low, medium or high) in each answer, and why:
What the data does not show:
What the building should change:
```

Finished? Compare with the [annotated solution](solution.md) and find out how the story ends.

---

The characters, building and data are fictional.
