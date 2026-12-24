"""Generates the files for Case 13.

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
START, END = date(2025, 9, 1), date(2027, 2, 28)
NEW_MACHINE = date(2026, 9, 1)  # W5 starts running
CALEB_ARRIVES = date(2027, 1, 4)
FIRST_WORKSHOP = date(2026, 11, 5)  # from here on, Opal stops by the laundromat on Thursdays
MOVED_WORKSHOP = date(2027, 2, 11)  # this week, the workshop was on Friday
CLOSED = {date(2025, 11, 27), date(2025, 12, 25), date(2026, 1, 1),
           date(2026, 11, 26), date(2026, 12, 25), date(2027, 1, 1)}
SNOWSTORMS = {date(2026, 1, 27), date(2026, 12, 9), date(2027, 1, 21)}
BREAKS = [(date(2025, 12, 21), date(2026, 1, 2)), (date(2026, 12, 21), date(2027, 1, 2))]
# socks that go missing per 100 washes, not counting Opal: in the cold, there are more socks
COLD = {1: 2.7, 2: 2.6, 3: 2.2, 4: 1.6, 5: 1.3, 6: 1.0, 7: 1.0, 8: 1.0, 9: 1.4, 10: 1.6, 11: 2.0, 12: 2.5}
NEUTRAL = {"white": 24, "black": 20, "gray": 11}
COLORFUL = {"striped": 14, "red": 10, "green": 8, "yellow": 6, "polka-dot": 7}
SEED = 1378  # a draw in which the comparisons come out clear

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["1 Mon", "2 Tue", "3 Wed", "4 Thu", "5 Fri", "6 Sat", "7 Sun"]
SEASONS = ["winter", "spring", "summer", "fall"]


def event_on(day):
    if day in CLOSED:
        return "holiday"
    if day in SNOWSTORMS:
        return "snowstorm"
    if any(a <= day <= b for a, b in BREAKS):
        return "school break"
    if day == MOVED_WORKSHOP + timedelta(days=1):
        return "library workshop"
    if day.weekday() == 3 and day >= FIRST_WORKSHOP and day != MOVED_WORKSHOP:
        return "library workshop"
    if day.weekday() == 1:
        return "bingo night"
    if day.weekday() == 4 and day.month in (11, 12, 1, 2, 3):
        return "hockey game"
    if day.weekday() == 5 and 5 <= day.month <= 10:
        return "farmers market"
    return "none"


def attendant_on(day):
    if day.weekday() >= 4:
        return "Rosa"
    return "Caleb" if day >= CALEB_ARRIVES else "Dennis"


def generate(rng):
    """Returns the calendar, the washes, the missing socks and the ones Opal took."""
    calendar, washes, socks, by_opal = [], [], [], Counter()
    every_sock = NEUTRAL | COLORFUL
    day = START
    while day <= END:
        period = "2025_26" if day < date(2026, 9, 1) else "2026_27"
        calendar.append((day, f"{day.year}_{day.month:02d}", f"{day.month:02d}_{MONTHS[day.month - 1]}", period,
                           WEEKDAYS[day.weekday()], SEASONS[day.month % 12 // 3], event_on(day), attendant_on(day)))
        if day not in CLOSED:
            total = 0
            for machine in ["W1", "W2", "W3", "W4"] + ["W5"] * (day >= NEW_MACHINE):
                mean = (14 if day.weekday() >= 5 else 10) * (1.12 if day.month in (12, 1, 2) else 1)
                quantity = round(mean + rng.uniform(-3, 3))
                washes.append((day, machine, quantity))
                total += quantity
            todays = [rng.choices(list(every_sock), list(every_sock.values()))[0]
                      for _ in range(total) if rng.random() < COLD[day.month] / 100]
            if event_on(day) == "library workshop":
                taken = rng.choices(list(COLORFUL), list(COLORFUL.values()), k=rng.randint(4, 8))
                by_opal.update(taken)
                todays += taken
            rng.shuffle(todays)
            socks += [(day, color, "neutral" if color in NEUTRAL else "colorful") for color in todays]
        day += timedelta(days=1)
    return calendar, washes, socks, by_opal


def check(calendar, washes, socks, by_opal):
    """Makes sure every clue supports the solution and that Caleb can be cleared."""
    info = {row[0]: row for row in calendar}

    def count(keep, kind=None):
        return sum(keep(info[m[0]]) and kind in (None, m[2]) for m in socks)

    def rate(keep, kind=None):
        return 100 * count(keep, kind) / sum(x[2] for x in washes if keep(info[x[0]]))

    def in_months(*months):
        return lambda c: c[1] in months

    # Gus's sum is right: more than double. But the previous winter also went up.
    now, before = count(in_months("2027_01", "2027_02")), count(in_months("2026_01", "2026_02"))
    assert 2.2 < now / count(in_months("2026_09", "2026_10")) < 3
    assert before > 1.5 * count(in_months("2025_09", "2025_10"))
    assert now > 1.5 * before

    # Until October, nothing changes from one year to the next. From November on, it does.
    for month in ("09", "10"):
        assert abs(rate(in_months(f"2026_{month}")) - rate(in_months(f"2025_{month}"))) < 0.25
    for year, month in ((2026, "11"), (2026, "12"), (2027, "01"), (2027, "02")):
        assert rate(in_months(f"{year}_{month}")) - rate(in_months(f"{year - 1}_{month}")) > 0.6

    # Only on Thursdays, and only the colorful ones.
    def cold(period, weekdays=WEEKDAYS):
        return lambda c: c[3] == period and c[2][:2] in ("11", "12", "01", "02") and c[4] in weekdays

    thursday, others = ["4 Thu"], [d for d in WEEKDAYS if d != "4 Thu"]
    assert rate(cold("2026_27", thursday), "colorful") > 4 * rate(cold("2025_26", thursday), "colorful")
    assert abs(rate(cold("2026_27", others), "colorful") - rate(cold("2025_26", others), "colorful")) < 0.25
    assert abs(rate(cold("2026_27"), "neutral") - rate(cold("2025_26"), "neutral")) < 0.15
    by_day = {d: count(cold("2026_27", [d]), "colorful") for d in WEEKDAYS}
    assert by_day["4 Thu"] > 2.5 * max(v for d, v in by_day.items() if d != "4 Thu")

    # Without a workshop, Thursday is an ordinary day. With a workshop on Friday, socks vanish on Friday.
    without = [c[0] for c in calendar if cold("2026_27", thursday)(c) and c[6] not in ("library workshop", "holiday")]
    colorful = Counter(m[0] for m in socks if m[2] == "colorful")
    assert len(without) == 4 and sum(colorful[d] for d in without) <= 3 and colorful[date(2027, 1, 21)] == 0
    assert colorful[MOVED_WORKSHOP + timedelta(days=1)] >= 6 and colorful[MOVED_WORKSHOP] <= 1

    # Without the workshops, Caleb loses as many socks as Dennis did in the previous winter.
    def monday_to_wednesday(months):
        return lambda c: c[1] in months and c[4] in WEEKDAYS[:3]

    assert abs(rate(monday_to_wednesday(("2027_01", "2027_02"))) - rate(monday_to_wednesday(("2026_01", "2026_02")))) < 0.3

    # The student's estimate comes close to the program.
    workshops = [c[0] for c in calendar if c[6] == "library workshop"]
    ordinary = [c[0] for c in calendar if cold("2026_27")(c) and c[6] not in ("library workshop", "holiday")]
    normal = sum(colorful[d] for d in ordinary) / len(ordinary) * len(workshops)
    assert abs(sum(colorful[d] for d in workshops) - normal - by_opal.total()) <= 3


def main():
    calendar, washes, socks, by_opal = generate(random.Random(SEED))
    check(calendar, washes, socks, by_opal)

    def save(name, header, data):
        with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(data)

    save("days.csv", ["date", "year_month", "month", "period", "weekday", "season", "event", "attendant"],
           calendar)
    save("washes.csv", ["wash_date", "machine", "quantity"], washes)
    save("socks.csv", ["sock", "missing_date", "color", "type"],
           [(f"S{n:04d}", *row) for n, row in enumerate(socks, 1)])

    roles = {"striped": "Forest caterpillars, from striped socks", "red": "Foxes, from red socks",
              "green": "Choir frogs, from green socks", "yellow": "Chicks, from yellow socks",
              "polka-dot": "Ladybugs, from polka-dot socks"}
    cast = "\n".join(f"- {role}: {by_opal[color]}" for color, role in roles.items())
    (FOLDER / "program.txt").write_text(
        "PINE HARBOR LIBRARY\n"
        "Puppet theater: \"The Sock Forest\"\n"
        "Saturday, March 6, 2027, at 3 p.m. Free admission.\n\n"
        "CAST, made by the children of the workshop\n"
        f"{cast}\n\nTotal: {by_opal.total()} puppets, one per sock.\n\n"
        "THANKS\n"
        "To Opal Jensen, who taught each child to sew on a nose and brought the socks\n"
        "on the day of each workshop. And to the Blue Bubble laundromat, for its generous\n"
        "basket of donations, with that charming sign.\n", encoding="utf-8", newline="\n")
    print("Files created: days.csv, washes.csv, socks.csv and program.txt.")


if __name__ == "__main__":
    main()
