"""Generates the SQLite database for Case 02.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_database.py
You only need Python, nothing else to install. The result is always the same.
"""

import random
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).with_name("case02.db")
DAY = "2026-06-20"
REPORT_GAP = 486

SCHEMA = """
CREATE TABLE volunteers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL
);
CREATE TABLE stalls (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    manager_id INTEGER NOT NULL REFERENCES volunteers(id)
);
CREATE TABLE sales (
    id INTEGER PRIMARY KEY,
    stall_id INTEGER NOT NULL REFERENCES stalls(id),
    sold_at TEXT NOT NULL,
    amount INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('completed', 'cancelled'))
);
CREATE TABLE payments (
    id INTEGER PRIMARY KEY,
    sale_id INTEGER NOT NULL REFERENCES sales(id),
    method TEXT NOT NULL CHECK (method IN ('cash', 'pix')),
    amount INTEGER NOT NULL
);
CREATE TABLE closings (
    id INTEGER PRIMARY KEY,
    stall_id INTEGER NOT NULL UNIQUE REFERENCES stalls(id),
    cash_counted INTEGER NOT NULL,
    pix_received INTEGER NOT NULL
);
CREATE TABLE statements (
    id INTEGER PRIMARY KEY,
    volunteer_id INTEGER NOT NULL REFERENCES volunteers(id),
    text TEXT NOT NULL
);
"""

VOLUNTEERS = [
    ("Célia Duarte", "Treasurer"),
    ("Duda Martins", "Stall"),
    ("Nando Alves", "Stall"),
    ("Ivone Reis", "Stall"),
    ("Paulo Siqueira", "Stall"),
    ("Tainá Lopes", "Stall"),
    ("Rafa Moura", "Reports"),
    ("Zeca Brandão", "Sound and lighting"),
    ("Lurdes Pinho", "Decorations"),
    ("Igor Vale", "General support"),
]

# name, manager, ordinary sales (count, lowest and highest amount),
# sales paid in two parts, cancelled sales, shortfall in the cash counted
STALLS = [
    ("Pastel", 2, (58, 10, 40), [24, 30, 36, 40, 28, 32, 38, 34, 38], [10, 14], 6),
    ("Drinks", 3, (82, 6, 24), [18, 22], [14], 12),
    ("Corn", 4, (49, 8, 20), [14, 16], [], 2),
    ("Sweets", 5, (55, 4, 18), [], [10], -2),
    ("Fishing Game", 6, (38, 6, 26), [24, 26], [], 0),
]

STATEMENTS = [
    (1, "According to the report, we sold R$ 486 more than we received. I counted the cash "
     "twice and checked the Pix statement: the closing amounts are right."),
    (2, "I left at 20:00 and Igor took over for me. I sold a lot of family orders, and some "
     "people combined Pix with loose change from their pockets. The bike is second-hand, I "
     "bought it with my own money."),
    (3, "It was hectic. We were short of small bills all night, I may have given someone the "
     "wrong change."),
    (4, "When someone gave up on an order, we marked the sale as cancelled and charged nothing. "
     "That was the agreement at every stall."),
    (7, "I made the report that same Saturday, half asleep. I joined the sales with the "
     "payments so I could separate Pix from cash later. It ran without errors, so I sent it."),
    (8, "Duda showed up with a new bike on Sunday. I'm just saying."),
    (10, "I ran the pastel stall from 20:00 until the end and handed the cash drawer to Célia."),
]


def generate_sales(rng):
    """Returns (stall, time, amount, status, payments), in order of time."""
    sales = []

    def sell(stall, amount, status, payments):
        sold_at = f"{DAY} {rng.randint(16, 21):02d}:{rng.randint(0, 59):02d}"
        sales.append((stall, sold_at, amount, status, payments))

    for stall, (_, _, ordinary, split, cancelled, _) in enumerate(STALLS, 1):
        count, low, high = ordinary
        for _ in range(count):
            amount = rng.randrange(low, high + 1, 2)
            method = "pix" if rng.random() < 0.55 else "cash"
            sell(stall, amount, "completed", [(method, amount)])
        for amount in split:
            cash = rng.randrange(4, amount - 5, 2)
            sell(stall, amount, "completed",
                 [("pix", amount - cash), ("cash", cash)])
        for amount in cancelled:
            sell(stall, amount, "cancelled", [])
    return sorted(sales, key=lambda v: v[1])


def generate_closings(sales):
    closings = []
    for stall, details in enumerate(STALLS, 1):
        total = {"cash": 0, "pix": 0}
        for sale in sales:
            if sale[0] == stall:
                for method, amount in sale[4]:
                    total[method] += amount
        closings.append((stall, total["cash"] - details[5], total["pix"]))
    return closings


def insert(connection, table, rows):
    """Inserts the rows, numbering the ids from 1."""
    marks = ", ".join("?" * (len(rows[0]) + 1))
    connection.executemany(f"INSERT INTO {table} VALUES ({marks})",
                           [(i, *row) for i, row in enumerate(rows, 1)])


def verify(connection):
    """Makes sure the case adds up: the report gap must match the story."""
    reported, = connection.execute(
        "SELECT SUM(s.amount) FROM sales s LEFT JOIN payments p ON p.sale_id = s.id"
    ).fetchone()
    received, = connection.execute(
        "SELECT SUM(cash_counted + pix_received) FROM closings").fetchone()
    if reported - received != REPORT_GAP:
        raise ValueError(f"The gap came to {reported - received}, "
                         f"not {REPORT_GAP}.")


def main():
    sales = generate_sales(random.Random(486))
    payments = [(sale_id, method, amount)
                for sale_id, sale in enumerate(sales, 1)
                for method, amount in sale[4]]
    DATABASE.unlink(missing_ok=True)
    connection = sqlite3.connect(DATABASE)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        insert(connection, "volunteers", VOLUNTEERS)
        insert(connection, "stalls", [b[:2] for b in STALLS])
        insert(connection, "sales", [v[:4] for v in sales])
        insert(connection, "payments", payments)
        insert(connection, "closings", generate_closings(sales))
        insert(connection, "statements", STATEMENTS)
        verify(connection)
        connection.commit()
    finally:
        connection.close()
    print(f"Database created: {DATABASE}")


if __name__ == "__main__":
    main()
