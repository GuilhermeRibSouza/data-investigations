"""Generates the SQLite database for Case 04.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_database.py
You only need Python, nothing else to install. The result is always the same.
"""

import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATABASE = Path(__file__).with_name("case04.db")
MON, TUE, WED, THU, FRI, SAT = (f"2026-08-0{day}" for day in range(3, 9))

SCHEMA = """
CREATE TABLE employees (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    job TEXT NOT NULL
);
CREATE TABLE devices (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE changes (
    id INTEGER PRIMARY KEY,
    device_id INTEGER NOT NULL REFERENCES devices(id),
    sequence INTEGER NOT NULL,
    logged_at TEXT NOT NULL,
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    ingredient TEXT NOT NULL,
    quantity INTEGER NOT NULL
);
CREATE TABLE alarms (
    id INTEGER PRIMARY KEY,
    ring INTEGER NOT NULL,
    device_id INTEGER NOT NULL REFERENCES devices(id),
    sequence INTEGER NOT NULL,
    logged_at TEXT NOT NULL
);
CREATE TABLE stock (
    id INTEGER PRIMARY KEY,
    logged_at TEXT NOT NULL,
    ingredient TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    purpose TEXT NOT NULL
);
CREATE TABLE statements (
    id INTEGER PRIMARY KEY,
    employee_id INTEGER NOT NULL REFERENCES employees(id),
    text TEXT NOT NULL
);
"""

EMPLOYEES = [
    ("Lia Monteiro", "Owner"),
    ("Mirtes Azevedo", "Baker"),
    ("Jonas Prado", "Apprentice"),
    ("Nilo Barreto", "Oven operator"),
    ("Cida Ramos", "Counter clerk"),
]
LIA, MIRTES, JONAS, NILO, CIDA = range(1, 6)

DEVICES = [("Counter computer",), ("Kitchen tablet",), ("Oven",), ("Pantry scale",)]
COMPUTER, TABLET, OVEN, SCALE = range(1, 5)

# The tablet clock ran fast from Friday night until early Saturday
RUNNING_FAST_BY = timedelta(minutes=47)
ERROR_START, ERROR_END = f"{SAT} 00:00", f"{SAT} 07:00"

# Real times: device, moment, employee, ingredient, new quantity
CHANGES = [
    (COMPUTER, f"{MON} 09:10", MIRTES, "cassava starch", 1000),
    (COMPUTER, f"{MON} 09:11", MIRTES, "milk", 500),
    (COMPUTER, f"{MON} 09:12", MIRTES, "cheese", 350),
    (COMPUTER, f"{MON} 09:13", MIRTES, "oil", 120),
    (COMPUTER, f"{MON} 09:14", MIRTES, "salt", 25),
    (COMPUTER, f"{TUE} 10:05", MIRTES, "cheese", 400),
    (COMPUTER, f"{WED} 11:20", LIA, "salt", 22),
    (TABLET, f"{THU} 10:40", JONAS, "milk", 480),
    (COMPUTER, f"{THU} 14:15", MIRTES, "milk", 500),
    (TABLET, f"{FRI} 15:20", JONAS, "oil", 110),
    (COMPUTER, f"{FRI} 16:05", MIRTES, "salt", 20),
    (COMPUTER, f"{FRI} 16:20", MIRTES, "oil", 120),
    (TABLET, f"{SAT} 05:52", JONAS, "cassava starch", 2000),
    (TABLET, f"{SAT} 05:53", JONAS, "milk", 1000),
    (TABLET, f"{SAT} 05:54", JONAS, "cheese", 800),
    (TABLET, f"{SAT} 05:56", JONAS, "oil", 240),
    (TABLET, f"{SAT} 05:58", JONAS, "salt", 40),
    (COMPUTER, f"{SAT} 06:18", MIRTES, "salt", 80),
    (TABLET, f"{SAT} 07:48", LIA, "salt", 40),
]

ALARMS = [f"{FRI} 13:30", f"{FRI} 16:30", f"{SAT} 05:30", f"{SAT} 06:10", f"{SAT} 06:50",
          f"{SAT} 07:30", f"{SAT} 08:10"]

# Cheese bread doughs: moment, cassava starch, cheese and salt used
DOUGHS = [
    (f"{MON} 13:00", 1000, 350, 25),
    (f"{TUE} 13:00", 1000, 400, 25),
    (f"{WED} 13:00", 1000, 400, 22),
    (f"{THU} 13:00", 1000, 400, 22),
    (f"{FRI} 13:00", 1000, 400, 22),
    (f"{FRI} 17:00", 1000, 400, 20),
    (f"{SAT} 07:05", 2000, 800, 80),
    (f"{SAT} 08:02", 2000, 800, 40),
]
SALT_COUNTED = 384

