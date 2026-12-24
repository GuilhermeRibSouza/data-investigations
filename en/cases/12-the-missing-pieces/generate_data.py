"""Generates the files for Case 12.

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
START, END = date(2027, 1, 5), date(2027, 3, 28)  # twelve weeks, Tuesday to Sunday
CAT_AWAY = (date(2027, 2, 15), date(2027, 2, 28))  # Bispo stayed home, with a hurt paw
SOFA_TABLE = "T4"
CAT_CHANCE = 0.6  # of knocking small pieces off the sofa table
COMMON_CHANCE = 0.015  # of someone losing a piece, at any table
NOT_FOUND = 3  # pieces that Bispo hid too well
SEED = 41  # a draw in which the four servers end up similar

# code: (name, piece size, minutes per game, demand)
GAMES = {
    "G01": ("Pocket Castles", "small", 40, 13), "G02": ("Dice Dash", "small", 25, 12),
    "G03": ("Tiny Farm", "small", 60, 11), "G04": ("Islands and Ships", "small", 75, 9),
    "G05": ("Checkers", "medium", 20, 9), "G06": ("Dominoes", "medium", 25, 8),
    "G07": ("Nine Men's Morris", "medium", 15, 6), "G08": ("Chess", "medium", 45, 17),
    "G09": ("Giant Cards", "large", 20, 6), "G10": ("Wooden Letters", "large", 50, 7),
    "G11": ("City Puzzle", "large", 95, 4), "G12": ("Block Tower", "large", 15, 14),
}
# code: (name, position, seats, demand)
TABLES = {
    "T1": ("Table 1", "window", 4, 20), "T2": ("Table 2", "counter", 2, 10), "T3": ("Table 3", "center", 6, 18),
    "T4": ("Table 4", "sofa", 5, 21), "T5": ("Table 5", "hallway", 4, 14), "T6": ("Table 6", "back", 6, 17),
}
# code: (name, shift, share of the loans)
SERVERS = {
    "S1": ("Igor", "afternoon", 18), "S2": ("Lúcia", "evening", 13), "S3": ("Marisa", "afternoon", 23),
    "S4": ("Theo", "afternoon and evening", 46),
}


def draw(rng, options):
    return rng.choices(list(options), [row[-1] for row in options.values()])[0]


def generate(rng):
    """Returns the loans and the pieces Bispo took from each game."""
    rows, by_cat = [], Counter()
    day = START
    while day <= END:
        if day.weekday() != 0:  # closed on Mondays
            busy = rng.randint(17, 24) if day.weekday() >= 4 else rng.randint(10, 15)
            for _ in range(busy):
                game, table, server = draw(rng, GAMES), draw(rng, TABLES), draw(rng, SERVERS)
                minutes = round(GAMES[game][2] * rng.uniform(0.7, 1.4))
                pieces = 1 if rng.random() < COMMON_CHANCE else 0
                cat = not CAT_AWAY[0] <= day <= CAT_AWAY[1]
                if cat and table == SOFA_TABLE and GAMES[game][1] == "small" and rng.random() < CAT_CHANCE:
                    taken = rng.randint(1, 3)
                    pieces += taken
                    by_cat[game] += taken
                rows.append((day, game, table, server, rng.randint(2, TABLES[table][2]), minutes, pieces))
        day += timedelta(days=1)
    return rows, by_cat


def per_hundred(rows):
    return 100 * sum(x[6] for x in rows) / len(rows)


def check(rows):
    """Makes sure every clue supports the solution and that Theo can be cleared."""
    total = per_hundred(rows)

    # Theo leads the total by a mile, but not the ratio.
    losses, rates = Counter(), {}
    for code in SERVERS:
        own = [x for x in rows if x[3] == code]
        losses[code], rates[code] = sum(x[6] for x in own), per_hundred(own)
    assert losses["S4"] > 1.7 * max(losses[c] for c in SERVERS if c != "S4")
    assert max(rates.values()) - min(rates.values()) < 1.6 and max(rates, key=rates.get) != "S4", rates

    # Only the small pieces, and only at the sofa table.
    def is_small(x):
        return GAMES[x[1]][1] == "small"

    def at_sofa(x):
        return x[2] == SOFA_TABLE

    assert per_hundred([x for x in rows if is_small(x) and at_sofa(x)]) > 6 * total
    assert per_hundred([x for x in rows if is_small(x) and not at_sofa(x)]) < 3
    assert per_hundred([x for x in rows if not is_small(x) and at_sofa(x)]) < 3

    # Without Bispo, the sofa table is like the others.
    away = [x for x in rows if CAT_AWAY[0] <= x[0] <= CAT_AWAY[1] and at_sofa(x)]
    assert sum(is_small(x) for x in away) >= 12 and sum(x[6] for x in away) == 0


def main():
    rows, by_cat = generate(random.Random(SEED))
    check(rows)

    def save(name, header, data):
        with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(data)

    save("loans.csv", ["loan", "date", "game", "table", "server", "people", "minutes", "missing_pieces"],
           [(f"L{n:04d}", *row) for n, row in enumerate(rows, 1)])
    save("games.csv", ["game_code", "game_name", "piece_size"], [(c, j[0], j[1]) for c, j in GAMES.items()])
    save("tables.csv", ["table_code", "table_name", "position", "seats"], [(c, *m[:3]) for c, m in TABLES.items()])
    save("servers.csv", ["server_code", "server_name", "shift"],
           [(c, *a[:2]) for c, a in SERVERS.items()])

    found = by_cat.copy()
    for game, _ in by_cat.most_common(NOT_FOUND):
        found[game] -= 1
    listing = "\n".join(f"- {GAMES[game][0]}: {n}" for game, n in sorted(found.items()))
    (FOLDER / "envelope.txt").write_text(
        "NOTE FROM DALVA, March 30, 2027\n\n"
        "I took your advice and moved the sofa at Table 4. Under it, in a nest made\n"
        "of a napkin and a lot of gray fur, I found game pieces:\n\n"
        f"{listing}\n\nTotal: {found.total()} pieces.\n\n"
        "Bispo watched it all from the top of the counter, deeply offended.\n", encoding="utf-8", newline="\n")
    print("Files created: loans.csv, games.csv, tables.csv, servers.csv and envelope.txt.")


if __name__ == "__main__":
    main()
