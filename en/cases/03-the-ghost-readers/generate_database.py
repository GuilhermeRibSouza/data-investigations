"""Generates the SQLite database for Case 03.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_database.py
You only need Python, nothing else to install. The result is always the same.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DATABASE = Path(__file__).with_name("case03.db")
START = date(2026, 2, 2)
SWITCH_START, SWITCH_END = date(2026, 4, 13), date(2026, 4, 17)
END = date(2026, 6, 12)
ORDINARY_LOANS = 95

SCHEMA = """
CREATE TABLE readers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    birth_year INTEGER NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    address TEXT NOT NULL
);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
);
CREATE TABLE notebook (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('checkout', 'return')),
    book_id INTEGER NOT NULL REFERENCES books(id),
    reader TEXT NOT NULL,
    phone TEXT NOT NULL
);
CREATE TABLE system (
    id INTEGER PRIMARY KEY,
    date TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('checkout', 'return')),
    book_id INTEGER NOT NULL REFERENCES books(id),
    reader TEXT NOT NULL,
    phone TEXT NOT NULL
);
CREATE TABLE outstanding (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books(id),
    reader TEXT NOT NULL,
    checked_out TEXT NOT NULL
);
CREATE TABLE statements (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    text TEXT NOT NULL
);
"""

READERS = [
    ("Adilson Freitas", 1971, "3344-2187", "Rua do Sol, 15"),
    ("Bianca Torres", 1994, "99812-4410", "Rua das Palmeiras, 230"),
    ("Aurora Lins", 1948, "3344-1020", "Rua das Palmeiras, 12"),
    ("Cristina Vale", 1985, "99754-3098", "Travessa do Poço, 7"),
    ("Damião Costa", 1962, "3344-7751", "Rua da Estação, 88"),
    ("Elisa Prates", 2001, "99630-1275", "Rua do Sol, 102"),
    ("Fabrício Nogueira", 1979, "99741-8820", "Rua da Estação, 41"),
    ("Gilda Moreno", 1955, "3344-6093", "Rua das Palmeiras, 77"),
    ("Heitor Campos", 2008, "99518-3342", "Rua Nova, 9"),
    ("Irene Bastos", 1967, "3344-5518", "Travessa do Poço, 22"),
    ("Joana Teles", 1990, "99887-6121", "Rua Nova, 134"),
    ("Kleber Assis", 1983, "99602-7745", "Rua da Estação, 160"),
    ("Aurora Lins", 2009, "99871-5566", "Rua do Sol, 48"),
    ("Laura Pimentel", 1998, "99439-2087", "Rua Nova, 51"),
    ("Mauro Quintela", 1959, "3344-8864", "Rua do Sol, 73"),
    ("Noemi Falcão", 1976, "99725-1903", "Rua das Palmeiras, 145"),
    ("Olga Bittencourt", 1951, "3344-3479", "Travessa do Poço, 3"),
    ("Pedro Sales", 2004, "99566-9018", "Rua da Estação, 12"),
    ("Renata Coelho", 1988, "99810-5537", "Rua Nova, 87"),
    ("Samuel Dutra", 1973, "3344-9206", "Rua do Sol, 191"),
]
OLDER, YOUNGER = 3, 13

BOOKS = [
    "The Fourth-Floor Window", "The Clock That Ran Backwards", "Recipes for Rainy Days",
    "The Island of Umbrellas", "Letters to a Penguin", "The Last Tram of the Night",
    "A Brief History of Buttons", "The Girl and the Lighthouse", "Twelve Ways to Miss a Train",
    "The Wind Gardener", "Tales from the Bottom of the Drawer", "The Map of Nameless Streets",
    "The Neighbor in 302", "How to Talk to Cats", "The Silence of Bicycles",
    "Memoirs of a Kettle", "The Tuesday Society", "Sand in the Shoes",
    "The Punctuation Thief", "An Orchestra in the Backyard", "Dona Clara's Winter",
    "A Practical Guide to Clouds", "The Sunken Library", "The Man Who Collected Echoes",
    "Guava Paste Afternoons", "The Mystery of the Left Glove", "Paper Ships",
    "The Star Seamstress", "The Eleven-Fifteen Train", "A Little Treatise on Laziness",
    "The House of Seven Leaks", "A Dictionary of Misplaced Words", "Alphabet Soup",
    "The Case of the Vanished Cake", "August Lanterns", "The Owl Who Wore Glasses",
    "Nearly Every Morning", "Uncle Anselmo's Trunk", "Ghosts for Beginners",
    "The Last Page",
]

# The four "ghost" spellings and the name as it is in the registry
UPPERCASE, LEADING_SPACE, INVERTED, DOUBLE_SPACE, CORRECT = (
    "AURORA LINS", " Aurora Lins", "Lins, Aurora", "Aurora  Lins", "Aurora Lins")

# book, reader, (where, spelling, day) of the checkout and of the return
DIFFERENT_SPELLING = [
    (31, OLDER, ("notebook", UPPERCASE, date(2026, 4, 14)), ("system", CORRECT, date(2026, 4, 27))),
    (6, OLDER, ("notebook", INVERTED, date(2026, 4, 16)), ("system", CORRECT, date(2026, 4, 29))),
    (16, OLDER, ("notebook", UPPERCASE, date(2026, 2, 19)), ("notebook", INVERTED, date(2026, 3, 3))),
    (21, OLDER, ("notebook", INVERTED, date(2026, 2, 23)), ("notebook", CORRECT, date(2026, 3, 6))),
    (14, YOUNGER, ("notebook", DOUBLE_SPACE, date(2026, 3, 17)),
     ("notebook", UPPERCASE, date(2026, 3, 30))),
    (26, OLDER, ("notebook", LEADING_SPACE, date(2026, 3, 24)), ("notebook", CORRECT, date(2026, 4, 7))),
    (17, OLDER, ("system", INVERTED, date(2026, 5, 5)), ("system", CORRECT, date(2026, 5, 18))),
    (36, YOUNGER, ("system", DOUBLE_SPACE, date(2026, 5, 11)),
     ("system", UPPERCASE, date(2026, 5, 22))),
]
SWAPPED_DATE = [
    (3, OLDER, ("notebook", UPPERCASE, date(2026, 3, 4)), ("notebook", UPPERCASE, date(2026, 3, 16))),
    (25, OLDER, ("notebook", INVERTED, date(2026, 3, 5)), ("notebook", INVERTED, date(2026, 3, 18))),
    (34, OLDER, ("notebook", LEADING_SPACE, date(2026, 3, 9)),
     ("notebook", LEADING_SPACE, date(2026, 3, 20))),
]
TRULY_OUTSTANDING = [(39, YOUNGER, ("system", UPPERCASE, date(2026, 5, 22)), None)]
# Checkouts from the switchover week also entered in the system
DUPLICATED = [
    (31, OLDER, ("system", LEADING_SPACE, date(2026, 4, 14))),
    (6, OLDER, ("system", DOUBLE_SPACE, date(2026, 4, 16))),
]
TOTAL_OUTSTANDING = 14

STATEMENTS = [
    ("Lúcia Amaral", "Coordinator",
     "We switched from the notebook to the system between April 13 and 17. That week was "
     "confusing: some checkouts may have been written down in both."),
    ("Otávio Reis", "Volunteer",
     "I typed up the whole notebook in two nights, copying each name exactly as it was. I do "
     "collect old books, yes, but I buy all of them second-hand and keep the receipts."),
    ("Tereza Pinto", "Front desk clerk",
     "Everyone at the desk wrote in their own way: capital letters, last name first... But we "
     "always checked the phone number, because that's how we chase people up."),
    ("Benício Rocha", "System support",
     "The program read the notebook's dates on its own. It's foreign software, but it didn't "
     "give any warning."),
    ("Aurora Lins", "Reader",
     "I returned every book I borrowed! A ghost, me? Only from reading so many mysteries."),
    ("Zoé Martins", "Volunteer",
     "The bookcase at Otávio's house is huge. That's all I'm saying."),
]


def imported_date(where, day):
    """Imitates the program: in the notebook, reads the month before the day when possible."""
    if where == "notebook" and day.day <= 12:
        return date(day.year, day.day, day.month)
    return day


def is_weekday(day):
    return day.weekday() < 5


def choose_record(rng, day):
    if day < SWITCH_START:
        return "notebook"
    if day > SWITCH_END:
        return "system"
    return rng.choice(["notebook", "system"])


def generate_movements(rng):
    """Returns (where, day, type, book, name as written, phone)."""
    movements = []
    busy = {book: [] for book in range(1, len(BOOKS) + 1)}
    already_read = set()

    def record(kind, book, reader, entry):
        where, name, day = entry
        movements.append((where, day, kind, book, name, READERS[reader - 1][2]))

    for book, reader, checkout, returned in (
            DIFFERENT_SPELLING + SWAPPED_DATE + TRULY_OUTSTANDING):
        record("checkout", book, reader, checkout)
        if returned:
            record("return", book, reader, returned)
        busy[book].append((checkout[2], returned[2] if returned else END))
        already_read.add((book, READERS[reader - 1][0]))
    for book, reader, checkout in DUPLICATED:
        record("checkout", book, reader, checkout)

    done = 0
    while done < ORDINARY_LOANS:
        book = rng.randint(1, len(BOOKS))
        reader = rng.randint(1, len(READERS))
        name = READERS[reader - 1][0]
        out_day = START + timedelta(days=rng.randint(0, (END - START).days - 5))
        back_day = out_day + timedelta(days=rng.randint(4, 14))
        if (back_day > END or not is_weekday(out_day) or not is_weekday(back_day)
            or (book, name) in already_read):
            continue
        if any(out_day <= end and back_day >= start for start, end in busy[book]):
            continue  # there is only one copy of each book
        out_where, back_where = (choose_record(rng, d) for d in (out_day, back_day))
        if imported_date(back_where, back_day) < imported_date(out_where, out_day):
            continue  # it would become an outstanding loan outside the story
        record("checkout", book, reader, (out_where, name, out_day))
        record("return", book, reader, (back_where, name, back_day))
        busy[book].append((out_day, back_day))
        already_read.add((book, name))
        done += 1
    return sorted(movements, key=lambda m: (m[1], m[3], m[2]))


def generate_outstanding(movements):
    """Applies the report rule: same book, identical name, returned on that date or later."""
    returns = [(book, name, imported_date(where, day))
               for where, day, kind, book, name, _ in movements if kind == "return"]
    outstanding = []
    for where, day, kind, book, name, _ in movements:
        read_as = imported_date(where, day)
        if kind == "checkout" and not any(
                d[0] == book and d[1] == name and d[2] >= read_as for d in returns):
            outstanding.append((book, name, read_as.isoformat()))
    registered = {reader[0] for reader in READERS}
    if len(outstanding) != TOTAL_OUTSTANDING or any(p[1] in registered for p in outstanding):
        raise ValueError(f"The report does not match the story: {outstanding}")
    return sorted(outstanding, key=lambda p: p[2])


def insert(connection, table, rows):
    """Inserts the rows, numbering the ids from 1."""
    marks = ", ".join("?" * (len(rows[0]) + 1))
    connection.executemany(f"INSERT INTO {table} VALUES ({marks})",
                           [(i, *row) for i, row in enumerate(rows, 1)])


def main():
    movements = generate_movements(random.Random(14))
    DATABASE.unlink(missing_ok=True)
    connection = sqlite3.connect(DATABASE)
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)
        insert(connection, "readers", READERS)
        insert(connection, "books", [(title,) for title in BOOKS])
        insert(connection, "notebook", [(m[1].strftime("%d/%m/%Y"), *m[2:])
                                        for m in movements if m[0] == "notebook"])
        insert(connection, "system", [(m[1].isoformat(), *m[2:])
                                      for m in movements if m[0] == "system"])
        insert(connection, "outstanding", generate_outstanding(movements))
        insert(connection, "statements", STATEMENTS)
        connection.commit()
    finally:
        connection.close()
    print(f"Database created: {DATABASE}")


if __name__ == "__main__":
    main()