STATEMENTS = [
    (LIA, "I tasted it at 07:42 and nearly cried, it was so salty. I fixed the salt on the tablet "
     "and we remade the dough in time for the contest. At 08:30, I weighed what was left in "
     f"the salt jar: {SALT_COUNTED} g."),
    (MIRTES, "I doubled the salt shortly after the second alarm of the day, as I always do, "
     "because people tend to forget. Nobody told me it was already doubled."),
    (JONAS, "I doubled the whole recipe shortly before 6, including the salt. And yes, I did tell "
     "Mirtes. The other bakery's offer has nothing to do with this."),
    (NILO, "I'm the one who weighs the ingredients, and I put in whatever the screen says. The "
     "power went out on Friday night, but the oven and the scale have batteries."),
    (CIDA, "Jonas got an offer from the bakery on the corner, which is also in the contest. I'm "
     "not saying anything, I just thought it was curious."),
]


def time_on_device(device, moment):
    if device == TABLET and ERROR_START <= moment <= ERROR_END:
        fast = datetime.strptime(moment, "%Y-%m-%d %H:%M") + RUNNING_FAST_BY
        return fast.strftime("%Y-%m-%d %H:%M")
    return moment


def number_events():
    """Counts each device's events in the real order, without relying on the clock."""
    events = [(a[0], a[1]) for a in CHANGES]
    events += [(device, moment) for moment in ALARMS
               for device in range(1, len(DEVICES) + 1)]
    count, sequence = {}, {}
    for device, moment in sorted(events, key=lambda e: e[1]):
        count[device] = count.get(device, 0) + 1
        sequence[device, moment] = count[device]
    return sequence


def generate_stock():
    movements = [(f"{MON} 08:00", "cassava starch", 15000, "restock"),
                 (f"{MON} 08:01", "cheese", 6000, "restock"),
                 (f"{MON} 08:02", "salt", 1000, "restock")]
    movements += [(f"{day} {'08:30' if day == MON else '05:40'}", "salt", -60, "french bread")
                  for day in (MON, TUE, WED, THU, FRI, SAT)]
    for moment, starch, cheese, salt in DOUGHS:
        for ingredient, quantity in (("cassava starch", starch), ("cheese", cheese), ("salt", salt)):
            movements.append((moment, ingredient, -quantity, "cheese bread"))
    return sorted(movements)


def mismatched_doughs(salt_changes):
    """Counts the doughs whose salt differs from the value in force in the recipe."""
    errors = 0
    for moment, _, _, used in DOUGHS:
        in_force = max(a for a in salt_changes if a[0] <= moment)[1]
        errors += in_force != used
    return errors


def verify():
    """Makes sure only the right correction agrees with the stock."""
    real, as_logged, all_shifted = [], [], []
    for device, moment, _, ingredient, quantity in CHANGES:
        if ingredient == "salt":
            on_device = time_on_device(device, moment)
            minus_47 = on_device
            if device == TABLET:
                minus_47 = (datetime.strptime(on_device, "%Y-%m-%d %H:%M")
                            - RUNNING_FAST_BY).strftime("%Y-%m-%d %H:%M")
            real.append((moment, quantity))
            as_logged.append((on_device, quantity))
            all_shifted.append((minus_47, quantity))
    errors = [mismatched_doughs(order) for order in (as_logged, all_shifted, real)]
    if errors != [1, 1, 0]:
        raise ValueError(f"The orders do not behave as in the story: {errors}")
    balance = sum(m[2] for m in generate_stock() if m[1] == "salt")
    if balance != SALT_COUNTED:
        raise ValueError(f"The salt balance came to {balance}, not {SALT_COUNTED}.")


def insert(connection, table, rows):
    """Inserts the rows, numbering the ids from 1."""
    marks = ", ".join("?" * (len(rows[0]) + 1))
    connection.executemany(f"INSERT INTO {table} VALUES ({marks})",
                           [(i, *row) for i, row in enumerate(rows, 1)])


def main():
    verify()
    sequence = number_events()
    changes = [(device, sequence[device, moment],
                time_on_device(device, moment), *rest)
               for device, moment, *rest in CHANGES]
    alarms = [(ring, device, sequence[device, moment],
               time_on_device(device, moment))
              for ring, moment in enumerate(ALARMS, 1)
              for device in range(1, len(DEVICES) + 1)]
    DATABASE.unlink(missing_ok=True)
    connection = sqlite3.connect(DATABASE)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        insert(connection, "employees", EMPLOYEES)
        insert(connection, "devices", DEVICES)
        insert(connection, "changes", sorted(changes, key=lambda a: a[2]))
        insert(connection, "alarms", alarms)
        insert(connection, "stock", generate_stock())
        insert(connection, "statements", STATEMENTS)
        connection.commit()
    finally:
        connection.close()
    print(f"Database created: {DATABASE}")


if __name__ == "__main__":
    main()
