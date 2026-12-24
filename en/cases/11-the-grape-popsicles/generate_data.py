"""Generates the files for Case 11.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
All you need is Python, with nothing else to install. The result is always the same.
"""

import csv
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent
START, END = date(2026, 10, 5), date(2026, 12, 12)  # ten weeks, Monday to Saturday
POSTER = date(2026, 11, 9)  # from here on, water aerobics thinks the popsicle is included
NINAS_DAY_OFF = date(2026, 11, 26)  # Otto covers, and the popsicles vanish all the same
CLASS_CANCELED = date(2026, 12, 1)  # Nina is there, and nothing vanishes
PRICE = 4
FORGETFUL = 0.022  # on any day, someone forgets to pay

DAYS = ["1 Mon", "2 Tue", "3 Wed", "4 Thu", "5 Fri", "6 Sat"]
FLAVORS = {"coconut": 30, "lime": 22, "grape": 18, "strawberry": 17, "passion fruit": 13}
TRAFFIC = {9: 1, 10: 2, 11: 2, 12: 1, 13: 1, 14: 2, 15: 3, 16: 3, 17: 2}  # weight of each hour

WALL = """THE POOL WALL

What is hanging there today, in the order it appears:

1. "No running by the pool."
2. "Please shower before getting in the water."
3. "Summer camp: grape popsicle included with your class!"
4. "Found a swim cap? Leave it at the front desk."

Posters 1, 2 and 4 have always been there. Number 3 was in the storage room and
was put up by Beto on Monday, November 9, 2026.
"""


def lifeguard(day):
    if day == NINAS_DAY_OFF:
        return "Otto"
    return {1: "Nina", 3: "Nina", 5: "Sofia"}.get(day.weekday(), "Otto")


def activity(day, hour):
    weekday = day.weekday()
    if hour == 10 and weekday != 5 or hour == 9 and weekday == 5:
        return "kids' swimming"
    if weekday in (1, 3):
        if hour == 15 and day != CLASS_CANCELED:
            return "water aerobics"
        if hour == 17:
            return "team practice"
    elif weekday != 5 and hour == 15:
        return "adult swimming"
    return "open swim"


def generate(rng):
    """Returns (date, hour, flavor, paid) for each popsicle taken."""
    rows = []
    day = START
    while day <= END:
        if day.weekday() != 6:
            saturday = day.weekday() == 5
            for _ in range(rng.randint(52, 68) if saturday else rng.randint(13, 21)):
                hour = rng.choices(list(TRAFFIC), TRAFFIC.values())[0]
                if activity(day, hour) == "water aerobics" and rng.random() < 0.7:
                    hour = 16  # the class hardly ever bought popsicles
                flavor = rng.choices(list(FLAVORS), FLAVORS.values())[0]
                rows.append((day, hour, flavor, "no" if rng.random() < FORGETFUL else "yes"))
            if day >= POSTER and activity(day, 15) == "water aerobics":
                rows += [(day, 15, "grape", "no")] * rng.randint(11, 14)
        day += timedelta(days=1)
    return sorted(rows)


def check(rows):
    """Makes sure every clue supports the solution and that Nina can be cleared."""
    unpaid = [row for row in rows if row[3] == "no"]
    from_class = [x for x in unpaid if activity(x[0], x[1]) == "water aerobics" and x[0] >= POSTER]
    others = [x for x in unpaid if x not in from_class]

    # The jump starts in the week of the poster.
    weeks = Counter((x[0] - START).days // 7 for x in unpaid)
    assert max(weeks[n] for n in range(5)) * 2 < min(weeks[n] for n in range(5, 10))
    # Saturday has the most popsicles, but not the most unpaid ones.
    assert Counter(x[0].weekday() for x in rows).most_common(1)[0][0] == 5
    assert {d for d, _ in Counter(x[0].weekday() for x in unpaid).most_common(2)} == {1, 3}
    # Grape only leads among the unpaid ones.
    assert Counter(x[2] for x in rows if x[3] == "yes").most_common(1)[0][0] == "coconut"
    assert Counter(x[2] for x in unpaid).most_common(1)[0][0] == "grape"
    # Without the class, Nina is no different from the others.
    rates = {}
    for name in ("Nina", "Otto", "Sofia"):
        total = sum(lifeguard(x[0]) == name for x in rows) - sum(lifeguard(x[0]) == name for x in from_class)
        rates[name] = sum(lifeguard(x[0]) == name for x in others) / total
    assert max(rates.values()) < 0.035 and max(rates.values()) - min(rates.values()) < 0.015, rates
    # The two days that separate Nina from the class.
    by_day = Counter(x[0] for x in unpaid)
    assert by_day[NINAS_DAY_OFF] >= 11 and by_day[CLASS_CANCELED] <= 1


def main():
    rows = generate(random.Random(11))
    check(rows)
    with open(FOLDER / "popsicles.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["popsicle", "date", "week", "day", "hour", "flavor", "price", "paid", "activity", "lifeguard"])
        for n, (day, hour, flavor, paid) in enumerate(rows, 1):
            monday = day - timedelta(days=day.weekday())
            writer.writerow([f"P{n:04d}", day, monday, DAYS[day.weekday()], f"{hour:02d}h", flavor, PRICE, paid,
                             activity(day, hour), lifeguard(day)])
    (FOLDER / "wall.txt").write_text(WALL, encoding="utf-8", newline="\n")
    print("Files created: popsicles.csv and wall.txt.")


if __name__ == "__main__":
    main()
