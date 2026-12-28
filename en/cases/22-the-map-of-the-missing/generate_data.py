"""Generates the database for Case 22. It tells the ending: don't open it before you finish.

Everything here is fiction: people, companies, bus lines and deaths were made up.
The city, the streets, the calendar and the sunsets are real. The streets and trails come
from base_map.json, © OpenStreetMap contributors, ODbL 1.0 license.

Every record is born from the same timeline. The order is always this one:

    night -> last trip of each line -> who boarded -> who was left stranded
          -> trips of the truck -> odometer -> receipts

That way no record contradicts another by accident: whatever doesn't match is what the
case is hiding. Only at the end, when the story is ready, each system spoils the data in
its own way: a clock that didn't go back an hour, replaced cards, repeated rows, blank
arrivals, trips nobody wrote down, sheets nobody signed, numbers copied wrong. The odometer
doesn't forget. And, in the last step, the guards' names, PINs and receipts leave the
database and go into kessler.dat, locked.
After generating it, run verify.py, which tries to knock down the solution.
"""

import bisect
import csv
import io
import json
import math
import os
import random
import re
import sqlite3
from datetime import date, datetime, timedelta

import locked
import texts

HERE = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(HERE, "case22.db")
R = random.Random(22112025)      # nights, buses and cards
S = random.Random(17112025)      # trails and missing persons
T = random.Random(27092025)      # vehicles and receipts
C = random.Random(24102025)      # calls
U = random.Random(25122025)      # what each system spoiled

START, END = date(2024, 5, 1), date(2025, 10, 31)
NIGHTS = [START + timedelta(days=n) for n in range((END - START).days + 1)]
MIN = timedelta(minutes=1)
MILE = 1.609344

with open(os.path.join(HERE, "base_map.json"), encoding="utf-8") as file:
    MAP = json.load(file)


