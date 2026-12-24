"""Generates the files for Case 07.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_data.py
You only need Python, nothing else to install. The result is always the same.
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent
START, END = date(2026, 8, 4), date(2026, 9, 27)
NEW_SYSTEM = date(2026, 9, 1)
CLOSED = 0  # the restaurant doesn't open on Mondays
TAX = 0.07
SERVICE_CHARGE = 0.18
LARGE_PARTY = 6

# server: (usual tip, chance of serving a large party, chance of using the back room)
SERVERS = {
    "Carol": (0.182, 0.03, 0.12),
    "Dana": (0.187, 0.03, 0.12),
    "Lívia": (0.198, 0.27, 0.55),
    "Marcus": (0.179, 0.03, 0.12),
    "Pete": (0.176, 0.03, 0.12),
}

# table: (room, seats)
TABLES = {
    1: ("front", 2), 2: ("front", 2), 3: ("front", 4), 4: ("front", 4), 5: ("front", 4),
    6: ("front", 4), 7: ("front", 4), 8: ("front", 4), 9: ("front", 10),
    10: ("back", 4), 11: ("back", 4), 12: ("back", 4), 13: ("back", 10), 14: ("back", 10),
}

STATEMENTS = [
    ("Walt Brennan", "manager",
     "Lívia trained half of this staff. If the report says customers are tired of her, I want to "
     "see the math. What a customer pays for service belongs to whoever served them: that has "
     "always been the house rule."),
    ("Lívia Duarte", "server",
     "Customers hug me, ask about my family and, at the end of the month, a piece of paper says "
     "they don't like me anymore. I've been here for 20 years. Maybe it's time to stop. But "
     "before I decide, I want to see the checks, one by one."),
    ("Carol Jenkins", "server",
     "Some people pay in cash and leave the tip on the table. That never goes through the "
     "register. Maybe Lívia's customers started paying that way."),
    ("Dana Whitfield", "server",
     "When a large party comes in, they ask for Lívia. One family waited half an hour to be "
     "served by her."),
    ("Marcus Reed", "server",
     "They painted the back room at the end of August, and it came out kind of dark. Lívia works "
     "back there a lot. Customers who can't see their plate don't leave a good tip."),
    ("Pete Kowalski", "server",
     "The new register system went live on September 1. It's a beauty: it works everything out by "
     "itself."),
    ("Joan Miller", "customer",
     "We had my mother's birthday there in September, with the whole family. Lívia was a "
     "sweetheart, as always. The check came with everything included, which was handy."),
]


def money(value):
    return round(value + 1e-9, 2)


def choose_table(rng, party_size, back_chance):
    room = "back" if rng.random() < back_chance else "front"
    options = [t for t, (r, seats) in TABLES.items()
               if r == room and seats >= party_size and (party_size > 4 or seats <= 4)]
    return rng.choice(options)


def generate_checks(rng):
    checks = []
    day = START
    while day <= END:
        if day.weekday() != CLOSED:
            today = []
            for name, (usual, large_chance, back_chance) in SERVERS.items():
                if rng.random() < 0.15:
                    continue  # day off
                for _ in range(rng.randint(4, 7)):
                    large = rng.random() < large_chance
                    party_size = (rng.choice([6, 6, 7, 8, 8, 9, 10]) if large
                                  else rng.choice([1, 2, 2, 2, 3, 3, 4, 4, 5]))
                    table = choose_table(rng, party_size, back_chance)
                    subtotal = money(sum(rng.uniform(11, 24) for _ in range(party_size)))
                    charged = large and day >= NEW_SYSTEM
                    service_charge = money(subtotal * SERVICE_CHARGE) if charged else 0.0
                    payment = "cash" if rng.random() < 0.2 else "card"
                    if payment == "cash":
                        tip = None  # it never goes through the register
                    elif charged:
                        extra = rng.uniform(0.02, 0.05) if rng.random() < 0.2 else 0
                        tip = money(subtotal * extra)
                    else:
                        share = min(max(rng.gauss(usual, 0.025), 0.10), 0.28)
                        tip = money(subtotal * share)
                    today.append((day.isoformat(), name, table, party_size, subtotal,
                                  money(subtotal * TAX), service_charge, tip, payment))
            rng.shuffle(today)
            checks += today
        day += timedelta(days=1)
    return checks


def percentage(checks, with_service=False):
    """Tips over subtotals, using only checks paid by card, as in the report."""
    card = [c for c in checks if c[8] == "card"]
    paid = sum(c[7] + (c[6] if with_service else 0) for c in card)
    return 100 * paid / sum(c[4] for c in card)


def in_month(checks, name, month):
    return [c for c in checks if c[1] == name and c[0][5:7] == month]


def generate_report(checks):
    return [(name, *(round(percentage(in_month(checks, name, month)), 1)
                     for month in ("08", "09")))
            for name in SERVERS]


def verify(checks):
    """Makes sure the data supports the solution and rules out the other explanations."""
    report = {name: (august, september) for name, august, september in generate_report(checks)}
    assert report["Lívia"][0] > 19 and 8 <= report["Lívia"][1] <= 11
    for name, (august, september) in report.items():
        assert 17 <= august <= 21, name
        if name != "Lívia":
            assert september > 14, name
        # With the service charge, September goes back to normal for everyone.
        corrected = percentage(in_month(checks, name, "09"), with_service=True)
        assert abs(corrected - august) < 1.5, (name, august, corrected)
        # Lívia has the highest percentage in both months once the service charge counts.
        if name != "Lívia":
            assert august < report["Lívia"][0], name
            assert corrected < percentage(in_month(checks, "Lívia", "09"), with_service=True), name

    # The service charge appears for every large party in September, and only for them.
    for c in checks:
        assert (c[6] > 0) == (c[3] >= LARGE_PARTY and c[0] >= "2026-09-01")
        assert (c[7] is None) == (c[8] == "cash")

    # The data shows that the limit is six: there are parties of five, with normal tips.
    of_five = [c for c in checks if c[0] >= "2026-09-01" and c[3] == 5]
    assert len(of_five) >= 15 and 16 < percentage(of_five) < 21, len(of_five)
    assert any(c[3] == LARGE_PARTY and c[6] > 0 for c in checks)

    # Large parties ask for Lívia: each month, she serves more than her coworkers combined.
    for month in ("08", "09"):
        large = [c[1] for c in checks if c[0][5:7] == month and c[3] >= LARGE_PARTY]
        assert large.count("Lívia") > len(large) / 2, month

    # Lívia's business didn't drop, and the use of cash didn't rise.
    before, after = in_month(checks, "Lívia", "08"), in_month(checks, "Lívia", "09")
    assert abs(len(before) - len(after)) <= 12
    in_cash = [100 * sum(c[8] == "cash" for c in p) / len(p) for p in (before, after)]
    assert abs(in_cash[0] - in_cash[1]) < 5, in_cash

    # The room doesn't explain it: in September, small parties tip normally in both.
    september = [c for c in checks if c[0] >= "2026-09-01"]
    for room in ("front", "back"):
        small = [c for c in september if TABLES[c[2]][0] == room and c[3] < LARGE_PARTY]
        large = [c for c in september if TABLES[c[2]][0] == room and c[3] >= LARGE_PARTY]
        assert 17 < percentage(small) < 21
        assert percentage(large) < 3 and len(large) >= 6, (room, len(large))


def save(name, header, rows):
    with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    checks = generate_checks(random.Random(2066))
    verify(checks)
    save("checks.csv", ["check", "date", "server", "table", "party_size", "subtotal", "tax",
                        "service_charge", "tip", "payment"],
         [(i, *c) for i, c in enumerate(checks, 1)])
    save("tables.csv", ["table", "room", "seats"],
         [(table, *data) for table, data in TABLES.items()])
    save("report.csv", ["server", "august", "september"], generate_report(checks))
    save("statements.csv", ["name", "role", "text"], STATEMENTS)
    print("Files created: checks.csv, tables.csv, report.csv and statements.csv")


if __name__ == "__main__":
    main()
