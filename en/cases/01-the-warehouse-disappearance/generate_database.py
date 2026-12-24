"""Generates the SQLite database for Case 01.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_database.py
You only need Python, nothing else to install. The result is always the same.
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATABASE = Path(__file__).with_name("case01.db")
DAYS = ["2026-03-09", "2026-03-10", "2026-03-11", "2026-03-12", "2026-03-13"]
CASE_NIGHT = "2026-03-12"
NEXT_DAY = "2026-03-13"
EXTRACTED_AT = "2026-03-13 09:00"  # nothing in the database is later than this

SCHEMA = """
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    job TEXT NOT NULL
);
CREATE TABLE shifts (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL
);
CREATE TABLE access_log (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    location TEXT NOT NULL,
    direction TEXT NOT NULL CHECK (direction IN ('in', 'out')),
    logged_at TEXT NOT NULL
);
CREATE TABLE deliveries (
    id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    recipient_id INTEGER REFERENCES employees(id),
    weight_kg REAL NOT NULL,
    shelf TEXT NOT NULL,
    received_at TEXT NOT NULL,
    picked_up_at TEXT
);
CREATE TABLE tickets (
    id INTEGER PRIMARY KEY,
    opened_by INTEGER NOT NULL REFERENCES employees(id),
    location TEXT NOT NULL,
    description TEXT NOT NULL,
    opened_at TEXT NOT NULL,
    closed_at TEXT
);
CREATE TABLE statements (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    text TEXT NOT NULL
);
"""

# id, name, job, shift start and end (end before start = next day)
EMPLOYEES = [
    (1, "Marta Figueiredo", "Coordinator", "07:00", "16:00"),
    (2, "Bruno Tavares", "Forklift operator", "07:00", "16:00"),
    (3, "Caio Menezes", "Stock checker", "14:30", "23:20"),
    (4, "Davi Rocha", "Order picker", "07:00", "16:00"),
    (5, "Helena Prado", "Buyer", "08:00", "17:00"),
    (6, "Jorge Antunes", "Security guard", "06:00", "18:00"),
    (7, "Lívia Sampaio", "Stock checker", "09:00", "18:30"),
    (8, "Neide Barbosa", "Cleaner", "17:00", "23:30"),
    (9, "Osvaldo Pires", "Security guard", "18:00", "06:00"),
    (10, "Rita Camargo", "Order picker", "13:00", "22:00"),
    (11, "Sônia Leal", "HR analyst", "08:00", "17:00"),
    (12, "Tiago Nunes", "IT technician", "09:00", "18:00"),
]
MARTA, CAIO, LIVIA, NEIDE, OSVALDO, RITA, TIAGO = 1, 3, 7, 8, 9, 10, 12

# Places visited at random times during the day
DAYTIME_PLACES = {
    1: ["Office", "Storeroom", "Break Room"],
    2: ["Dock", "Storeroom", "Break Room"],
    3: ["Dock", "Storeroom"],
    4: ["Storeroom", "Dock", "Break Room"],
    5: ["Office", "Break Room"],
    7: ["Dock", "Storeroom", "Break Room"],
    10: ["Storeroom", "Dock", "Break Room"],
    11: ["Office", "Break Room"],
    12: ["Office", "Break Room"],
}

# Fixed routine after 17:00 on a normal night: employee, location, in, out
NORMAL_NIGHT = [
    (NEIDE, "Maintenance Room", "17:06", "17:14"),
    (RITA, "Storeroom", "19:05", "19:22"),
    (NEIDE, "Break Room", "20:00", "20:25"),
    (CAIO, "Storeroom", "20:10", "20:26"),
    (CAIO, "Break Room", "21:00", "21:40"),
    (RITA, "Storeroom", "21:14", "21:30"),
    (NEIDE, "Storeroom", "22:15", "22:38"),
    (CAIO, "Storeroom", "22:45", "22:54"),
    (NEIDE, "Maintenance Room", "23:15", "23:22"),
]

# On the night of the case, the Storeroom reader logs nothing from 22:10 to 22:50
CASE_NIGHT_VISITS = [
    (NEIDE, "Maintenance Room", "17:07", "17:15"),
    (LIVIA, "Storeroom", "17:52", "18:08"),
    (RITA, "Storeroom", "19:02", "19:20"),
    (NEIDE, "Break Room", "20:01", "20:24"),
    (CAIO, "Storeroom", "20:10", "20:25"),
    (RITA, "Storeroom", "21:15", "21:30"),
    (CAIO, "Break Room", "22:05", "22:52"),
    (TIAGO, "Office", "22:12", "22:48"),
    (NEIDE, "Maintenance Room", "22:33", "22:41"),
    (CAIO, "Storeroom", "23:05", "23:12"),
    (NEIDE, "Maintenance Room", "23:16", "23:23"),
]

PRODUCTS = [
    ("Box of A4 paper", 12.5), ("Packing tape (bundle)", 4.2),
    ("Thermal labels", 3.1), ("Protective gloves", 2.4),
    ("Stretch wrap", 9.0), ("Disposable cups", 3.6),
    ("LED bulbs", 5.0), ("Detergent (jug)", 5.3),
    ("Pens and clipboards", 2.0), ("Rechargeable batteries", 1.5),
]

STATEMENTS = [
    (MARTA, "The team chipped in to buy the coffee maker, and it was a surprise: few people "
     "knew. I got to the Storeroom at 07:30 to fetch it, and the shelf was empty."),
    (LIVIA, "I stopped by the Storeroom late in the afternoon and the box was there, on P-07. I "
     "left at about 18:08. It was a plain cardboard box with nothing written on it."),
    (OSVALDO, "A normal night at the front desk. Caio left at 23:20 with a box under his arm, in "
     "a bit of a hurry. I didn't ask what it was."),
    (CAIO, "I had dinner, stopped by the Storeroom to get something of mine and went home. What "
     "was in the box is my business, and I'd rather not say."),
    (RITA, "I picked my orders and left at 22:00. I didn't notice P-07, I was in a hurry."),
    (TIAGO, "I stayed late because of an update. I spent most of the night in the Office fixing "
     "a system problem."),
    (NEIDE, "Busy night. It rained a lot and I kept running around with a bucket and a mop. I "
     "don't know about any coffee maker, I didn't even know they had bought one! All I "
     "saw was a cardboard box."),
]


def add_minutes(moment_text, minutes):
    moment = datetime.strptime(moment_text, "%Y-%m-%d %H:%M") + timedelta(minutes=minutes)
    return moment.strftime("%Y-%m-%d %H:%M")


def next_day(day):
    return add_minutes(f"{day} 00:00", 24 * 60)[:10]


def generate_shifts():
    shifts = []
    for day in DAYS:
        for person, _, _, start, end in EMPLOYEES:
            if person == TIAGO and day == CASE_NIGHT:
                start, end = "14:00", "23:00"
            end_day = day if end > start else next_day(day)
            shifts.append((person, f"{day} {start}", f"{end_day} {end}"))
    return shifts


def generate_access_log(rng, shifts):
    log = []

    def visit(person, place, entry, exit_):
        log.append((person, place, "in", entry))
        log.append((person, place, "out", exit_))

    # The guard finishing the Sunday-to-Monday night shift
    log.append((OSVALDO, "Front Desk", "out", "2026-03-09 06:03"))

    for person, start, end in shifts:
        day = start[:10]
        exit_ = add_minutes(end, rng.randint(0, 4))
        if day == CASE_NIGHT:
            exit_ = {CAIO: f"{day} 23:20", RITA: f"{day} 22:02",
                     TIAGO: f"{day} 23:04"}.get(person, exit_)
        visit(person, "Front Desk", add_minutes(start, -rng.randint(0, 6)), exit_)

        for hour in range(int(start[11:13]) + 1, min(int(end[11:13]), 17)):
            if person in DAYTIME_PLACES and rng.random() < 0.6:
                entry = f"{day} {hour:02d}:{rng.randint(0, 35):02d}"
                place = rng.choice(DAYTIME_PLACES[person])
                visit(person, place, entry, add_minutes(entry, rng.randint(5, 20)))

    for day in DAYS[:4]:
        if day == CASE_NIGHT:
            for person, place, entry, exit_ in CASE_NIGHT_VISITS:
                visit(person, place, f"{day} {entry}", f"{day} {exit_}")
        else:
            for person, place, entry, exit_ in NORMAL_NIGHT:
                shift_by = rng.randint(-3, 3)
                visit(person, place, add_minutes(f"{day} {entry}", shift_by),
                      add_minutes(f"{day} {exit_}", shift_by))

    visit(MARTA, "Storeroom", f"{NEXT_DAY} 07:30", f"{NEXT_DAY} 07:38")
    return sorted((a for a in log if a[3] <= EXTRACTED_AT), key=lambda a: a[3])


def generate_deliveries(rng):
    deliveries = [
        ("Espresso coffee maker", MARTA, 9.4, "P-07", "2026-03-12 15:40", None),
        ("Crochet kit for beginners", CAIO, 0.8, "P-02", "2026-03-12 11:25",
         "2026-03-12 23:09"),
    ]
    for day in DAYS[:4]:
        for _ in range(9):
            product, weight = rng.choice(PRODUCTS)
            # P-06 to P-08 are left out: only the coffee maker was under the leak
            shelf = rng.choice(["P-01", "P-02", "P-03", "P-04", "P-05", "P-09", "P-10"])
            received = f"{day} {rng.randint(8, 15):02d}:{rng.randint(0, 59):02d}"
            picked_up = None
            if day != CASE_NIGHT and rng.random() < 0.8:
                picked_up = (f"{next_day(day)} "
                             f"{rng.randint(9, 15):02d}:{rng.randint(0, 59):02d}")
            deliveries.append((product, None, weight, shelf, received, picked_up))
    return sorted(deliveries, key=lambda e: e[4])


TICKETS = [
    (5, "Office", "Printer is feeding two sheets at a time.",
     "2026-03-09 10:12", "2026-03-09 11:05"),
    (2, "Dock", "Burnt-out light in bay 2.", "2026-03-10 08:40", "2026-03-10 14:20"),
    (11, "Break Room", "Microwave plate does not turn.", "2026-03-11 12:31", None),
    (TIAGO, "Storeroom", "Badge reader is down. Door in free mode: it opens without a badge and "
     "without logging.", "2026-03-12 22:10", "2026-03-12 22:50"),
    (NEIDE, "Storeroom", "Heavy leak over shelves P-06 to P-08. Bucket in place, the roof tile "
     "needs replacing.", "2026-03-12 22:18", None),
]


def insert(connection, table, rows):
    """Inserts the rows, numbering the ids from 1."""
    marks = ", ".join("?" * (len(rows[0]) + 1))
    connection.executemany(f"INSERT INTO {table} VALUES ({marks})",
                           [(i, *row) for i, row in enumerate(rows, 1)])


def main():
    rng = random.Random(417)
    shifts = generate_shifts()
    DATABASE.unlink(missing_ok=True)
    connection = sqlite3.connect(DATABASE)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        insert(connection, "employees", [f[1:3] for f in EMPLOYEES])
        insert(connection, "shifts", shifts)
        insert(connection, "access_log", generate_access_log(rng, shifts))
        insert(connection, "deliveries", generate_deliveries(rng))
        insert(connection, "tickets", TICKETS)
        insert(connection, "statements", STATEMENTS)
        connection.commit()
    finally:
        connection.close()
    print(f"Database created: {DATABASE}")


if __name__ == "__main__":
    main()