def km(a, b):
    """Approximate distance in kilometers between two points (latitude, longitude)."""
    dy = (b[0] - a[0]) * 110.95
    dx = (b[1] - a[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def at(day, h, m=0):
    """Time of a night: 25:30 means 1:30 the next morning."""
    return datetime(day.year, day.month, day.day) + timedelta(hours=h, minutes=m)


def stamp(t):
    return t.strftime("%Y-%m-%d %H:%M")


# -------------------------------------------------------------- the lines ----
# (name of the stop, latitude, longitude, km from the start of the line)
LINES = {
    "2": [("Hamilton Ave / Wert St", 35.07707, -85.30751, 0.0),
          ("Hamilton Ave / Dallas Rd", 35.07187, -85.30793, 0.6),
          ("N Market St / E Bell Ave", 35.06830, -85.30896, 1.0),
          ("Market St / Frazier Ave", 35.06266, -85.30853, 1.6),
          ("Market St / E 1st St", 35.05570, -85.30973, 2.5),
          ("Market St / E 5th St", 35.05094, -85.30957, 3.2),
          ("Market St / E Martin Luther King Blvd", 35.04576, -85.30941, 3.8),
          ("Market St / Cowart St", 35.04073, -85.30817, 4.4)],
    "4": [("E 4th St / Cherry St", 35.05242, -85.30860, 0.0),
          ("Market St / E 7th St", 35.04838, -85.30949, 0.6),
          ("Market St / E 11th St", 35.04395, -85.30935, 1.1),
          ("Market St / King St", 35.03954, -85.30754, 1.6),
          ("E Main St / Mitchell Ave", 35.03561, -85.30591, 2.2),
          ("E Main St / Adams St", 35.03377, -85.30110, 2.7),
          ("E Main St / Fagan St", 35.03143, -85.29494, 3.3),
          ("E Main St / S Holtzclaw Ave", 35.02897, -85.28816, 4.0),
          ("E Main St / S Hickory St", 35.02706, -85.28284, 4.6),
          ("S Kelley St / E 17th St", 35.02284, -85.27706, 5.4),
          ("4th Ave / S Kelley St", 35.01793, -85.27969, 6.0),
          ("4th Ave / E 26th St", 35.01363, -85.28200, 6.6),
          ("Dodds Ave / E 29th St", 35.00797, -85.27776, 7.6),
          ("Dodds Ave / E 33rd St", 35.00344, -85.28023, 8.2),
          ("Dodds Ave / E 38th St", 34.99819, -85.28278, 8.8),
          ("Dodds Ave / E 42nd St", 34.99413, -85.28498, 9.3),
          ("E 45th St / 12th Ave", 34.99024, -85.28576, 9.8)],
    "6": [("Daisy St / Curtis St", 35.06681, -85.25480, 0.0),
          ("Dodson Ave / Cheek St", 35.06325, -85.25504, 0.51),
          ("Dodson Ave / Sherman St", 35.05848, -85.25763, 1.09),
          ("Ocoee St / Bradt St", 35.05626, -85.26128, 1.65),
          ("Roanoke Ave / Wilson St", 35.05213, -85.26479, 2.30),
          ("N Orchard Knob Ave / Milne St", 35.04842, -85.26800, 2.83),
          ("N Hawthorne St / Citico Ave", 35.04638, -85.27074, 3.27),
          ("N Orchard Knob Ave / Blackford St", 35.04255, -85.27116, 3.81),
          ("E 3rd St / N Holly St", 35.04259, -85.27658, 4.47),
          ("E 3rd St / N Holtzclaw Ave", 35.04381, -85.27991, 4.80),
          ("E 3rd St / Oneal St", 35.04640, -85.28687, 5.50),
          ("E 3rd St / Hampton St", 35.04829, -85.29189, 6.00),
          ("E 3rd St / Siskin Dr", 35.05023, -85.29613, 6.45),
          ("E 4th St / Lindsay St", 35.05192, -85.30311, 7.19),
          ("E 4th St / Cherry St", 35.05242, -85.30860, 7.70),
          ("Market St / E 6th St", 35.04968, -85.30956, 8.31),
          ("Market St / E 10th St", 35.04485, -85.30939, 8.85),
          ("Broad St / W 12th St", 35.04180, -85.30974, 9.27),
          ("Broad St / W Main St", 35.03760, -85.31124, 9.98),
          ("Broad St / W 20th St", 35.03342, -85.31354, 10.49),
          ("Broad St / W 25th St", 35.02850, -85.31625, 11.08),
          ("Broad St / W 27th St", 35.02578, -85.31776, 11.42)],
    "9": [("Broad St / W 27th St", 35.02578, -85.31776, 0.0),
          ("Broad St / W 31st St", 35.02095, -85.32043, 0.59),
          ("Broad St / Glenview Ave", 35.01699, -85.32259, 1.07),
          ("Tennessee Ave / W 37th St", 35.01280, -85.32597, 1.65),
          ("Tennessee Ave / St Elmo Ave", 35.00968, -85.32798, 2.22),
          ("St Elmo Ave / W 42nd St", 35.00478, -85.32885, 2.83),
          ("St Elmo Ave / W 45th St", 35.00031, -85.32931, 3.33),
          ("Old Wauhatchie Pike / Acheson St", 35.01585, -85.33378, 6.26),
          ("Cummings Hwy / S Scenic Hwy", 35.02074, -85.33873, 7.10),
          ("Cummings Hwy / Ani Ln", 35.02342, -85.34547, 7.90),
          ("Cummings Hwy / Old Wauhatchie Pike", 35.02083, -85.35331, 8.80),
          ("Cummings Hwy / Drew St", 35.02067, -85.36373, 9.80),
          ("Cummings Hwy / Moss Ave", 35.01966, -85.36975, 10.35)],
    "11": [("E 4th St / Cherry St", 35.05242, -85.30860, 0.0),
           ("E 4th St / Lindsay St", 35.05192, -85.30311, 0.5),
           ("E 4th St / E 3rd St", 35.05069, -85.29753, 1.0),
           ("E 4th St / Palmetto St", 35.04782, -85.29362, 1.6),
           ("McCallie Ave / Magnolia St", 35.04348, -85.29504, 2.2),
           ("McCallie Ave / Oneal St", 35.04143, -85.28962, 2.7),
           ("McCallie Ave / Spruce St", 35.03943, -85.28419, 3.2),
           ("McCallie Ave / N Holly St", 35.03744, -85.27885, 3.8),
           ("McCallie Ave / N Beech St", 35.03537, -85.27322, 4.4),
           ("McCallie Ave / S Lyerly St", 35.03374, -85.26884, 4.8),
           ("Brainerd Rd / N Seminole Dr", 35.02766, -85.25488, 6.4),
           ("Brainerd Rd / Tunnel Blvd", 35.02572, -85.24881, 7.0),
           ("Brainerd Rd / N Germantown Rd", 35.02416, -85.24647, 7.3),
           ("Brainerd Rd / Talley Rd", 35.02184, -85.24155, 7.8)],
}
# line -> minutes after 22:00 when the last three trips leave, and duration in minutes
TIMETABLE = {"2": ((10, 40, 70), 18), "4": ((15, 45, 75), 36), "6": ((-10, 20, 50), 41),
             "9": ((36, 66, 96), 34), "11": ((5, 35, 65), 30)}

STOP = (35.02578, -85.31776)      # where line 6 ends and line 9 begins

CODE = {}                        # name of the stop -> code, the same for every line
for listed in LINES.values():
    for name, *_ in listed:
        CODE.setdefault(name, f"P{len(CODE) + 1:02d}")

# ------------------------------------------------- the nights of the case ----
CASE_NIGHT = {"V1": date(2024, 8, 14), "V3": date(2025, 2, 21), "V4": date(2025, 5, 15), "V5": date(2025, 8, 19)}
DELAY = {CASE_NIGHT["V1"]: 9, CASE_NIGHT["V3"]: 8, CASE_NIGHT["V4"]: 11, CASE_NIGHT["V5"]: 7}

# (case, name, age, occupation, official date of disappearance, found on, latitude, longitude, cause)
VICTIMS = [
    ("V1", "Marcus Tillery", 34, "hospital laundry worker", "2024-08-14", "2024-08-23", 35.00493, -85.33910, "undetermined"),
    ("V2", "Carol Ann Whitfield", 58, "retired teacher", "2024-11-03", "2024-11-05", 35.00610, -85.34900, "trauma"),
    ("V3", "Hannah Boyd", 27, "waitress", "2025-02-21", "2025-03-09", 35.01972, -85.33735, "asphyxia"),
    ("V4", "Denise Okafor", 41, "call center agent", "2025-05-15", "2025-05-24", 35.01587, -85.34449, "undetermined"),
    ("V5", "Peter Lindqvist", 52, "hotel receptionist", "2025-08-20", "2025-08-30", 34.99530, -85.33713, "trauma"),
    ("V6", "Dennis Rourke", 47, "hardware store owner", "2025-09-27", "2025-10-02", 35.00633, -85.33207, "asphyxia"),
]
ADDRESS = {"V1": (35.00052, -85.32862), "V2": (35.00735, -85.32655), "V3": (35.00503, -85.32765),
           "V4": (35.02012, -85.36925), "V5": (35.02395, -85.34660), "V6": (35.01910, -85.25610)}

REPORTS = [date(2024, 10, 31), date(2024, 11, 27), date(2025, 3, 9), date(2025, 4, 20), date(2025, 7, 3)]
GOOD_RIDE = date(2025, 6, 12)
NEVER_MISSED = {date(2025, 2, 9), date(2024, 11, 3), date(2025, 8, 20), date(2025, 9, 27), date(2025, 8, 5), date(2025, 8, 12)}
VACATION = (date(2025, 7, 14), date(2025, 7, 27))
SWAPS = {date(2025, 8, 5), date(2025, 8, 12), date(2025, 8, 19)}
SUPER_BOWL = date(2025, 2, 9)      # the night one of the reports mentions, and when nothing happened


def missed_nights():
    """43 nights when the last 6 arrives after the last 9 has already left."""
    fixed = set(CASE_NIGHT.values()) | set(REPORTS) | {GOOD_RIDE}
    free = [n for n in NIGHTS if n not in fixed and n not in NEVER_MISSED]
    while True:
        missed = fixed | set(R.sample(free, 43 - len(fixed)))
        by_month = {}
        for n in missed:
            by_month[n.year, n.month] = by_month.get((n.year, n.month), 0) + 1
        if len(by_month) == 18 and max(by_month.values()) <= 4:
            return missed


MISSED = missed_nights()


def build_trips():
    """Delay of each trip (line, night, trip number) and the table of the last ones."""
    delay, last = {}, []
    for n in NIGHTS:
        for line, (departures, lasts) in TIMETABLE.items():
            for v, s in enumerate(departures):
                out = 0 if R.random() < 0.7 else 1
                late = min(4, max(-1, round(R.gauss(1.2, 1.3))))
                if v == 2 and line == "6" and n in MISSED:
                    late = DELAY.get(n) or R.choice([7, 7, 8, 8, 9, 9, 10, 11, 12, 13, 15, 18])
                elif v == 2 and line != "6" and R.random() < 0.06:
                    late = R.randint(5, 14)
                delay[line, n, v] = (out, max(late, out - 1))
            out, late = delay[line, n, 2]
            scheduled = at(n, 22, departures[2])
            last.append((n.isoformat(), line,
                         scheduled.strftime("%H:%M"), (scheduled + out * MIN).strftime("%H:%M"),
                         (scheduled + lasts * MIN).strftime("%H:%M"),
                         (scheduled + (lasts + late) * MIN).strftime("%H:%M")))
    return delay, last


def passes(delay, line, n, v, stop):
    """Time when trip v of the line goes by a stop."""
    departures, lasts = TIMETABLE[line]
    out, late = delay[line, n, v]
    fraction = LINES[line][stop][3] / LINES[line][-1][3]
    return at(n, 22, departures[v]) + round(out * (1 - fraction) + (lasts + late) * fraction) * MIN


# ------------------------------------------------------------------ cards ----
def build_cards(delay):
    used, cards, taps = set(), [], []

    def number(ending=None):
        while True:
            c = f"{R.randint(1000, 9899)}-{ending or f'{R.randint(0, 9999):04d}'}"
            if c not in used and (ending or c[5:] not in ("0619", "0707")):
                used.add(c)
                return c

    def create(kind="regular", issuer="machine", day=None, ending=None):
        c = number(ending)
        while day is None or (day == date(2024, 10, 1) and ending is None and kind == "regular" and c not in three):
            day = date(2022, 1, 1) + timedelta(days=R.randint(0, 1250))
        cards.append((c, kind, issuer, day.isoformat()))
        return c

    three = set()

    def tap(c, line, n, v, stop):
        t = passes(delay, line, n, v, stop)
        if stop == 0:
            t -= R.choice([0, 0, 1, 1, 2, 3]) * MIN
        taps.append((c, t, line, CODE[LINES[line][stop][0]]))

    def transfer(c, stop, days, chance, start=START, end=END, v=2, skips=0.03):
        """Takes the 6, and at the end of the line takes the 9, if it is still there."""
        for n in NIGHTS:
            if not start <= n <= end or n.weekday() not in days or R.random() > chance:
                if n not in (CASE_NIGHT.get(owner.get(c)), extra.get(c)):
                    continue
            if v == 2 and n in CASE_NIGHT.values() and n != CASE_NIGHT.get(owner.get(c)):
                if c in owner or company_kept.get(n, 0) == 2:     # on those nights, few people were stranded
                    continue
                company_kept[n] = company_kept.get(n, 0) + 1
            tap(c, "6", n, v, stop)
            if v == 2 and n in MISSED:
                continue
            if n in (CASE_NIGHT.get(owner.get(c)), extra.get(c)) or R.random() > skips:
                tap(c, "9", n, v, 0)

    owner, extra, company_kept = {}, {}, {}
    weekdays, every_day = {0, 1, 2, 3, 4}, set(range(7))

    # the four people, each with their own routine
    marcus = create(ending="0619", day=date(2023, 6, 27))
    owner[marcus] = "V1"
    transfer(marcus, 11, {6, 0, 1, 2, 3}, 0.93, end=CASE_NIGHT["V1"], skips=0.0)
    hannah = number()
    cards.append((hannah, "regular", "machine", "2024-10-01"))
    owner[hannah] = "V3"
    transfer(hannah, 8, {2, 3, 4, 5, 6}, 0.93, start=date(2024, 10, 2), end=CASE_NIGHT["V3"], skips=0.0)
    denise = create(ending="0707", day=date(2022, 7, 7))
    owner[denise] = "V4"
    transfer(denise, 2, weekdays, 0.93, end=CASE_NIGHT["V4"], skips=0.0)
    peter = create(kind="company", issuer="Hotel Marlow", day=date(2024, 1, 8))
    owner[peter] = "V5"
    transfer(peter, 14, weekdays, 0.93, end=CASE_NIGHT["V5"], skips=0.0)

    # people who have nothing to do with it: same endings, same day of purchase, same hotel
    others = []
    others.append((create(ending="0619", day=date(2024, 2, 3)), "4", 7, 1, {1, 3, 5}, 0.6))
    others.append((create(ending="0707", day=date(2023, 11, 20)), "11", 4, 0, weekdays, 0.5))
    for line, stop in (("11", 0), ("2", 3)):
        c = number()
        cards.append((c, "regular", "machine", "2024-10-01"))
        others.append((c, line, stop, 1, weekdays, 0.45))
    for line, stop, v in (("4", 0, 2), ("4", 0, 1), ("11", 0, 2), ("2", 5, 2), ("6", 14, 1)):
        others.append((create(kind="company", issuer="Hotel Marlow", day=date(2024, 1, 8)), line, stop, v, weekdays, 0.55))
    for c, line, stop, v, days, chance in others:
        for n in NIGHTS:
            issued = next(x[3] for x in cards if x[0] == c)
            if n.isoformat() >= issued and n.weekday() in days and R.random() < chance:
                tap(c, line, n, v, stop)

    # passengers who also change from the 6 to the 9
    jerome = create()
    extra[jerome] = date(2025, 4, 20)
    transfer(jerome, 6, {5, 6}, 0.5, end=date(2025, 4, 26))
    for stop, days, chance in ((3, weekdays, 0.4), (9, every_day, 0.35), (11, weekdays, 0.45), (15, {3, 4, 5, 6}, 0.5),
                               (16, weekdays, 0.4), (18, every_day, 0.3), (5, weekdays, 0.3)):
        transfer(create(), stop, days, chance)
    for stop, v in ((1, 1), (4, 1), (7, 0), (10, 1), (12, 0), (14, 1), (16, 0), (17, 1), (13, 1)):
        transfer(create(), stop, weekdays, 0.35, v=v)
    for day, stop in ((date(2024, 10, 31), 13), (date(2024, 11, 27), 9), (date(2025, 3, 9), 6),
                      (date(2025, 6, 12), 16), (date(2025, 7, 3), 10), (date(2025, 5, 15), 7)):       # the reports
        c = create()
        extra[c] = day
        transfer(c, stop, every_day, 0.07)

    # people who start their trip at the stop on Broad at 27th
    june = create(kind="senior", day=date(2022, 3, 14))
    for n in NIGHTS:
        if n.weekday() == 6 or R.random() > 0.88:
            continue
        borrowed = date(2025, 3, 1) <= n <= date(2025, 3, 28)
        tap(hannah if borrowed else june, "9", n, 2, 0)
    for v, chance in ((0, 0.45), (0, 0.4), (1, 0.45), (1, 0.4), (1, 0.35), (2, 0.35), (2, 0.3)):
        c = create()
        for n in NIGHTS:
            if n.weekday() < 5 and R.random() < chance:
                tap(c, "9", n, v, 0)

    # people who leave downtown late
    for line, v, chance in (("4", 0, 0.5), ("4", 1, 0.55), ("4", 2, 0.45), ("11", 0, 0.5), ("11", 1, 0.55),
                            ("11", 2, 0.5), ("4", 2, 0.35), ("11", 2, 0.35)):
        c = create()
        for n in NIGHTS:
            if n.weekday() < 6 and R.random() < chance:
                tap(c, line, n, v, 0)

    # the rest of the city
    weights = {"2": 5, "4": 7, "6": 6, "9": 2, "11": 7}
    for _ in range(46):
        line = R.choices(list(weights), list(weights.values()))[0]
        stop = 0 if R.random() < 0.35 else R.randrange(0, len(LINES[line]) - 2)
        if line in ("6", "9"):
            stop = R.randrange(1, len(LINES[line]) - 3)
        days = R.choice([weekdays, weekdays, {3, 4, 5, 6}, every_day])
        c, v, chance = create(R.choice(["regular"] * 6 + ["student", "senior"])), R.randrange(3), R.uniform(0.25, 0.6)
        since = START if R.random() < 0.7 else START + timedelta(days=R.randint(30, 400))
        until = END if R.random() < 0.7 else since + timedelta(days=R.randint(60, 400))
        for n in NIGHTS:
            if since <= n <= until and n.weekday() in days and R.random() < chance:
                tap(c, line, n, v, stop)
    for _ in range(620):
        c = create(R.choice(["regular"] * 5 + ["student"]))
        for n in R.sample(NIGHTS, R.choice([1, 1, 2, 2, 3, 4, 6])):
            line = R.choices(list(weights), list(weights.values()))[0]
            tap(c, line, n, R.randrange(3), R.randrange(0, len(LINES[line]) - 2))

    # nobody taps a card before it exists
    first = {}
    for c, t, *_ in taps:
        first[c] = min(first.get(c, t), t)
    for i, (c, kind, issuer, day) in enumerate(cards):
        if c in first and day > first[c].date().isoformat():
            earlier = first[c].date() - timedelta(days=R.randint(5, 700))
            if earlier == date(2024, 10, 1):
                earlier -= timedelta(days=1)
            cards[i] = (c, kind, issuer, earlier.isoformat())
    owners = {"V1": marcus, "V3": hannah, "V4": denise, "V5": peter, "june": june, "jerome": jerome}
    return sorted(cards), sorted(taps, key=lambda x: (x[1], x[0])), owners


# ------------------------------------------------ what each system spoiled ----
PETERS_NEW_CARD = date(2025, 3, 12)             # the hotel gave him another card
LINE_6_CLOCK = (datetime(2024, 11, 3, 2), datetime(2025, 3, 9, 2))      # the machines on line 6 didn't go back an hour
TWO_DIGITS = datetime(2025, 7, 1)               # the new system writes "06" instead of "6"


def night_of(t):
    return (t - timedelta(hours=6)).date()


def changers(taps):
    """For each night, who took the last 6 and who also took the 9, among the people with that habit."""
    six, nine = {}, {}
    sequence = {CODE[p[0]]: i for i, p in enumerate(LINES["6"])}
    for c, t, line, stop in taps:
        n = night_of(t)
        if line == "6" and t >= at(n, 22, 35) + 2 * sequence[stop] * MIN:      # the last trip, and not the one before
            six.setdefault(n, set()).add(c)
        if line == "9" and stop == CODE[LINES["9"][0][0]]:
            nine.setdefault(n, set()).add(c)
    times = {}
    for n, who in six.items():
        for c in who & nine.get(n, set()):
            times[c] = times.get(c, 0) + 1
    regulars = {c for c, k in times.items() if k >= 8}
    return {n: (six.get(n, set()) & regulars, six.get(n, set()) & nine.get(n, set()) & regulars) for n in NIGHTS}


def erase_arrivals(last, taps):
    """Nights when nobody wrote down the arrival. On line 6, the cards still tell what happened."""
    who = changers(taps)
    missed = [n for n in sorted(MISSED) if n not in CASE_NIGHT.values() and n not in REPORTS and n != GOOD_RIDE
              and len(who[n][0]) >= 3 and not who[n][1]]
    ordinary = [n for n in NIGHTS if n not in MISSED and n not in NEVER_MISSED and len(who[n][1]) >= 2]
    blank = {("6", n) for n in [CASE_NIGHT["V1"], U.choice(missed), *U.sample(ordinary, 10)]}
    for line in ("2", "4", "9", "11"):
        blank |= {(line, n) for n in U.sample([n for n in NIGHTS if n not in CASE_NIGHT.values()], U.randint(5, 9))}
    return [(*u[:5], None if (u[1], date.fromisoformat(u[0])) in blank else u[5]) for u in last]


def spoil_cards(cards, taps, owners):
    """Cards replaced along the way, a clock running fast, a new line code and repeated rows."""
    cards, taps = list(cards), list(taps)
    used = {c[0] for c in cards}
    data = {c[0]: c for c in cards}

    def replace(old, last_night, issued):
        """The old card stops on `last_night`; the new one, with the same routine, starts on `issued`."""
        new = old
        while new in used or new[5:] in ("0619", "0707"):
            new = f"{U.randint(1000, 9899)}-{U.randint(0, 9999):04d}"
        used.add(new)
        cards.append((new, data[old][1], data[old][2], issued.isoformat()))
        taps[:] = [(new if c == old and night_of(t) >= issued else c, t, line, p) for c, t, line, p in taps
                   if not (c == old and last_night < night_of(t) < issued)]
        return new

    owners = dict(owners)
    owners["V5 old"] = owners["V5"]
    owners["V5"] = replace(owners["V5"], PETERS_NEW_CARD - timedelta(days=1), PETERS_NEW_CARD)

    # living passengers who lost their card right after a night with a missed connection
    who, replaced = changers(taps), []
    middle = [n for n in sorted(MISSED) if date(2024, 8, 1) < n < date(2025, 9, 1) and n not in CASE_NIGHT.values()]
    U.shuffle(middle)
    for n in middle:
        free = sorted(c for c in who[n][0] if c not in owners.values() and c not in [t[0] for t in replaced]
                      and all(sum(1 for x, t, *_ in taps if x == c and (t < at(n, 0)) == before) >= 40
                              for before in (True, False)))
        if free and len(replaced) < 4:
            c = U.choice(free)
            replaced.append((c, replace(c, n, n + timedelta(days=U.randint(2, 6))), n))
    # and others, on any night
    times = {}
    for c, *_ in taps:
        times[c] = times.get(c, 0) + 1
    others = sorted(c for c, k in times.items() if k >= 90 and c not in owners.values()
                    and c not in {x for t in replaced for x in t[:2]} and data.get(c, ("", "", ""))[2] == "machine")
    for c in U.sample(others, 7):
        n = U.choice([n for n in NIGHTS if date(2024, 9, 1) < n < date(2025, 8, 15) and n not in MISSED])
        replace(c, n, n + timedelta(days=U.randint(2, 9)))

    rows = []
    for c, t, line, p in taps:
        if line == "6" and LINE_6_CLOCK[0] <= t < LINE_6_CLOCK[1]:
            t += 60 * MIN
        rows.append((c, t, line if t < TWO_DIGITS else line.zfill(2), p))
        if U.random() < 0.015:
            rows.append(rows[-1])
    return sorted(cards), sorted(rows, key=lambda x: (x[1], x[0])), owners, replaced


# ------------------------------------------------------------- on the map -----
def pieces(categories):
    """Stretches of street with the cumulative length, to draw points on them."""
    stretches, running, cumulative = [], 0.0, []
    for category, line in MAP["roads"]:
        weight = categories.get(category, 0)
        for a, b in zip(line, line[1:]):
            middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            p = weight * km(a, b) * activity(middle)
            if p > 0:
                running += p
                stretches.append((a, b))
                cumulative.append(running)
    return stretches, cumulative


NEIGHBORHOODS = [(35.0480, -85.3085, 1.0, 5.0), (35.0360, -85.3060, 0.9, 3.0), (35.0650, -85.3060, 1.1, 1.6),
                 (35.0360, -85.2800, 1.5, 2.2), (35.0050, -85.3270, 1.0, 2.4), (35.0060, -85.3110, 1.0, 2.6),
                 (35.0260, -85.3160, 0.6, 3.0), (35.0100, -85.2800, 1.6, 1.8), (35.0240, -85.2480, 1.2, 1.7),
                 (35.0600, -85.2580, 1.4, 1.8), (35.0190, -85.3660, 1.1, 2.0), (35.0230, -85.3450, 0.7, 1.6)]


def activity(p):
    """How often people call the police in each corner. On the mountain and out of town, almost never."""
    if not (34.9860 < p[0] < 35.0790 and -85.3840 < p[1] < -85.2360):
        return 0.0
    mountain = p[1] < -85.3325 and p[0] < 35.0185
    total = 0.25 + sum(f * math.exp(-(km(p, (la, lo)) / radius) ** 2) for la, lo, radius, f in NEIGHBORHOODS)
    return total * (0.08 if mountain else 1.0)


def in_the_void(p):
    """The area of the private security: the yard and both sides of Broad."""
    yard = 35.0222 <= p[0] <= 35.0291 and -85.3200 <= p[1] <= -85.3112
    return yard or km(p, STOP) < 0.52


def draw_point(stretches, cumulative, spread, luck):
    while True:
        a, b = stretches[bisect.bisect(cumulative, luck.random() * cumulative[-1])]
        f = luck.random()
        lat, lon = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        p = (round(lat + luck.gauss(0, spread) / 110950, 5), round(lon + luck.gauss(0, spread) / 91150, 5))
        if 34.9860 < p[0] < 35.0790 and -85.3840 < p[1] < -85.2360:
            return p


TYPES = {"noise": 20, "traffic accident": 14, "theft": 15, "suspicious person": 12, "alarm going off": 11,
         "fight": 7, "abandoned vehicle": 6, "loose animal": 5, "power outage": 4, "vandalism": 6}


def at_night(t):
    """The hours when only the private security is in the yard."""
    return t.hour < 6 or (t.hour, t.minute) >= (21, 30)


LANDMARKS = [(la, lo) for *_, la, lo in texts.PLACES] + [(p[1], p[2]) for listed in LINES.values() for p in listed]


def on_the_edge(p):
    """At 500 meters from a place, nobody stands right on the line: the count can't depend on the formula."""
    return any(abs(km(p, m) - 0.5) < 0.004 for m in LANDMARKS)


def build_calls():
    """By day, people call from everywhere. At night, around the yard, nobody calls the police."""
    stretches, cumulative = pieces({"street": 1.0, "wide street": 1.6, "avenue": 2.3})
    rows, avoided = [], 0
    while len(rows) < 2400:
        p = draw_point(stretches, cumulative, 12, C)
        t = at(C.choice(NIGHTS), C.choices(range(24), [5, 4, 3, 2, 1, 1, 2, 3, 4, 4, 4, 5, 5, 5, 5, 6, 7, 7, 7, 7, 8, 9, 9, 8])[0],
               C.randrange(60))
        avoided += at_night(t) and in_the_void(p)
        # at night, around the yard, the calls thin out little by little: nobody patrols with a compass
        while on_the_edge(p) or at_night(t) and (in_the_void(p) or C.random() > (km(p, STOP) - 0.52) / 0.38):
            p = draw_point(stretches, cumulative, 12, C)
        rows.append((t, C.choices(list(TYPES), list(TYPES.values()))[0], *p))
    rows.sort()
    return [(f"C{i:04d}", stamp(t), kind, la, lo) for i, (t, kind, la, lo) in enumerate(rows, 1)], avoided


OBJECTS = ["cap", "water bottle", "glove", "sunglasses", "key", "trekking pole", "cell phone",
           "dog collar", "toy", "scarf", "wallet", "backpack", "earphones", "child's cap",
           "umbrella", "sunscreen", "coat", "flashlight", "sports watch", "lunch box"]


def build_finds(house):
    """Objects lost on the trails. Whoever walks more finds more, and whoever walks every day finds a lot."""
    points = []
    for _, line in MAP["trails"]:
        for a, b in zip(line, line[1:]):
            middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if -85.360 < middle[1] < -85.3265 and 34.9905 < middle[0] < 35.0225:
                weight = 1.0 if km(middle, house) < 1.7 else 0.45
            elif 35.064 < middle[0] < 35.079 and -85.316 < middle[1] < -85.305:
                weight = 0.55
            else:
                continue
            points.append((a, b, weight * km(a, b)))
    cumulative, running = [], 0.0
    for *_, p in points:
        running += p
        cumulative.append(running)
    rows = []
    while len(rows) < 240:
        a, b, _ = points[bisect.bisect(cumulative, S.random() * running)]
        f = S.random()
        p = (round(a[0] + (b[0] - a[0]) * f, 5), round(a[1] + (b[1] - a[1]) * f, 5))
        n = S.choice(NIGHTS)
        near = km(p, house) < 1.7
        by_walter = near and sum(x[4] == "Walter Boone" for x in rows) < 36 and S.random() < 0.24
        if by_walter:
            t, who = at(n, 6, S.randint(5, 85)), "Walter Boone"
        else:
            t = at(n, S.randint(8, 18), S.randrange(60))
            who = S.choices(["park staff", "visitor"], [3, 2])[0]
        if any(x[2:4] == p for x in rows):
            p = (round(p[0] + 0.00012, 5), p[1])
        rows.append((t, S.choice(OBJECTS), *p, who))
    rows.sort()
    return [(f"F{i:03d}", stamp(t), o, la, lo, q) for i, (t, o, la, lo, q) in enumerate(rows, 1)]


FIRST_NAMES = ["Alan", "Bonnie", "Carl", "Dora", "Eddie", "Faye", "Gus", "Hazel", "Ian", "Joyce", "Kurt", "Lila", "Miles",
               "Nina", "Oscar", "Pearl", "Quincy", "Rhonda", "Seth", "Trudy", "Vince", "Wanda", "Yusuf", "Zoe", "Amir",
               "Celia", "Dwight", "Elena", "Felix", "Greta"]
LAST_NAMES = ["Abbott", "Barlow", "Conner", "Dalton", "Easley", "Farrow", "Gibbs", "Lassiter", "Ivey", "Jarvis",
              "Keller", "Lowry", "Mercer", "Nolan", "Osborne", "Pickett", "Quill", "Ramos", "Sutter", "Thorne",
              "Upton", "Vaughn", "Weller", "Yates", "Zimmer", "Ashby", "Bristow", "Cortez", "Draper", "Ellison"]
OUTCOMES = [("came back on their own", 27), ("was with relatives", 15), ("was in a hospital", 9),
            ("located in another neighborhood", 9)]


def build_missing():
    stretches, cumulative = pieces({"street": 1.0, "wide street": 0.6})
    rows, outcomes = [], [d for d, n in OUTCOMES for _ in range(n)]
    S.shuffle(outcomes)
    last_names, first_names = LAST_NAMES * 2, FIRST_NAMES * 2
    S.shuffle(last_names)
    S.shuffle(first_names)
    for i in range(1, len(outcomes)):          # two people can't have the same first and last name
        if (first_names[i], last_names[i]) in zip(first_names[:i], last_names[:i]):
            last_names[i], last_names[i - 1] = last_names[i - 1], last_names[i]
    for i, end in enumerate(outcomes):
        home, found = (draw_point(stretches, cumulative, 15, S) for _ in range(2))
        n = S.choice(NIGHTS[:-20])
        if end == "was in a hospital":
            found = (35.04865, -85.29165)
        rows.append((n, f"{first_names[i]} {last_names[i]}", S.randint(16, 81), *home, end,
                     (n + timedelta(days=S.choice([1, 1, 2, 2, 3, 4, 6, 9]))).isoformat(),
                     *(home if end == "came back on their own" else found)))
    recorded = {"V1": date(2024, 8, 15), "V2": date(2024, 11, 3), "V3": date(2025, 2, 22),
                "V4": date(2025, 5, 16), "V5": date(2025, 8, 20), "V6": date(2025, 9, 28)}
    for case_id, name, age, _, _, found, la, lo, _ in VICTIMS:
        rows.append((recorded[case_id], name, age, *ADDRESS[case_id], "found dead", found, la, lo))
    rows.sort(key=lambda x: (x[0], x[1]))
    return [(f"M{i:02d}", l[0].isoformat(), *l[1:]) for i, l in enumerate(rows, 1)]


# ----------------------------------------------------------------- sunset -----
def sunset(day):
    """Time of the sunset in Chattanooga, on the local clock, give or take a few minutes."""
    n = day.timetuple().tm_yday
    decl = math.radians(-23.44) * math.cos(2 * math.pi * (n + 10) / 365.24)
    b = 2 * math.pi * (n - 81) / 364
    equation = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    lat = math.radians(35.03)
    ang = math.degrees(math.acos((math.sin(math.radians(-0.833)) - math.sin(lat) * math.sin(decl))
                                 / (math.cos(lat) * math.cos(decl))))
    utc = 12 + ang / 15 + 85.31 / 15 - equation / 60
    summer = (date(2024, 3, 10) <= day < date(2024, 11, 3)) or (date(2025, 3, 9) <= day < date(2025, 11, 2))
    return at(day, 0) + timedelta(minutes=round((utc - (4 if summer else 5)) * 60))


# --------------------------------------------------------------- vehicles -----
# kilometers by road, one way, measured on the OpenStreetMap network from Broad at 27th
STREET_KM = {"V1": 5.68, "V3": 2.81, "V4": 5.32, "V5": 4.05}
KIMBALL_OUT, KIMBALL_BACK = 25.5, 27.3        # miles: from the mountainside to Kimball, and from Kimball to the yard
DETOUR = {"V1": 1.0, "V3": 0.7, "V4": 1.3, "V5": 0.8}      # nobody takes the shortest way on the map
HOMES_KM = [2.6, 3.3, 3.6, 4.4, 5.2, 6.1]      # rides that ended well
# the nights of the people who called the tip line: he went out, offered a ride and came back to the yard
APPROACHES = {date(2024, 10, 31): (51, 8, 0.4), date(2024, 11, 27): (47, 7, 0.7), date(2025, 3, 9): (48, 6, 0.4),
              date(2025, 4, 20): (47, 12, 0.9)}      # minute of departure, duration, miles
KAYLA = date(2025, 7, 3)                       # the one who stopped for her was the tow truck
# the tow truck on the nights that matter: the times of its other trips, and the trip near midnight (minute, duration, miles)
TOW_TRUCK = {CASE_NIGHT["V1"]: ((18, 25), (20, 40), (26, 10)), CASE_NIGHT["V3"]: ((18, 7), (20, 52), (24, 50)),
             CASE_NIGHT["V4"]: ((17, 58), (20, 31), (25, 48)), CASE_NIGHT["V5"]: ((18, 41), (21, 3), (26, 27)),
             KAYLA: ((18, 12), (20, 25), (25, 20)), SUPER_BOWL: ((19, 2), (25, 35))}
NEAR_MIDNIGHT = {CASE_NIGHT["V1"]: (46, 55, 11.8), CASE_NIGHT["V3"]: (51, 38, 9.4), CASE_NIGHT["V4"]: (48, 64, 14.6),
                 CASE_NIGHT["V5"]: (44, 32, 5.0), KAYLA: (37, 49, 8.7), SUPER_BOWL: (45, 41, 9.9)}
IN_THE_GARAGE = {date(2024, 11, 27), date(2025, 4, 20), GOOD_RIDE}      # on these it couldn't be the tow truck
PIN = {"N. Hargrove": "4471", "O. Grady": "2068", "B. Kemp": "3950"}
# the badge number goes at the top of the sheet, and each person writes it their own way
SIGNS = {"N. Hargrove": ["117", "0117", "HY-117"], "O. Grady": ["204", "0204", "HY-204"], "B. Kemp": ["231", "0231", "HY-231"]}
COVERED = {"HY-2", "SB-1", "RL-3"}             # three companies covered the name of whoever drove
# (miles, minutes) of an ordinary patrol: each guard has their own way of going around the yard
PATROL = {"O. Grady": ((1.2, 1.5), (17, 21)), "N. Hargrove": ((1.4, 1.8), (20, 26)), "B. Kemp": ((1.3, 1.6), (18, 24))}


def on_schedule(n):
    if n.weekday() < 2:
        return "O. Grady"
    if VACATION[0] <= n <= VACATION[1]:
        return "B. Kemp"
    return "N. Hargrove"


def swap_neighbors(value):
    """Whoever copies the number off the dashboard sometimes swaps two digits. It only counts if the number grows."""
    d = list(f"{value:.1f}")
    pairs = [i for i in range(len(d) - 5, len(d) - 3) if d[i] < d[i + 1]]
    if not pairs:
        return None
    i = T.choice(pairs)
    d[i], d[i + 1] = d[i + 1], d[i]
    return float("".join(d))


def build_vehicles():
    """One row per trip somebody wrote down. The others don't become a row, but the odometer runs just the same."""
    trips, slips = {e[3]: [] for e in texts.COMPANIES}, []

    by_neal = sorted(n for n in MISSED if on_schedule(n) == "N. Hargrove" and n < date(2025, 9, 1)
                     and n not in CASE_NIGHT.values() and n not in REPORTS and n != GOOD_RIDE)
    by_otis = sorted(n for n in MISSED if on_schedule(n) == "O. Grady" and n not in CASE_NIGHT.values())
    rides = dict(zip(sorted(T.sample(by_neal, 6)), T.sample(HOMES_KM, 6)))
    not_noted = set(T.sample(sorted(rides), 3)) | {GOOD_RIDE} | {date(2024, 11, 27), date(2025, 3, 9)}
    rides[GOOD_RIDE] = 6.3
    told = set(CASE_NIGHT.values()) | set(rides) | set(REPORTS) | SWAPS | {SUPER_BOWL}
    refuels = {n for i, n in enumerate(NIGHTS) if i % 9 == 4}
    refuels = {n for n in refuels if n not in SWAPS and n not in MISSED} | {CASE_NIGHT["V5"]}
    free = [n for n in NIGHTS if n not in MISSED and n not in refuels and n not in told]
    T.shuffle(free)
    odd_trips = [T.choice(by_otis)] + free[:27]          # the first 16, near midnight
    forgotten = set(odd_trips[2:8] + odd_trips[17:21])
    short = set(free[27:42]) | set(T.sample([n for n in by_neal if n not in rides], 3))
    unsigned = set(free[42:67]) | {CASE_NIGHT["V1"]}     # sheets nobody signed
    ordinary = [n for n in NIGHTS if n not in TOW_TRUCK and n not in IN_THE_GARAGE]      # the tow truck knows nothing about buses
    late_tow = {n for group in ([n for n in ordinary if n in MISSED], [n for n in ordinary if n not in MISSED])
                for n in T.sample(group, round(0.20 * len(group)))}

    for n in NIGHTS:
        who, night = on_schedule(n), []              # (left, returned, miles, reason); reason None: nobody wrote it down
        signature = "" if n in unsigned else SIGNS[who][0] if n in told else T.choices(SIGNS[who], [8, 2, 1])[0]
        miles_, minutes_ = PATROL["N. Hargrove" if n in SWAPS else who]

        def patrol(start):
            forgot = n not in told and T.random() < 0.03
            night.append((start, start + T.randint(*minutes_) * MIN, round(T.uniform(*miles_), 1), None if forgot else "patrol"))

        if n in refuels:
            start = at(n, 22, T.randint(4, 12))
            night.append((start, start + T.randint(12, 17) * MIN, round(T.uniform(0.7, 0.9), 1), "fuel"))
            slips.append((n, start + T.randint(5, 9) * MIN, who if n not in SWAPS else "N. Hargrove"))
        patrol(at(n, 22, T.randint(30, 38) if n in refuels else T.randint(0, 14)))
        case_id = next((v for v, d in CASE_NIGHT.items() if d == n), None)
        midnight = at(n, 24, T.randint(26, 41))
        if case_id == "V1":                          # didn't write the trip down
            night.append((at(n, 23, 49), at(n, 24, 36), round(2 * STREET_KM[case_id] / MILE + DETOUR[case_id], 1), None))
            midnight = at(n, 24, 52)
        elif case_id == "V3":                        # wrote down a patrol, and kept quiet about what came next
            night.append((at(n, 23, 41), at(n, 24, 6), 1.5, "patrol"))
            night.append((at(n, 24, 10), at(n, 24, 44), round(2 * STREET_KM[case_id] / MILE + DETOUR[case_id], 1), None))
            midnight = at(n, 24, 58)
        elif case_id == "V4":                        # wrote it all down, with a receipt in hand
            night.append((at(n, 23, 50), at(n, 25, 34),
                          round(STREET_KM[case_id] / MILE + KIMBALL_OUT + KIMBALL_BACK + DETOUR[case_id], 1), "dinner"))
            midnight = at(n, 25, 49)
        elif case_id == "V5":                        # wrote it down, on the sheet with somebody else's name
            night.append((at(n, 23, 47), at(n, 24, 28), round(2 * STREET_KM[case_id] / MILE + DETOUR[case_id], 1), "patrol"))
            midnight = at(n, 24, 42)
        elif n in rides:
            start = at(n, 23, T.randint(45, 54))
            lasts = round(2 * rides[n] / 38 * 60) + T.randint(4, 7)
            night.append((start, start + lasts * MIN, round(2 * rides[n] / MILE * T.uniform(1.0, 1.25), 1),
                          None if n in not_noted else "patrol"))
            midnight = max(midnight, start + (lasts + 12) * MIN)
        elif n in APPROACHES:
            minute, lasts, miles = APPROACHES[n]
            night.append((at(n, 23, minute), at(n, 23, minute + lasts), miles, None if n in not_noted else "patrol"))
        elif n in short:                             # a gate, a cover, a container: back soon
            start = at(n, 23, T.randint(20, 55))
            night.append((start, start + T.randint(5, 14) * MIN, round(T.uniform(0.3, 0.9), 1), T.choice([None, None, "back gate"])))
        elif n in odd_trips:
            start = at(n, 23, T.randint(32, 58)) if odd_trips.index(n) < 16 else at(n, 25, T.randint(20, 55))
            miles = round(T.uniform(2.3, 7.8), 1)
            end = start + round(miles * MILE / 34 * 60 + T.randint(6, 14)) * MIN
            reason = T.choice(["snack", "part", "bank"]) if T.random() < 0.6 else "patrol"
            night.append((start, end, miles, None if n in forgotten else "part" if who == "O. Grady" else reason))
            if start.hour == 23:
                midnight = max(midnight, end + 9 * MIN)
        elif n not in told and T.random() < 0.09:    # one more patrol, at no fixed time
            patrol(at(n, 23, T.randint(12, 48)))
            midnight = max(midnight, night[-1][1] + 9 * MIN)
        patrol(midnight)
        for h in (27, 29):
            patrol(at(n, h, T.randint(0, 16)))
        night.sort(key=lambda s: s[0])
        if n not in told:                            # maneuvers inside the yard
            for _, end, *_ in night[:-1]:
                if T.random() < 0.18:
                    trips["HY-2"].append((signature, end + 2 * MIN, end + 4 * MIN, T.choice([0.1, 0.1, 0.2]), None))
        trips["HY-2"] += [(signature, a, b, m, reason if reason != "patrol" else T.choices(["patrol", "Patrol", "patrol "], [8, 2, 1])[0])
                          for a, b, m, reason in night]
        if T.random() < (0.7 if (n + timedelta(days=1)).weekday() < 5 else 0.15):       # the sheet only covers the night
            trips["HY-2"].append((signature, at(n, 34), at(n, 41), round(T.uniform(0.8, 14.0), 1), None))

        # the tow truck: goes out near midnight on almost a third of the nights, whether the buses connect or not
        def tow(start, miles, lasts, noted=True):
            job = T.choice(["tow", "breakdown", "lockout", "accident"])
            name = T.choices(["C. Dugan", "Dugan", "Cal D."], [12, 3, 1])[0]
            trips["DT-1"].append((name, start, start + lasts * MIN, miles, job if noted else None))
            return start + lasts * MIN

        if n in TOW_TRUCK:                           # nights of ordinary work
            minute, lasts, miles = NEAR_MIDNIGHT[n]
            tow(at(n, 23, minute), miles, lasts)
            for a, b in TOW_TRUCK[n]:
                miles = round(T.uniform(17, 26), 1)
                tow(at(n, a, b), miles, round(miles * MILE / 42 * 60 + T.randint(30, 40)))
        else:
            t = at(n, 18, T.randint(0, 70))
            target = at(n, 23, T.randint(40, 59)) if n in late_tow else None
            while t < at(n, 29):
                if target and t + 102 * MIN > target:
                    t, target = target, None
                if n in IN_THE_GARAGE and at(n, 21, 45) < t < at(n, 24, 20):
                    t = at(n, 24, T.randint(20, 60))
                miles = round(T.uniform(4, 26), 1)
                t = tow(t, miles, round(miles * MILE / 42 * 60 + T.randint(18, 40)), n in IN_THE_GARAGE or T.random() > 0.05)
                t += T.randint(25, 200) * MIN
                if target:
                    t = min(t, target)
        if T.random() < 0.5:
            trips["DT-1"].append(("", at(n, 34), at(n, 40), round(T.uniform(3, 40), 1), None))

        start = sunset(n) + T.randint(4, 14) * MIN
        if n == date(2024, 11, 3):
            start = at(n, 17, 52)
        name = T.choices(["L. Tate", "Tate"], [5, 1])[0] if n.weekday() not in (1, 2) else T.choices(["M. Osei", "Osei"], [5, 1])[0]
        trips["SP-4"].append((name, start, start + T.randint(48, 66) * MIN, round(T.uniform(14.2, 17.8), 1), "closing"))
        if case_id is None and T.random() < 0.45:
            trips["SP-4"].append(("", at(n, 32), at(n, 38), round(T.uniform(1.5, 18.0), 1), None))
        for h, who in ((19, "D. Ruiz"), (23, "D. Ruiz"), (31, "P. Lyle")):
            start = at(n, h, T.randint(0, 9))
            trips["SB-1"].append((who, start, start + T.randint(24, 33) * MIN, round(T.uniform(5.8, 6.6), 1), "staff"))
        start = at(n, 28, T.randint(20, 40))
        trips["RL-3"].append(("H. Moss", start, start + T.randint(70, 95) * MIN, round(T.uniform(10.5, 13.0), 1), "delivery"))
        if T.random() < 0.6:
            trips["RL-3"].append(("", at(n, 33), at(n, 39), round(T.uniform(4, 30), 1), None))

    # every now and then the car broke down far away, on the highway: whoever sorts the trips by miles sees the tow truck first
    E, of_the_tow, fitting = random.Random(57), sorted(trips["DT-1"], key=lambda s: s[1]), []
    for a, b in zip(of_the_tow, of_the_tow[1:]):
        miles = round(E.uniform(44, 71), 1)
        end = a[1] + round(miles * MILE / 75 * 60 + E.randint(30, 50)) * MIN
        n = (a[1] - timedelta(hours=12)).date()
        if a[4] and end + 20 * MIN < b[1] and not (n in told or n in TOW_TRUCK or n in IN_THE_GARAGE):
            fitting.append((a, (a[0], a[1], end, miles, "tow")))
    long_ones = dict(E.sample(fitting, 14))
    trips["DT-1"] = [long_ones.get(s, s) for s in of_the_tow]

    rows = []
    odometer = {"HY-2": 41207.4, "DT-1": 118930.2, "SP-4": 60114.8, "SB-1": 87450.0, "RL-3": 73012.6}
    company = {e[3]: e[0] for e in texts.COMPANIES}
    for vehicle, listed in trips.items():
        o = odometer[vehicle]
        for who, start, end, miles, reason in sorted(listed, key=lambda s: s[1]):
            if reason:
                rows.append((company[vehicle], vehicle, who, stamp(start), stamp(end), round(o, 1), round(o + miles, 1), reason))
            o = round(o + miles, 1)
    rows.sort(key=lambda l: (l[3], l[1]))

    # eleven numbers copied wrong, far from the nights that matter
    def allowed(l):
        n = (datetime.strptime(l[3], "%Y-%m-%d %H:%M") - timedelta(hours=12)).date()
        if n in told or n in TOW_TRUCK or n in IN_THE_GARAGE:
            return False
        return l[1] == "DT-1" or l[1] == "HY-2" and l[3][11:13] in ("03", "05")

    for vehicle, how_many in (("HY-2", 6), ("DT-1", 5)):
        while how_many:
            i = T.choice([i for i, l in enumerate(rows) if l[1] == vehicle and allowed(l)])
            wrong = swap_neighbors(rows[i][6])
            if wrong and wrong - rows[i][6] > 8:
                rows[i] = (*rows[i][:6], wrong, rows[i][7])
                how_many -= 1
    return rows, slips, rides, not_noted


def build_receipts(slips):
    """The time is the one each store's machine prints on the paper."""
    def paper(year, month, day, h, m):
        return datetime(year, month, day, h, m)

    kimball, city = "Kimball, TN", "Chattanooga, TN"
    r = [("Walter Boone", "Nickajack Diner", kimball, paper(*d), v, "soup, pecan pie, coffee", "debit card")
         for d, v in (((2025, 1, 31, 22, 54), 17.20), ((2025, 2, 7, 22, 51), 17.20), ((2025, 2, 21, 22, 58), 18.45),
                      ((2025, 3, 7, 22, 49), 17.20), ((2025, 5, 16, 22, 55), 17.90), ((2025, 8, 15, 22, 52), 17.90))]
    r += [
        ("Neal Hargrove", "Interstate Travel Stop", kimball, paper(2025, 5, 15, 23, 58), 11.35, "sandwich, large coffee, to go", "credit card"),
        ("Neal Hargrove", "Jasper Hardware", "Jasper, TN", paper(2025, 9, 8, 15, 12), 42.80, "filter, oil", "credit card"),
        ("Neal Hargrove", "Interstate Travel Stop", kimball, paper(2025, 9, 29, 13, 5), 9.80, "coffee, magazine", "cash"),
        ("Otis Grady", "St. Brendan Hospital Cafeteria", city, paper(2025, 8, 19, 23, 51), 6.75, "coffee, muffin", "debit card"),
        ("Otis Grady", "St. Brendan Hospital Parking", city, paper(2025, 8, 20, 2, 14), 12.00, "in 7:36 PM, out 2:14 AM", "debit card"),
        ("Otis Grady", "Main Street Market", city, paper(2025, 8, 21, 10, 40), 23.10, "diapers, flowers", "debit card"),
        ("Grant Sewell", "Main Street Market", city, paper(2025, 9, 26, 18, 22), 31.05, "groceries", "credit card"),
        ("Grant Sewell", "Scenic Gas", city, paper(2025, 9, 27, 21, 52), 38.60, "gasoline, coffee", "credit card"),
        ("Grant Sewell", "County Register's Office", city, paper(2025, 9, 29, 9, 6), 9.00, "copy of partnership agreement, 6 pages", "cash"),
        ("Trent Voss", "The Lamplighter", city, paper(2025, 9, 28, 2, 20), 96.00, "doorman's pay, 6:00 PM to 2:00 AM", "signed receipt"),
        ("Carol Ann Whitfield", "Cravens parking lot", city, paper(2024, 11, 3, 16, 41), 3.00, "day ticket", "credit card"),
        ("Dennis Rourke", "Main Street Market", city, paper(2025, 9, 27, 12, 48), 9.40, "lunch", "debit card"),
        ("Cal Dugan", "Broad 23 Gas", city, paper(2025, 2, 22, 1, 12), 61.00, "diesel", "credit card"),
        ("Cal Dugan", "Broad 23 Gas", city, paper(2025, 5, 15, 21, 17), 58.20, "diesel", "credit card"),
        ("Leon Tate", "The Lamplighter", city, paper(2025, 8, 19, 22, 40), 14.00, "dinner", "debit card"),
        ("June Albright", "Tiftonia Grocery", city, paper(2025, 3, 1, 10, 25), 22.15, "groceries", "voucher"),
        ("Ray Colley", "Knoxville Hospital", "Knoxville, TN", paper(2025, 2, 24, 11, 0), 0.00, "discharge; admitted on 2/12/2025", "insurance"),
        ("Gladys Moreau", "Main Street Market", city, paper(2025, 5, 15, 17, 30), 44.90, "groceries", "debit card"),
        ("Samuel Price", "Main Street Market", city, paper(2025, 8, 20, 9, 12), 16.30, "groceries", "debit card"),
    ]
    for n, t, who in slips:
        if n >= date(2025, 8, 1):
            r.append(("Halloran Yards", "Broad 23 Gas", city, t, round(T.uniform(34, 57), 2), "gasoline, HY-2",
                      f"company card, PIN {PIN[who]}"))
    r.sort(key=lambda x: (x[3], x[0]))
    return [(f"R{i:02d}", person, store, where, t.strftime("%m/%d/%Y %I:%M %p"), amount, items, how)
            for i, (person, store, where, t, amount, items, how) in enumerate(r, 1)]


# ------------------------------------------------ what Kessler holds back -----
WHOSE = {"Neal Hargrove": "117", "Otis Grady": "204"}


def csv_of(columns, rows):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows([columns, *rows])
    return out.getvalue()


def set_apart(vehicles, receipts):
    """The database goes out with the names and the PINs covered. The rest goes into the sergeant's drawer."""
    sheets = {}
    for l in vehicles:
        if l[1] == "HY-2":
            n = (datetime.strptime(l[3], "%Y-%m-%d %H:%M") - timedelta(hours=12)).date()
            sheets.setdefault(n, l[2])
    in_the_open = [(*l[:2], "[covered]", *l[3:]) if l[1] in COVERED else l for l in vehicles]
    fuel = [(r[0], r[4], r[7].split("PIN ")[1]) for r in receipts if "PIN " in r[7]]
    kept = {c: [] for c in WHOSE.values()}
    for r in receipts:                         # the lawyer covered everything, except the initials of whoever paid by card
        if r[1] in WHOSE:
            initials = ", cardholder " + " ".join(p[0] + "." for p in r[1].split()) if "card" in r[7] else ""
            kept[WHOSE[r[1]]].append((r[0], f"guard, badge {WHOSE[r[1]]}", *r[2:7], r[7] + initials))
    visible = [(*r[:7], re.sub(r"PIN \d+", "PIN [covered]", r[7])) for r in receipts if r[1] not in WHOSE]
    columns = ["receipt", "person", "store", "city", "printed", "amount_usd", "items", "payment"]
    drawer = locked.lock_everything(
        csv_of(["sheet", "night", "badge"], [(f"H{i:03d}", n.strftime("%m/%d/%Y"), c) for i, (n, c) in enumerate(sorted(sheets.items()), 1)]),
        csv_of(["receipt", "printed", "pin"], fuel),
        {c: csv_of(columns, l) for c, l in kept.items()})
    return in_the_open, visible, drawer


# --------------------------------------------------------------- database -----
def main():
    delay, last = build_trips()
    cards, taps, owners = build_cards(delay)
    last = erase_arrivals(last, taps)
    cards, taps, *_ = spoil_cards(cards, taps, owners)
    house = next((la, lo) for name, _, _, la, lo in texts.PLACES if name == "Boone residence")
    calls, avoided = build_calls()
    vehicles, slips, *_ = build_vehicles()
    vehicles, receipts, drawer = set_apart(vehicles, build_receipts(slips))

    tables = {
        "victims": ("case_id TEXT, name TEXT, age INTEGER, occupation TEXT, missing_on TEXT, found_on TEXT, "
                    "latitude REAL, longitude REAL, cause TEXT", VICTIMS),
        "belongings": ("case_id TEXT, item TEXT, note TEXT", texts.BELONGINGS),
        "statements": ("statement TEXT, taken_on TEXT, person TEXT, role TEXT, text TEXT",
                       [(f"S{i:02d}", *d) for i, d in enumerate(sorted(texts.STATEMENTS, key=lambda d: d[0]), 1)]),
        "news": ("date TEXT, title TEXT, text TEXT", texts.NEWS),
        "places": ("place TEXT, type TEXT, description TEXT, latitude REAL, longitude REAL", texts.PLACES),
        "missing_persons": ("record TEXT, recorded_on TEXT, name TEXT, age INTEGER, home_latitude REAL, "
                            "home_longitude REAL, outcome TEXT, located_on TEXT, located_latitude REAL, "
                            "located_longitude REAL", build_missing()),
        "calls": ("call TEXT, date_time TEXT, type TEXT, latitude REAL, longitude REAL", calls),
        "trail_finds": ("find TEXT, date_time TEXT, object TEXT, latitude REAL, longitude REAL, "
                        "handed_in_by TEXT", build_finds(house)),
        "stops": ("stop TEXT, line TEXT, sequence INTEGER, name TEXT, latitude REAL, longitude REAL",
                  [(CODE[name], line, i, name, la, lo) for line, listed in LINES.items()
                   for i, (name, la, lo, _) in enumerate(listed, 1)]),
        "cards": ("card TEXT, type TEXT, issuer TEXT, issued_on TEXT", cards),
        "taps": ("card TEXT, date_time TEXT, line TEXT, stop TEXT",
                 [(c, stamp(t), line, p) for c, t, line, p in taps]),
        "last_trips": ("night TEXT, line TEXT, scheduled_departure TEXT, actual_departure TEXT, scheduled_arrival TEXT, "
                       "actual_arrival TEXT", last),
        "companies": ("company TEXT, business TEXT, place TEXT, vehicle TEXT, description TEXT, how_recorded TEXT",
                      texts.COMPANIES),
        "vehicle_trips": ("company TEXT, vehicle TEXT, driver TEXT, left_at TEXT, returned_at TEXT, "
                          "odometer_out REAL, odometer_in REAL, reason TEXT", vehicles),
        "receipts": ("receipt TEXT, person TEXT, store TEXT, city TEXT, printed TEXT, amount_usd REAL, "
                     "items TEXT, payment TEXT", receipts),
    }
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
    con = sqlite3.connect(DATABASE)
    for name, (columns, rows) in tables.items():
        con.execute(f"CREATE TABLE {name} ({columns})")
        con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(rows[0]))})", rows)
        print(f"{name:18s} {len(rows):7d}")
    con.commit()
    con.execute("VACUUM")
    con.close()
    with open(os.path.join(HERE, "kessler.dat"), "w", encoding="utf-8", newline="\n") as file:
        file.write(drawer)
    print("Night calls that would have fallen in the area of the private security:", avoided)
    print("Database ready:", DATABASE)


if __name__ == "__main__":
    main()
