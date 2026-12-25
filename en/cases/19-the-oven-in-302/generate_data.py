"""Generates the database for Case 19.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
You only need Python, with nothing else to install. The result is always the same.
The files edvaldos-table.csv and official-load.csv don't come from here: one has the real World Cup fixtures, and the other, rows from the ONS file.
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATABASE = Path(__file__).parent / "case19.db"
SEED = 302
START, DAYS = datetime(2022, 11, 7), 38  # from November 7 to December 14
STEP = timedelta(minutes=5)
LIMIT, OVEN, PUMP = 60, 5, 4  # in kW

# The consumption of an ordinary day, without the oven and the pump: (hour, kW).
CURVE = [(0, 14), (5, 11), (7, 24), (9, 22), (12, 27), (14, 23), (16, 22), (18, 32), (19, 47), (20.5, 49), (22, 33), (24, 14)]


def t(text):
    return datetime.strptime("2022-" + text, "%Y-%m-%d %H:%M")


# Brazil's matches: real kickoff, consumption at halftime (without the oven) and at the start of halftime.
MATCHES = [(t("11-24 16:00"), 63, 34), (t("11-28 13:00"), 62, 31), (t("12-02 16:00"), 64, 35),
           (t("12-05 16:00"), 27, 21), (t("12-09 12:00"), 63, 33)]
TOGETHER = t("12-05 16:00")  # the neighbors watch together, in the party room

OUTAGES = [(t("11-22 10:20"), t("11-22 10:41")),  # the elevator welding
           (t("11-24 16:52"), t("11-24 17:09")), (t("11-28 13:51"), t("11-28 14:04")),
           (t("12-02 16:53"), t("12-02 17:12")), (t("12-09 12:51"), t("12-09 13:06"))]

TRIP = ["2022-12-01", "2022-12-02", "2022-12-03", "2022-12-04"]
# On the days of Brazil's matches, orders go up, and the oven works in the morning too.
EXTRAS = [("11-24 09:30", "11-24 12:30"), ("11-28 10:30", "11-28 14:30"), ("12-05 09:30", "12-05 12:30"), ("12-09 09:30", "12-09 13:30")]
REPAIR = ["2022-11-29", "2022-11-30", "2022-12-01"]  # the pump stopped


def use():
    """When each piece of equipment was on: (equipment, turned on, turned off)."""
    uses = [("oven in 302", t(a), t(b)) for a, b in EXTRAS]
    for n in range(DAYS):
        day = START + timedelta(days=n)
        text = f"{day:%Y-%m-%d}"
        if text >= "2022-11-14" and day.weekday() != 6 and text not in TRIP + ["2022-11-28", "2022-12-09"]:
            uses.append(("oven in 302", day + timedelta(hours=16), day + timedelta(hours=18)))
        if text not in REPAIR:
            uses.append(("water pump", day + timedelta(hours=18, minutes=30), day + timedelta(hours=20)))
    return sorted(uses, key=lambda u: (u[1], u[0]))


def base(hour):
    for (a, x), (b, y) in zip(CURVE, CURVE[1:]):
        if a <= hour <= b:
            return x + (y - x) * (hour - a) / (b - a)


def measure(rng, uses):
    """The building's highest consumption every five minutes, in kW."""
    readings = []
    for n in range(DAYS * 288):
        now = START + n * STEP
        kw = base(now.hour + now.minute / 60) + rng.gauss(0, 1.1)
        for kickoff, peak, entry in MATCHES:
            m = (now - kickoff).total_seconds() / 60
            end = 165 if kickoff == t("12-09 12:00") else 110
            if -10 <= m < end:
                kw = (17 if kickoff == TOGETHER else 21) + rng.gauss(0, 0.8)
            if m == 45:
                kw = entry
            elif m == 50:
                kw = peak
            elif m in (55, 60):
                kw = peak * 0.6
            elif m == 110 or (end == 165 and m == 165):
                kw += 9
        for name, on, off in uses:
            if on <= now < off:
                kw += OVEN if name.startswith("oven") else PUMP
        if now == t("11-22 10:20"):
            kw = 64
        for went_out, came_back in OUTAGES:
            if went_out < now and now + STEP <= came_back:
                kw = 0
        readings.append((f"{now:%Y-%m-%d %H:%M}", round(kw, 1)))
    return readings


