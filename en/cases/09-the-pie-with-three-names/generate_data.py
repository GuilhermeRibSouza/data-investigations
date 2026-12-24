"""Generates the files for Case 09.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_data.py
You only need Python, nothing else to install. The result is always the same.
"""

import csv
import random
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent
DAYS = {"FRI": datetime(2026, 10, 9), "SAT": datetime(2026, 10, 10), "SUN": datetime(2026, 10, 11)}
OPENING, CLOSING = 10 * 60, 17 * 60  # in minutes
SLOWDOWN = (14 * 60, 16 * 60)  # Saturday, with the slow internet

ENTRIES = [
    (1, "Dorothy Hayes", "Cinnamon Apple"),
    (2, "Frank Cole", "Maple Pecan"),
    (3, "Ruth Ellison", "Ginger Peach"),
    (4, "June Ellis", "Peaches and Cream"),
    (5, "Dorothea Hays", "Caramel Apple"),
    (6, "Sam Porter", "Spiced Pumpkin"),
    (7, "Lucille Grant", "Lemon Meringue"),
    (8, "Henry Wu", "Cherry"),
    (9, "Beatriz Lima", "Cinnamon Banana"),
    (10, "Nora Fields", "Blueberry"),
]

# pie number: how many voters wrote each name (zero is the vote with no owner)
SPELLINGS = {
    1: {"Cinnamon Apple": 113, "Cinamon Apple": 5, "Cinnamon Apple Pie": 6},
    2: {"Maple Pecan": 116, "Maple-Pecan": 4, "Maple Pecan Pie": 3},
    3: {"Ginger Peach": 43, "Ginger Peech": 4, "Library Peach": 46, "Libary Peach": 3, "Ruth's Pie": 35},
    4: {"Peaches and Cream": 45, "Peaches and Cream Pie": 3},
    5: {"Caramel Apple": 52, "Carmel Apple": 5},
    6: {"Spiced Pumpkin": 74, "Spiced Pumkin": 5, "Spiced Pumpkin Pie": 4},
    7: {"Lemon Meringue": 67, "Lemon Merangue": 4, "Lemon Meringue Pie": 3},
    8: {"Cherry": 62, "Cherry Pie": 4},
    9: {"Cinnamon Banana": 67, "Cinnamon Banana Pie": 4},
    10: {"Blueberry": 50, "Blueberry Pie": 2},
    0: {"Peach": 5},
}

# pie number: (tablet votes during the slowdown, how many of them were sent again)
IN_SLOWDOWN = {1: (32, 19), 2: (18, 11), 3: (8, 5), 4: (3, 2), 5: (4, 2), 6: (6, 4), 7: (5, 3),
               8: (4, 2), 9: (4, 3), 10: (3, 1), 0: (0, 0)}

# people who voted on the tablet and on paper: (pie in the first vote, pie in the second, first source)
VOTED_TWICE = [(3, 1, "tablet"), (3, 2, "tablet"), (6, 1, "tablet"), (9, 8, "tablet"),
               (1, 7, "paper"), (2, 2, "paper")]

NOTES = [
    ("Friday", "09:55", "Pie number 3 arrived without a sign. I made one by hand: 'Library Peach', because the "
     "money from the slices goes to the repairs over there."),
    ("Friday", "10:00", "Voting is open. Each visitor gets a ballot with a code, valid only for that day."),
    ("Friday", "17:00", "Table closed. Ballot box and tablet locked in the cabinet."),
    ("Saturday", "10:50", "The official sign for number 3 arrived. I put it next to mine."),
    ("Saturday", "14:00", "The internet got slow. The 'Send' button takes a while to respond, and lots of people "
     "press it again."),
    ("Saturday", "14:05", "Walter went on stage to host the giant pumpkin contest."),
    ("Saturday", "14:20", "Dorothy's whole choir came to try her pie. There's a line for the tablet."),
    ("Saturday", "16:00", "The internet is back to normal. Walter just came off the stage, with no voice left."),
    ("Sunday", "12:30", "Another visitor voted on the tablet and then put a paper slip in the box. I explained "
     "that only the first vote counts."),
    ("Sunday", "17:00", "Voting closed. I sealed the box, turned off the tablet and handed everything to Walter."),
]

STATEMENTS = [
    ("Frank Cole", "second place",
     "I lost by four votes. I went to look at the spreadsheet and found votes from November. The fair ended on "
     "October 11! Someone added votes afterward, and only Walter had the files."),
    ("Walter Boone", "in charge of the count",
     "I've been friends with Dorothy for 30 years, and everybody knows it. I added up what was written. I only "
     "put together names that differed in capital letters or spaces. I saw other similar ones further down the "
     "list, but it wasn't up to me to decide which ones were the same pie."),
    ("Dorothy Hayes", "first place",
     "If I won with votes that don't count, I don't want the blue ribbon. And if Walter did the math, he did it "
     "right."),
    ("Helena Duarte", "voting table volunteer",
     "I was at the table all three days, from opening to closing. I wrote down everything that seemed out of the "
     "ordinary."),
    ("Marian Doyle", "librarian",
     "Visitors kept asking me where Ruth's pie was, and I sent them all to table number 3. Every slice helps pay "
     "for our roof."),
    ("June Ellis", "contestant",
     "There were two peach pies. Mine is the one with cream. If someone wrote just 'peach', not even I can tell "
     "which one they liked."),
    ("Dorothea Hays", "contestant",
     "People are always mixing me up with Dorothy. We aren't related, and my pie has caramel."),
    ("Ruth Ellison", "contestant",
     "I didn't even go to see the results. I sold every slice, and the library already has half the money for the "
     "roof."),
]


