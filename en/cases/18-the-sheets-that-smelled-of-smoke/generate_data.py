"""Generates the database for Case 18.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
You only need Python, with nothing else to install. The result is always the same.
The file official-measurement.csv doesn't come from here: it is a copy of the Queens rows in the EPA file.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DATABASE = Path(__file__).parent / "case18.db"
SEED = 5631  # a draw in which the clues are clear
DAYS = [date(2023, 6, 1) + timedelta(days=n) for n in range(38)]  # from June 1 to July 8
PRICE = 3  # dollars per piece

# The chance of an order coming back smelling of smoke. The days follow the real air quality in Queens.
USUAL = 0.010
SMOKE = {date(2023, 6, 6): 0.36, date(2023, 6, 7): 0.72, date(2023, 6, 8): 0.42,  # wildfires in Canada
         date(2023, 6, 29): 0.14, date(2023, 6, 30): 0.32, date(2023, 7, 1): 0.15,  # the smoke comes back
         date(2023, 7, 4): 0.30}  # holiday fireworks
BARBECUE = date(2023, 6, 24)  # Otis lights the charcoal: only the north line, on his side, suffers
FEWER = {date(2023, 6, 7): 0.6, date(2023, 6, 8): 0.6}  # part of the laundry went to the dryers

OTHERS = [("stain", 0.018), ("wrinkled", 0.016), ("late", 0.014)]


def wash(rng):
    """The orders hung out each day: (day, line, pieces)."""
    orders = []
    for day in DAYS:
        how_many = round(rng.uniform(56, 66) * (1.15 if day.weekday() >= 5 else 1) * FEWER.get(day, 1))
        orders += [(day, rng.choice(["north", "south"]), rng.randint(3, 10)) for _ in range(how_many)]
    return orders


def complain(rng, orders):
    """The complaints, which arrive 1 to 6 days later: (day, order, reason, refund)."""
    complaints = []
    for number, (day, line, pieces) in enumerate(orders, 1):
        chance = SMOKE.get(day, USUAL)
        if day == BARBECUE and line == "north":
            chance = 0.45
        reasons = [("smoke smell", chance)] + OTHERS
        for reason, p in reasons:
            if rng.random() < p:
                wait = rng.choice([1, 1, 2, 2, 3, 4, 5, 6])
                complaints.append((day + timedelta(days=wait), number, reason, pieces * PRICE))
                break
    return sorted(complaints)


LOG = [
    ("2023-06-07", "half of the laundry went to the dryers"),
    ("2023-06-08", "half of the laundry went to the dryers"),
    ("2023-06-10", "Otis used the electric grill on his rooftop"),
    ("2023-06-14", "we changed the brand of detergent"),
    ("2023-06-20", "machine 2 repaired"),
    ("2023-06-24", "Otis lit the charcoal grill, from 15:00 to 23:00"),
    ("2023-07-01", "Otis used the electric grill on his rooftop"),
    ("2023-07-04", "holiday; we opened as usual"),
]

STATEMENTS = [
    ("Marge Doyle", "owner of the laundry", "I've been drying laundry on this rooftop for 22 years, and it always smelled of sunshine. This summer, it smelled of barbecue. "
     "I only know one person who barbecues around here."),
    ("Otis Bell", "neighbor", "Charcoal, I lit only once, on my granddaughter's birthday. On the other days, I used the electric one. "
     "If the smoke from that day got into her sheets, I'll pay. The rest wasn't me."),
    ("Wanda Price", "counter clerk", "People complain days later, when they open the package at home. Marge writes down the day of the complaint, and that's it. "
     "I never know which line it came from."),
]


def check(orders, complaints):
    """Makes sure each clue supports the solution."""
    smoke = [orders[n - 1] for _, n, r, _ in complaints if r == "smoke smell"]
    def rate(day, line=None):
        total = [o for o in orders if o[0] == day and line in (None, o[1])]
        return sum(o[0] == day and line in (None, o[1]) for o in smoke) / len(total)
    special = [*SMOKE, BARBECUE]
    assert max(rate(d) for d in DAYS if d not in special) < 0.055
    assert min(rate(d) for d in special) > 0.10
    assert 0.10 < rate(date(2023, 6, 29)) < 0.18 and 0.26 < rate(date(2023, 6, 30)) < 0.38
    assert rate(date(2023, 6, 7)) > 0.6 and 0.25 < rate(date(2023, 7, 4)) < 0.38
    # With the smoke and the fireworks, both lines suffer alike. With the barbecue, only the north one.
    for day in SMOKE:
        assert abs(rate(day, "north") - rate(day, "south")) < 0.08
    assert 0.35 < rate(BARBECUE, "north") < 0.55 and rate(BARBECUE, "south") == 0
    assert 0.12 < rate(date(2023, 7, 1)) < 0.19 and rate(date(2023, 6, 10)) == 0
    # Marge's mistaken deduction, by the day of the complaint, can't repeat the total of any drying day.
    deduction = sum(r == "smoke smell" and date(2023, 6, 6) <= d <= date(2023, 6, 8) for d, _, r, _ in complaints)
    assert deduction not in [sum(o[0] == d for o in smoke) for d in DAYS]


def main():
    rng = random.Random(SEED)
    orders = wash(rng)
    complaints = complain(rng, orders)
    check(orders, complaints)

    DATABASE.unlink(missing_ok=True)
    database = sqlite3.connect(DATABASE)
    database.executescript("""
        CREATE TABLE orders (order_number INTEGER PRIMARY KEY, day TEXT, line TEXT, pieces INTEGER, amount INTEGER);
        CREATE TABLE complaints (complaint INTEGER PRIMARY KEY, day TEXT, order_number INTEGER, reason TEXT, refund INTEGER);
        CREATE TABLE log (day TEXT, entry TEXT);
        CREATE TABLE statements (person TEXT, role TEXT, statement TEXT);
    """)
    rows = [(n, d.isoformat(), l, p, p * PRICE) for n, (d, l, p) in enumerate(orders, 1)]
    claims = [(n, d.isoformat(), o, r, v) for n, (d, o, r, v) in enumerate(complaints, 1)]
    for table, values in (("orders", rows), ("complaints", claims), ("log", LOG), ("statements", STATEMENTS)):
        database.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(values[0]))})", values)
    database.commit()
    database.execute("VACUUM")
    database.close()
    print("Database created: case18.db.")


if __name__ == "__main__":
    main()
