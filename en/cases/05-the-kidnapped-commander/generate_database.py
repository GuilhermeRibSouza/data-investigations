"""Generates the SQLite database for Case 05.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_database.py
You only need Python, nothing else to install. The result is always the same.
"""

import random
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

DATABASE = Path(__file__).with_name("case05.db")
START, PARTY, SUNDAY = date(2026, 9, 21), date(2026, 10, 17), date(2026, 10, 18)

# The garden reader still follows the old daylight saving time: at midnight on the
# third Sunday in October, it moves itself forward one hour.
CLOCK_CHANGE = datetime(2026, 10, 18, 0, 0)
JUMP = timedelta(hours=1)

GROUND, BASEMENT = 0, -1
GNOME_WEIGHT = 14

SCHEMA = """
CREATE TABLE people (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    birth_year INTEGER NOT NULL,
    apartment INTEGER,
    role TEXT NOT NULL
);
CREATE TABLE fob_notebook (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    fob INTEGER NOT NULL,
    given_to TEXT NOT NULL,
    reason TEXT NOT NULL
);
CREATE TABLE access_log (
    id INTEGER PRIMARY KEY,
    reader TEXT NOT NULL CHECK (reader IN ('entrance', 'garden', 'office', 'workshop')),
    logged_at TEXT NOT NULL,
    fob INTEGER NOT NULL,
    direction TEXT NOT NULL CHECK (direction IN ('in', 'out'))
);
CREATE TABLE elevator (
    id INTEGER PRIMARY KEY,
    logged_at TEXT NOT NULL,
    fob INTEGER NOT NULL,
    origin INTEGER NOT NULL,
    destination INTEGER NOT NULL,
    weight_kg INTEGER NOT NULL
);
CREATE TABLE print_jobs (
    id INTEGER PRIMARY KEY,
    logged_at TEXT NOT NULL,
    username TEXT NOT NULL,
    pages INTEGER NOT NULL
);
CREATE TABLE photos (
    id INTEGER PRIMARY KEY,
    taken_at TEXT NOT NULL,
    author_id INTEGER NOT NULL REFERENCES people(id),
    description TEXT NOT NULL
);
CREATE TABLE property (
    id INTEGER PRIMARY KEY,
    item TEXT NOT NULL,
    location TEXT NOT NULL,
    weight_kg INTEGER NOT NULL,
    since TEXT NOT NULL
);
CREATE TABLE statements (
    id INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES people(id),
    text TEXT NOT NULL
);
"""

