"""Generates the database for Case 17.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
You only need Python, with nothing else to install. The result is always the same.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DATABASE = Path(__file__).parent / "case17.db"
SEED = 818  # a draw in which the clues are clear
PRICE = 5  # reais per coxinha
DAYS = [d for d in (date(2021, 9, 13) + timedelta(days=n) for n in range(27)) if d.weekday() != 6]  # closed on Sundays
DAY = date(2021, 10, 4)  # the day of the worldwide WhatsApp outage
CARD_MACHINE = date(2021, 9, 22)  # the day the card machine failed, used in the lesson

# Times in minutes since midnight. WhatsApp went down around 12:40 (15:40 UTC) and came back gradually, around 19:00.
LAST, RETURN = 12 * 60 + 38, 19 * 60 + 4
LEFT, CAME_BACK = 14 * 60 + 10, 15 * 60 + 5  # Nina at the dentist
STOPPED = (16 * 60 + 5, 17 * 60 + 20)  # the card machine with no connection

# channel, orders on an ordinary day, how many coxinhas people usually order
CHANNELS = [("message", 120, [2, 3, 4, 4, 5, 6]), ("phone", 12, [3, 4, 4, 5, 6]), ("counter", 70, [1, 1, 2, 2, 3])]
TRAFFIC = [1, 1, 1.05, 1.1, 1.3, 1.35]  # from Monday to Saturday


def hhmm(minute):
    return f"{minute // 60:02d}:{minute % 60:02d}"


def pick_time(rng):
    """The minute of an order, from 10:00 to 20:00, busier at lunch and in the late afternoon."""
    while True:
        minute = round(rng.choice([rng.uniform(600, 1199), rng.gauss(750, 50), rng.gauss(1050, 60)]))
        if 600 <= minute <= 1199:
            return minute


def sell(rng):
    """All the orders: (day, minute, channel, who served, coxinhas)."""
    orders = []
    for day in DAYS:
        for channel, usual, sizes in CHANNELS:
            how_many = round(usual * TRAFFIC[day.weekday()] * rng.uniform(0.96, 1.04))
            for _ in range(how_many):
                minute, coxinhas = pick_time(rng), rng.choice(sizes)
                if day == CARD_MACHINE and channel == "counter" and STOPPED[0] <= minute < STOPPED[1]:
                    continue
                if day == DAY and channel == "message" and LAST < minute < RETURN:
                    if rng.random() > 0.43:  # most people give up, and some of them call
                        continue
                    minute = min(minute + rng.randint(12, 30), 1195)
                    orders.append((day, minute, "phone", None, coxinhas))
                    continue
                orders.append((day, minute, channel, None, coxinhas))
    return sorted((d, m, c, attendant(d, m, c), q) for d, m, c, _, q in orders)


def attendant(day, minute, channel):
    """Nina looks after the cell phone and the landline, and Rui, the counter. When she is out, he does it all."""
    out = day == DAY and LEFT <= minute < CAME_BACK
    return "Rui" if channel == "counter" or out else "Nina"


def fry(rng, orders):
    """How many coxinhas were made, sold and left over each day."""
    production = []
    for day in DAYS:
        sold = sum(o[4] for o in orders if o[0] == day)
        left_over = 160 if day == DAY else 28 if day == CARD_MACHINE else rng.randint(4, 15)
        production.append((day.isoformat(), sold + left_over, sold, left_over))
    return production


LOG = [
    ("2021-09-14", "09:20", "supplier", "flour and chicken delivered"),
    ("2021-09-16", "09:05", "fryer", "oil changed"),
    ("2021-09-21", "09:15", "supplier", "flour and chicken delivered"),
    ("2021-09-22", "16:05", "card machine", "no connection"),
    ("2021-09-22", "17:20", "card machine", "connection back"),
    ("2021-09-22", "18:00", "street", "construction work began on the sidewalk"),
    ("2021-09-28", "09:25", "supplier", "flour and chicken delivered"),
    ("2021-09-30", "09:00", "fryer", "oil changed"),
    ("2021-10-04", "09:40", "shop cell phone", "plugged in, as on every day"),
    ("2021-10-04", "13:30", "card machine", "midday check: all fine"),
    ("2021-10-04", "14:10", "calendar", "Nina left for the dentist; Rui took her place"),
    ("2021-10-04", "15:00", "snack shop on the corner", "get 3, pay for 2 promotion began"),
    ("2021-10-04", "15:05", "calendar", "Nina came back"),
    ("2021-10-05", "09:20", "supplier", "flour and chicken delivered"),
]

STATEMENTS = [
    ("Dona Cotinha", "owner of the snack shop", "I was in Contagem, at my sister's house. I got back at eight in the evening and ran into 160 coxinhas in the warmer. "
     "The shop's cell phone is Nina's responsibility."),
    ("Nina", "attendant", "It has been five months, and I don't keep track of dates. About the day of the coxinhas, I only remember that I spent the afternoon answering the phone. "
     "I never leave the shop's cell phone."),
    ("Rui", "counter attendant", "At the counter, it was a day like any other. I know Nina went out for a while in the afternoon, because I took her place."),
]


def check(orders, production):
    """Makes sure each clue supports the solution."""
    def count(day, channel, a=0, b=1440):
        return sum(o[0] == day and o[2] == channel and a <= o[1] < b for o in orders)
    mondays = [d for d in DAYS if d.weekday() == 0 and d != DAY]
    times = [o[1] for o in orders if o[0] == DAY and o[2] == "message"]
    assert LAST in times and RETURN in times and not any(LAST < t < RETURN for t in times)
    assert sum(t < LAST and t >= LAST - 20 for t in times) >= 5  # the cell phone was busy until it stopped
    assert all(count(d, "message", LAST + 1, LAST + 21) >= 5 for d in mondays)
    assert count(DAY, "phone") >= 3 * max(count(d, "phone") for d in mondays)
    assert abs(count(DAY, "counter") - sum(count(d, "counter") for d in mondays) / 3) <= 4
    assert count(DAY, "phone", LEFT, CAME_BACK) >= 3
    made, sold = ({p[0]: p[i] for p in production} for i in (1, 2))
    usual = [sold[d.isoformat()] for d in mondays]
    lost = [v - sold[DAY.isoformat()] for v in usual]
    assert min(lost) > 110 and 140 <= sum(lost) / 3 <= 160 and max(usual) - min(usual) < 45
    assert abs(made[DAY.isoformat()] - sum(made[d.isoformat()] for d in mondays) / 3) < 15


def main():
    rng = random.Random(SEED)
    orders = sell(rng)
    production = fry(rng, orders)
    check(orders, production)

    DATABASE.unlink(missing_ok=True)
    database = sqlite3.connect(DATABASE)
    database.executescript("""
        CREATE TABLE orders (number INTEGER PRIMARY KEY, day TEXT, time TEXT, channel TEXT, attendant TEXT, coxinhas INTEGER, amount INTEGER);
        CREATE TABLE production (day TEXT PRIMARY KEY, made INTEGER, sold INTEGER, left_over INTEGER);
        CREATE TABLE log (day TEXT, time TEXT, source TEXT, entry TEXT);
        CREATE TABLE statements (person TEXT, role TEXT, statement TEXT);
    """)
    rows = [(n, d.isoformat(), hhmm(m), c, a, q, q * PRICE) for n, (d, m, c, a, q) in enumerate(orders, 1)]
    for table, values in (("orders", rows), ("production", production), ("log", LOG), ("statements", STATEMENTS)):
        database.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(values[0]))})", values)
    database.commit()
    database.execute("VACUUM")
    database.close()
    print("Database created: case17.db.")


if __name__ == "__main__":
    main()