def mess_up(rng, text):
    """Changes only capital letters and spaces, as happens when everyone types their own way."""
    draw = rng.random()
    if draw < 0.15:
        text = text.lower()
    elif draw < 0.22:
        text = text.upper()
    draw = rng.random()
    if draw < 0.08:
        text += " "
    elif draw < 0.12:
        text = " " + text
    elif draw < 0.16:
        text = text.replace(" ", "  ")
    return text


def generate_votes(rng):
    """Returns (code, moment, source, pie, text) for everything sent, repeated or not."""
    first_votes = []
    for pie, spellings in SPELLINGS.items():
        texts = [name for name, times in spellings.items() for _ in range(times)]
        rng.shuffle(texts)
        in_slowdown, repeated = IN_SLOWDOWN[pie]
        for i, text in enumerate(texts):
            if i < in_slowdown:
                day, source, minute = "SAT", "tablet", rng.randrange(*SLOWDOWN)
            else:
                day = rng.choices(["FRI", "SAT", "SUN"], [30, 25, 45])[0]
                source = rng.choice(["paper", "tablet"])
                minute = rng.randrange(OPENING, CLOSING - 30)
                if day == "SAT" and source == "tablet" and SLOWDOWN[0] <= minute < SLOWDOWN[1]:
                    source = "paper"
            first_votes.append({"day": day, "minute": minute, "source": source, "pie": pie,
                                "text": mess_up(rng, text), "repeat": i < repeated})

    # Codes follow the order of arrival, with gaps for people who didn't vote.
    first_votes.sort(key=lambda v: (list(DAYS).index(v["day"]), v["minute"]))
    number = Counter()
    for vote in first_votes:
        number[vote["day"]] += rng.choice([1, 1, 1, 2])
        vote["code"] = f"{vote['day']}-{number[vote['day']]:04d}"

    sent = [(v["code"], v["day"], v["minute"], v["source"], v["pie"], v["text"]) for v in first_votes]
    for v in first_votes:
        if v["repeat"]:
            sent.append((v["code"], v["day"], v["minute"] + rng.choice([0, 1, 1, 2]), "tablet",
                         v["pie"], v["text"]))

    used = set()
    official = {number: name for number, _, name in ENTRIES}
    for first, second, source in VOTED_TWICE:
        vote = rng.choice([v for v in first_votes if v["pie"] == first and v["source"] == source
                           and not v["repeat"] and v["code"] not in used])
        used.add(vote["code"])
        sent.append((vote["code"], vote["day"], vote["minute"] + rng.randint(4, 25),
                     "paper" if source == "tablet" else "tablet", second, official[second]))

    return [(code, DAYS[day] + timedelta(minutes=minute), source, pie, text)
            for code, day, minute, source, pie, text in sent]


def simplify(text):
    return " ".join(text.lower().split())


def count_like_walter(votes):
    return Counter(simplify(text) for *_, text in votes).most_common()


def without_repeats(votes):
    seen = {}
    for vote in sorted(votes, key=lambda v: v[1]):
        seen.setdefault(vote[0], vote)
    return list(seen.values())


def check(votes):
    """Makes sure the data supports the solution and that one correction alone isn't enough."""
    official = count_like_walter(votes)
    assert official[0][0] == "cinnamon apple" and official[1][0] == "maple pecan"
    assert official[0][1] - official[1][1] == 4, official[:3]
    assert not any("peach" in name or "ruth" in name for name, _ in official[:5])

    # Only removing repeats gives Frank the win. Only joining the names keeps Dorothy ahead.
    clean = without_repeats(votes)
    assert count_like_walter(clean)[0][0] == "maple pecan"
    names_only = Counter(vote[3] for vote in votes).most_common()
    assert names_only[0][0] == 1 and names_only[0][1] > names_only[1][1]

    # With both corrections, Ruth wins by more than the votes with no owner.
    final = Counter(vote[3] for vote in clean).most_common()
    assert final[0][0] == 3 and final[1][0] == 1
    assert final[0][1] - final[1][1] > dict(final)[0], final

    # Every vote falls within the voting period, and the code confirms the day.
    for code, moment, *_ in votes:
        assert DAYS[code[:3]].date() == moment.date()
        assert OPENING <= moment.hour * 60 + moment.minute <= CLOSING

    # All the votes sent again on the tablet are from the time of the slow internet.
    by_tablet = Counter(code for code, _, source, *_ in votes if source == "tablet")
    for code, moment, source, *_ in votes:
        if source == "tablet" and by_tablet[code] > 1:
            assert code[:3] == "SAT" and 14 <= moment.hour <= 16


def write(name, header, rows):
    with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    rng = random.Random(2026)
    votes = generate_votes(rng)
    check(votes)

    # The paper slips came out of the box in no order. The tablet records them as they arrive.
    paper = [vote for vote in votes if vote[2] == "paper"]
    rng.shuffle(paper)
    tablet = sorted((vote for vote in votes if vote[2] == "tablet"), key=lambda v: v[1])

    write("paper_votes.csv", ["ballot", "date_time", "pie"],
          [(c, moment.strftime("%m/%d/%Y %H:%M"), text) for c, moment, _, _, text in paper])
    write("tablet_votes.csv", ["code", "sent_at", "vote"],
          [(c, moment.strftime("%d/%m/%Y %H:%M"), text) for c, moment, _, _, text in tablet])
    write("entries.csv", ["number", "contestant", "pie"], ENTRIES)
    write("results.csv", ["pie", "votes"], count_like_walter(votes)[:5])
    write("notes.csv", ["day", "time", "note"], NOTES)
    write("statements.csv", ["name", "role", "text"], STATEMENTS)
    print("Files created: paper_votes.csv, tablet_votes.csv, entries.csv, results.csv, "
          "notes.csv and statements.csv")


if __name__ == "__main__":
    main()