# name, birth year, apartment, role, weight, first fob
PEOPLE = [
    ("Jurandir Pires", 1968, None, "night doorman", 80, 1),
    ("Eunice Carvalho", 1961, 201, "building manager", 66, 2),
    ("Hugo Bastos", 1987, 203, "resident", 78, 8),
    ("Raquel Nunes", 1990, 102, "resident", 58, 14),
    ("Ciro Fontes", 1979, 104, "resident", 84, 9),
    ("Valdir Rocha", 1958, 302, "resident", 88, 17),
    ("Beatriz Moura", 1994, 504, "resident", 61, 12),
    ("Théo Lacerda", 2013, 401, "resident", 47, 21),
    ("Simone Lacerda", 1984, 401, "resident", 69, 20),
    ("Zulmira Teles", 1946, 602, "resident", 55, 26),
    ("Olga Teles", 1972, 602, "resident", 72, 27),
    ("Fábio Queiroz", 1982, 101, "resident", 91, 3),
    ("Ingrid Sales", 1996, 202, "resident", 57, 6),
    ("Murilo Dantas", 1975, 301, "resident", 82, 11),
    ("Patrícia Gomes", 1988, 304, "resident", 64, 15),
    ("Renan Coelho", 1999, 403, "resident", 73, 18),
    ("Sílvia Braga", 1965, 404, "resident", 70, 19),
    ("Vicente Amorim", 1953, 501, "resident", 76, 23),
    ("Wanda Freire", 1969, 503, "resident", 63, 24),
    ("Yuri Sampaio", 1992, 601, "resident", 86, 28),
]
WEIGHT = {p[0]: p[4] for p in PEOPLE}
FLOOR = {p[0]: p[2] // 100 for p in PEOPLE if p[2]}

JURANDIR, EUNICE, HUGO, RAQUEL, CIRO, VALDIR, BEATRIZ, THEO = (p[0] for p in PEOPLE[:8])
ZULMIRA, OLGA, INGRID = "Zulmira Teles", "Olga Teles", "Ingrid Sales"
MURILO = "Murilo Dantas"

REREGISTRATION = "re-registration"
DRAWER = [4, 5, 7, 10, 13, 16, 22, 25, 29, 31]
ORDINARY_SWAPS = 48
# Swaps in the story. Fob 17 goes through three people before the party.
SWAPS = [
    (date(2026, 9, 25), 30, VALDIR, "fob 17 was failing"),
    (date(2026, 9, 26), 17, MURILO, "fob 11 was failing"),
    (date(2026, 10, 2), 32, MURILO, "fob 17 was failing"),
    (date(2026, 10, 3), 17, BEATRIZ, "fob 12 was failing"),
]
# These people only swap fobs on the dates above.
NOT_IN_DRAW = {JURANDIR, VALDIR, MURILO, BEATRIZ}
# How each handover in the story was written in the notebook.
SPELLINGS = {(17, BEATRIZ): "Moura, Beatriz", (30, VALDIR): "Rocha, Valdir",
             (17, MURILO): "MURILO DANTAS", (12, BEATRIZ): "beatriz moura"}

PHOTOS = [
    (f"{PARTY} 20:15", OLGA, "Dessert table in the party room"),
    (f"{PARTY} 21:32", INGRID, "Selfie in the garden, with the Commander"),
    (f"{PARTY} 22:47", OLGA, "Dona Zulmira dancing in the party room"),
    (f"{PARTY} 23:20", RAQUEL, "Just me and the Commander in the garden, him in a party hat"),
    (f"{SUNDAY} 00:10", HUGO, "Party lights in the garden, with the Commander in the background"),
    (f"{SUNDAY} 00:41", OLGA, "Garden flowers at night, with an empty pedestal in the corner"),
    (f"{SUNDAY} 08:52", EUNICE, "Empty pedestal, close up"),
]

PROPERTY = [
    ("Folding table", "party room", 9, "2015-03-02"),
    ("Speaker", "party room", 20, "2021-11-20"),
    ("Aluminum ladder", "workshop", 11, "2018-06-14"),
    ("Garden gnome (Commander Alcides)", "garden", GNOME_WEIGHT, "1996-10-18"),
    ("Printer", "office", 7, "2023-02-08"),
    ("Large watering can", "garden", 2, "2020-09-30"),
]

STATEMENTS = [
    (EUNICE, "I pulled the gate report: nobody went through the garden between midnight and one "
     "in the morning. And the note came out of our printer, under Valdir's username. To "
     "me, it's clear."),
    (VALDIR, "I complained about that gnome three times and I'd do it a fourth: he keeps staring "
     "at me. But I never touched him. I was the last to leave the party, taking the "
     "speaker home to store it. This morning I went for a walk at 7 and came back at 9."),
    (JURANDIR, "I do my rounds every two hours, always at the same pace and along the same route: "
     "entrance, garden, office and workshop. At midnight, the Commander was there. On "
     "the two o'clock round, it was drizzling and I didn't notice."),
    (BEATRIZ, "I stayed at the party until half past midnight, more or less, and went up. I love "
     "the Commander, everyone knows that. I'd rather not say anything else for now."),
    (THEO, "All I know is that when I woke up, I looked out of the window and the pedestal was "
     "empty."),
    (ZULMIRA, "I found the note in the elevator at 08:40, on my way down to get the newspaper. It "
     "was a single sheet. They ruined the end of my party!"),
    (HUGO, "I went down to the workshop this morning to get a screwdriver. There was something "
     "covered with a cloth on the workbench. I took the screwdriver and left."),
    (RAQUEL, "I went up with a plate of cake and two bottles of juice. Is that a crime?"),
]


def moment(day, hour, minute=0):
    return datetime(day.year, day.month, day.day, hour, minute)


def write_name(name, rng):
    """Imitates the variations of someone writing by hand."""
    forms = [name, name, name.lower(), f" {name}", f"{name} ", name.replace(" ", "  ")]
    if name.isascii():  # SQLite's LOWER does not convert accented capitals.
        forms.append(name.upper())
    return rng.choice(forms)


def handovers(rng):
    """Every fob handover, in order: date, fob, name, how it was written, reason.

    Whoever gets a fob returns the previous one, which only circulates again on another day.
    """
    items = [(date(2026, 8, 28 + (i % 2 if p[0] != VALDIR else 0)), p[5], p[0], REREGISTRATION)
             for i, p in enumerate(PEOPLE)]
    current = {p[0]: p[5] for p in PEOPLE}
    available = {fob: date(2026, 8, 28) for fob in DRAWER}
    participants = [name for name in current if name not in NOT_IN_DRAW]
    days = sorted(START + timedelta(days=rng.randint(1, 25)) for _ in range(ORDINARY_SWAPS))
    swapped = set()
    for day in days:
        name = rng.choice([n for n in participants if (n, day) not in swapped])
        fob = rng.choice([c for c, since in available.items() if since < day])
        del available[fob]
        available[current[name]] = day
        items.append((day, fob, name, f"fob {current[name]} was failing"))
        current[name] = fob
        swapped.add((name, day))
    return [(day, fob, name,
             SPELLINGS.get((fob, name)) or (name if name == VALDIR else write_name(name, rng)),
             reason)
            for day, fob, name, reason in sorted(items + SWAPS, key=lambda e: e[:2])]


class Building:
    """Stores the events with their real time."""

    def __init__(self, rng):
        self.log, self.trips, self.prints = [], [], []
        self.handovers = handovers(rng)

    def fob(self, name, when):
        return [c for day, c, holder, *_ in self.handovers
                if holder == name and day <= when.date()][-1]

    def go_through(self, reader, name, entry, leave):
        for when, direction in ((entry, "in"), (leave, "out")):
            self.log.append((reader, when, self.fob(name, when), direction))

    def entrance(self, name, when, direction):
        self.log.append(("entrance", when, self.fob(name, when), direction))

    def ride(self, name, when, origin, destination, extra=0):
        self.trips.append((when, self.fob(name, when), origin, destination,
                           WEIGHT[name] + extra))


def generate_rounds(building):
    day = START
    while day <= SUNDAY:
        for hour in (0, 2, 4, 6, 22):
            start = moment(day, hour)
            if (day, hour) == (SUNDAY, 22):
                continue
            for reader, delay in (("entrance", 0), ("garden", 3),
                                  ("office", 6), ("workshop", 10)):
                entry = start + timedelta(minutes=delay)
                building.go_through(reader, JURANDIR, entry, entry + timedelta(minutes=1))
        day += timedelta(days=1)


def generate_routine(building, rng):
    """Four ordinary weeks, up to the afternoon of the party."""
    minutes = lambda n: timedelta(minutes=n)
    office_free = datetime.min
    day = START
    while day <= PARTY:
        returns = []
        for name in FLOOR:
            if rng.random() < 0.15:
                continue
            floor = FLOOR[name]
            accompanied = rng.random() < 0.06 and name != BEATRIZ
            going_down = moment(day, 7) + minutes(rng.randint(0, 150))
            company = rng.randint(48, 80) if accompanied else 0
            building.ride(name, going_down, floor, GROUND, rng.randint(-1, 1) + company)
            building.entrance(name, going_down + minutes(rng.randint(1, 5)), "out")
            returns.append((moment(day, 15) + minutes(rng.randint(0, 210)), name))
        for back, name in sorted(returns):
            building.entrance(name, back, "in")
            now = back + minutes(1)
            if rng.random() < 0.2:
                stay = rng.randint(3, 25)
                building.go_through("garden", name, now, now + minutes(stay))
                now += minutes(stay + 1)
            if rng.random() < 0.12 and now > office_free:
                stay = rng.randint(6, 12)
                building.go_through("office", name, now, now + minutes(stay))
                username = rng.choice([name, name.lower(), name + " "])
                building.prints.append((now + minutes(stay // 2), username,
                                        rng.randint(1, 9)))
                office_free = now + minutes(stay + 1)
                now = office_free
            shopping = rng.randint(2, 6) if rng.random() < 0.15 else 0
            building.ride(name, now + minutes(rng.randint(0, 5)), GROUND, FLOOR[name],
                          rng.randint(-1, 1) + shopping)
            if rng.random() < 0.06:
                going_down = moment(day, 19, 10) + minutes(rng.randint(0, 20))
                stay = rng.randint(5, 20)
                building.ride(name, going_down, FLOOR[name], BASEMENT)
                building.go_through("workshop", name, going_down + minutes(2), going_down + minutes(2 + stay))
                building.ride(name, going_down + minutes(4 + stay), BASEMENT, FLOOR[name])
        day += timedelta(days=1)


def generate_party(building, rng):
    """Saturday night, before midnight. Five guests stay later."""
    minutes = lambda n: timedelta(minutes=n)
    staying = {HUGO, RAQUEL, BEATRIZ, OLGA, VALDIR}
    for name in FLOOR:
        building.ride(name, moment(PARTY, 19, 50) + minutes(rng.randint(0, 40)),
                      FLOOR[name], GROUND, rng.randint(-1, 1))
        entry = moment(PARTY, 20, 45) + minutes(rng.randint(0, 110))
        if name == INGRID:
            entry = moment(PARTY, 21, 25)
        if name == RAQUEL:
            entry = moment(PARTY, 23, 12)
        leave = entry + minutes(rng.randint(12, 30))
        building.go_through("garden", name, entry, leave)
        if name not in staying:
            building.ride(name, max(leave, moment(PARTY, 22, 50))
                          + minutes(rng.randint(2, 50)),
                          GROUND, FLOOR[name], rng.randint(-1, 1))


def generate_night_of_the_case(building):
    """What really happened on Sunday, minute by minute."""
    h = lambda hour, minute: moment(SUNDAY, hour, minute)
    building.go_through("garden", HUGO, h(0, 7), h(0, 16))
    building.ride(HUGO, h(0, 19), GROUND, 2, 1)
    building.go_through("garden", RAQUEL, h(0, 12), h(0, 21))
    building.ride(RAQUEL, h(0, 26), GROUND, 1, 5)

    # Beatriz takes the Commander home and, early in the morning, to the workshop.
    building.go_through("garden", BEATRIZ, h(0, 24), h(0, 33))
    building.ride(BEATRIZ, h(0, 37), GROUND, 5, GNOME_WEIGHT - 1)
    building.ride(BEATRIZ, h(6, 20), 5, BASEMENT, GNOME_WEIGHT + 1)
    building.go_through("workshop", BEATRIZ, h(6, 23), h(7, 10))
    building.ride(BEATRIZ, h(7, 14), BASEMENT, 5, 1)

    building.go_through("garden", OLGA, h(0, 37), h(0, 52))
    building.ride(OLGA, h(0, 53), GROUND, 6, -1)

    # Valdir goes up with the speaker, right after the 01:33 exit the reader recorded.
    building.ride(VALDIR, h(1, 36), GROUND, 3, 20)
    building.ride(VALDIR, h(6, 59), 3, GROUND, 1)
    building.entrance(VALDIR, h(7, 2), "out")
    building.entrance(VALDIR, h(9, 5), "in")
    building.ride(VALDIR, h(9, 7), GROUND, 3)

    building.ride(INGRID, h(7, 29), 2, GROUND)
    building.go_through("office", INGRID, h(7, 31), h(7, 42))
    building.prints.append((h(7, 36), "ingrid sales", 2))
    building.ride(INGRID, h(7, 44), GROUND, 2)

    # Théo prints the note under Valdir's username.
    building.ride(THEO, h(8, 2), 4, GROUND)
    building.go_through("office", THEO, h(8, 5), h(8, 16))
    building.prints.append((h(8, 11), "valdir rocha", 1))
    building.ride(THEO, h(8, 20), GROUND, 4, 1)

    building.ride(ZULMIRA, h(8, 40), 6, GROUND)
    building.ride(ZULMIRA, h(8, 44), GROUND, 6)
    building.ride(HUGO, h(8, 46), 2, BASEMENT)
    building.go_through("workshop", HUGO, h(8, 48), h(8, 57))
    building.ride(HUGO, h(9, 1), BASEMENT, 2, 1)
    building.ride(EUNICE, h(8, 48), 2, GROUND)
    building.go_through("garden", EUNICE, h(8, 50), h(8, 54))
    building.go_through("office", EUNICE, h(9, 15), h(9, 30))
    building.prints.append((h(9, 21), "Eunice Carvalho", 4))


def recorded_time(reader, when):
    if reader == "garden" and when >= CLOCK_CHANGE:
        when += JUMP
    return when.strftime("%Y-%m-%d %H:%M")


def verify(building):
    """Makes sure the case has a single solution and that the false leads work."""
    def holder(fob, when):
        return [n for d, c, n, *_ in building.handovers
                if c == fob and d <= when.date()][-1]

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    # By the garden clock, nobody went through between midnight and one.
    recorded = [recorded_time(l, q) for l, q, *_ in building.log if l == "garden"]
    require(not [m for m in recorded if f"{SUNDAY} 00:00" <= m < f"{SUNDAY} 01:00"],
            "The garden reader shows someone between 00:00 and 01:00.")

    # The holding period worked out from the notebook always leads to the right floor.
    for when, fob, origin, destination, _ in building.trips:
        require(FLOOR[holder(fob, when)] == max(origin, destination),
                f"The holder of {fob} at {when} does not live on the trip's floor.")

    # Sorted as text, the dates for fob 17 point to Valdir.
    require(max((d.strftime("%d/%m/%Y"), n) for d, c, n, *_ in building.handovers
                if c == 17)[1] == VALDIR, "The false lead of fob 17 no longer works.")

    # Only Beatriz travels with the gnome's extra weight, at night and in the morning.
    night = moment(PARTY, 20)
    weights = {}
    for when, fob, _, _, weight in building.trips:
        if when < night:
            weights.setdefault(holder(fob, when), []).append(weight)
    suspects = [(holder(c, q), q.strftime("%H:%M")) for q, c, _, _, p in sorted(building.trips)
                if q >= night
                and abs(p - sum(weights[holder(c, q)]) / len(weights[holder(c, q)]) - GNOME_WEIGHT) <= 3]
    require(suspects == [(BEATRIZ, "00:37"), (BEATRIZ, "06:20")],
            f"Trips with the gnome's weight: {suspects}")

    # Every print job except the note matches the person who was in the office.
    odd = []
    for when, username, _ in building.prints:
        inside = set()
        for reader, hour, fob, direction in sorted(building.log, key=lambda a: a[1]):
            if reader == "office" and hour <= when:
                (inside.add if direction == "in" else inside.discard)(fob)
        require(len(inside) == 1, f"{len(inside)} people in the office at {when}.")
        if holder(inside.pop(), when).lower() != username.strip().lower():
            odd.append(username)
    require(odd == ["valdir rocha"], f"Odd print jobs: {odd}")


def insert(connection, table, rows):
    """Inserts the rows, numbering the ids from 1."""
    marks = ", ".join("?" * (len(rows[0]) + 1))
    connection.executemany(f"INSERT INTO {table} VALUES ({marks})",
                           [(i, *row) for i, row in enumerate(rows, 1)])


def main():
    rng = random.Random(5)
    building = Building(rng)
    generate_rounds(building)
    generate_routine(building, rng)
    generate_party(building, rng)
    generate_night_of_the_case(building)
    verify(building)

    ids = {p[0]: i for i, p in enumerate(PEOPLE, 1)}
    text = lambda when: when.strftime("%Y-%m-%d %H:%M")
    notebook = [(day.strftime("%d/%m/%Y"), fob, written, reason)
                for day, fob, _, written, reason in building.handovers]
    log = sorted(((reader, recorded_time(reader, when), fob, direction)
                  for reader, when, fob, direction in building.log),
                 key=lambda a: (a[1], a[0], a[2]))

    DATABASE.unlink(missing_ok=True)
    connection = sqlite3.connect(DATABASE)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        insert(connection, "people", [p[:4] for p in PEOPLE])
        insert(connection, "fob_notebook", notebook)
        insert(connection, "access_log", log)
        insert(connection, "elevator", [(text(q), *r) for q, *r in sorted(building.trips)])
        insert(connection, "print_jobs", [(text(q), *r) for q, *r in sorted(building.prints)])
        insert(connection, "photos", [(h, ids[n], d) for h, n, d in PHOTOS])
        insert(connection, "property", PROPERTY)
        insert(connection, "statements", [(ids[n], t) for n, t in STATEMENTS])
        connection.commit()
    finally:
        connection.close()
    print(f"Database created: {DATABASE}")


if __name__ == "__main__":
    main()