LOG = [
    ("2022-11-10", "water tank cleaned"),
    ("2022-11-14", "Tainá moved into 302"),
    ("2022-11-22", "visit from the elevator technician, from 10:00 to 11:30, with a welding machine"),
    ("2022-11-29", "the water pump went out for repair; water comes from the street until the 1st"),
    ("2022-12-01", "Tainá went away and left the key at the front desk; back on the 5th"),
    ("2022-12-05", "get-together in the party room, from 15:30 to 18:30: 74 people and one popcorn machine"),
    ("2022-12-08", "holiday"),
    ("2022-12-12", "2nd-floor hallway painted"),
]

STATEMENTS = [
    ("Seu Valter", "building manager", "I've lived here for 30 years. We didn't have a single outage in the week before she arrived. After she arrived, there were five. That's what you get with an electric oven in an old building."),
    ("Tainá", "resident of 302", "My oven draws 5 kilowatts, and I use it almost every day. If it were the oven, the power would go out almost every day. One of those times, I wasn't even in Salvador."),
    ("Edvaldo", "doorman", "When it goes out, I'm the one who goes down to turn it back on. The main breaker trips above 60 kilowatts. On an ordinary day, in the middle of the afternoon, we're at about half of that."),
    ("Dona Irene", "resident of 501", "All I know is that twice my popcorn was left raw inside the microwave. And I wasn't the only one complaining in the hallway."),
]


def check(readings, uses):
    """Makes sure each clue supports the solution."""
    kw = dict(readings)
    is_on = lambda now: any(name.startswith("oven") and a <= now < b for name, a, b in uses)
    assert [is_on(went_out) for went_out, _ in OUTAGES] == [False, True, True, False, True]
    for went_out, _ in OUTAGES:
        now = went_out - timedelta(minutes=went_out.minute % 5)
        assert kw[f"{now:%Y-%m-%d %H:%M}"] - (OVEN if is_on(went_out) else 0) > LIMIT  # it would go out even without the oven
    moments = {f"{o - timedelta(minutes=o.minute % 5):%Y-%m-%d %H:%M}" for o, _ in OUTAGES}
    assert max(v for now, v in readings if now not in moments) < 58
    assert max(v for now, v in readings if "14:10" <= now[11:] < "17:50" and now[:10] not in ("2022-11-24", "2022-12-02", "2022-12-05")) < 42


def main():
    rng = random.Random(SEED)
    uses = use()
    readings = measure(rng, uses)
    check(readings, uses)

    DATABASE.unlink(missing_ok=True)
    database = sqlite3.connect(DATABASE)
    database.executescript("""
        CREATE TABLE outages (outage INTEGER PRIMARY KEY, went_out TEXT, came_back TEXT);
        CREATE TABLE consumption (time TEXT PRIMARY KEY, kw REAL);
        CREATE TABLE usage (equipment TEXT, turned_on TEXT, turned_off TEXT);
        CREATE TABLE log (day TEXT, entry TEXT);
        CREATE TABLE statements (person TEXT, role TEXT, statement TEXT);
    """)
    outages = [(n, f"{a:%Y-%m-%d %H:%M}", f"{b:%Y-%m-%d %H:%M}") for n, (a, b) in enumerate(OUTAGES, 1)]
    rows = [(e, f"{a:%Y-%m-%d %H:%M}", f"{b:%Y-%m-%d %H:%M}") for e, a, b in uses]
    for table, values in (("outages", outages), ("consumption", readings), ("usage", rows), ("log", LOG), ("statements", STATEMENTS)):
        database.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(values[0]))})", values)
    database.commit()
    database.execute("VACUUM")
    database.close()
    print("Database created: case19.db.")


if __name__ == "__main__":
    main()
