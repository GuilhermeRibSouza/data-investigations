"""Generates the database for Case 20.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
You only need Python, with nothing else to install. The result is always the same.
The file reserve-measurement.csv doesn't come from here: it has rows from a real official file.
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATABASE = Path(__file__).parent / "case20.db"
SEED = 1859
OFFSET = timedelta(hours=5)  # in May, Kearney is five hours behind UTC
SHIFTS = {"morning": 7, "afternoon": 13, "night": 19}
STRIPS, POINTS = 12, range(0, 401, 50)

ANTENNA = datetime(2024, 5, 3)  # the service on tractor 2
SHIFT_CM = 18
STORM = datetime(2024, 5, 10, 15, 10), datetime(2024, 5, 11, 19, 0)  # when the GPS failed there
# After the service, tractor 2 went out less: (shift, operator).
TRACTOR_2 = {"05-03": ("afternoon", "Marcus"), "05-04": ("afternoon", "Lena"), "05-06": ("afternoon", "Cody"),
             "05-13": ("afternoon", "Lena"), "05-15": ("afternoon", "Marcus"), "05-17": ("morning", "Cody")}
RAIN = {"04-26": 21, "04-27": 14, "05-07": 18, "05-08": 6}  # days without planting, in mm

# For May 10 and 11, the schedule was written by hand: (day, shift, tractor, operator).
WEEKEND = [
    ("05-10", "morning", 1, "Marcus"), ("05-10", "morning", 3, "Lena"),
    ("05-10", "afternoon", 1, "Cody"), ("05-10", "afternoon", 2, "Lena"), ("05-10", "afternoon", 3, "Marcus"), ("05-10", "afternoon", 4, "Earl"),
    ("05-10", "night", 3, "Cody"),
    ("05-11", "morning", 1, "Cody"), ("05-11", "morning", 2, "Marcus"), ("05-11", "morning", 3, "Lena"),
    ("05-11", "afternoon", 1, "Marcus"), ("05-11", "afternoon", 3, "Cody"), ("05-11", "afternoon", 4, "Earl"),
]
MILLER = "05-16"  # the day Cody planted the field with the nests
NESTS = {4: (3, -190), 5: (6, -170), 9: (4, 200)}  # strip: (point, deviation in cm)

OWNERS = ["Abbott", "Barlow", "Carver", "Dalton", "Emery", "Foster", "Garrison", "Hobbs", "Ingram", "Jensen", "Keller",
          "Lowry", "Nolan", "Osborne", "Porter", "Quinn", "Ramsey", "Sutton", "Tucker", "Vance"]

STATEMENTS = [
    ("Ruth Hadley", "manager", "I took the time each field was finished, from the tractor log, and checked the schedule to see who was working that shift. For some, there was nobody, go figure. But Cody's name comes up more than anyone else's. And mind you, all season long, nobody told me about any change of plan."),
    ("Cody Barnes", "operator", "On Friday night, I stopped for some 35 minutes to photograph the sky. It was pink, I'd never seen anything like it. But I planted carefully before and after: the screen said everything was fine. About the Millers' field, I'd rather not talk."),
    ("Lena Fischer", "operator", "That Friday, in the middle of the afternoon, the tractor was possessed. It pulled one way, then it pulled the other. I thought the problem was me."),
    ("Marcus Webb", "operator", "On Saturday, I got tired of fighting the screen. I turned off the autopilot and finished at the wheel, like my grandpa used to."),
    ("Earl Dobbs", "operator", "My tractor is from 1978 and has no screen at all. I planted that same weekend and saw nothing strange. Not on the ground, at least."),
    ("Hank Novak", "workshop mechanic", "I worked on three tractors this season. Number 2 was filthy, and I washed all of it: what sits on top of the cab came off and went back in its place. They all left the yard driving in a straight line."),
    ("Judy Keller", "field owner", "My rows are nice and straight. It's just that, between one pass of the tractor and the next, there's a wide gap, then a narrow one, then a wide one. The whole field is like that."),
    ("Nora Miller", "daughter of field owners, age 10", "In May, there was a killdeer dragging itself around our field with a broken wing. Except it wasn't broken! Now there are eleven chicks running around."),
]


def build_schedule(rng):
    """One field per shift and tractor: (day, shift, tractor, operator)."""
    schedule = [(datetime.strptime(f"2024-{d}", "%Y-%m-%d"), s, n, o) for d, s, n, o in WEEKEND]
    day = datetime(2024, 4, 22)
    while day <= datetime(2024, 5, 18):
        text = f"{day:%m-%d}"
        if day.weekday() != 6 and text not in RAIN and text not in ("05-10", "05-11"):
            fixed = []
            if text in TRACTOR_2:
                shift, operator = TRACTOR_2[text]
                fixed = [(shift, 2, operator)]
                if operator != "Cody":
                    fixed.append(("night", rng.choice([1, 3]), "Cody"))
            if text == MILLER:
                fixed = [("morning", 1, "Cody")]
            free = [o for o in ("Marcus", "Lena", "Cody") if o not in [f[2] for f in fixed]]
            rng.shuffle(free)
            tractors = (1, 2, 3) if day < ANTENNA else (1, 3)
            slots = [(shift, n) for shift in SHIFTS for n in tractors if (shift, n) not in [f[:2] for f in fixed]]
            for operator in free:
                shift, tractor = rng.choice([s for s in slots if s[0] == "night"] if operator == "Cody" else slots)
                slots.remove((shift, tractor))
                fixed.append((shift, tractor, operator))
            schedule += [(day, shift, tractor, operator) for shift, tractor, operator in fixed]
            if day.weekday() in (1, 4):
                schedule.append((day, "afternoon", 4, "Earl"))
        day += timedelta(days=1)
    return sorted(schedule, key=lambda e: (e[0], SHIFTS[e[1]], e[2]))


def main():
    rng = random.Random(SEED)
    schedule = build_schedule(rng)
    codes = [f"F{n:02d}" for n in range(1, len(schedule) + 1)]
    rng.shuffle(codes)

    miller = next(i for i, e in enumerate(schedule) if f"{e[0]:%m-%d}" == MILLER and e[3] == "Cody")

    fields, strips, measurements = [], [], []
    keller = next(i for i, e in enumerate(schedule) if e[2] == 2 and e[0] >= ANTENNA and f"{e[0]:%m-%d}" != "05-10")
    for i, ((day, shift, tractor, operator), code) in enumerate(zip(schedule, codes)):
        now = day + timedelta(hours=SHIFTS[shift], minutes=rng.randint(8, 20))
        deviations, error = [], 0.0
        for strip in range(1, STRIPS + 1):
            if f"{day:%m-%d}" == "05-10" and shift == "night" and strip == 7:
                now += timedelta(minutes=35)  # the break to photograph the sky
            length = rng.randint(23, 25)
            manual = tractor == 4
            if operator == "Marcus" and f"{day:%m-%d}" == "05-11" and shift == "afternoon" and strip >= 8:
                manual = True
            nest = NESTS.get(strip) if i == miller else None
            if nest:
                length += 6
            failing = STORM[0] <= now < STORM[1] and not manual
            for k, point in enumerate(POINTS):
                error = 0.72 * error + rng.gauss(0, 27) if failing else 0.0
                value = error + rng.gauss(0, 5.2 if manual else 1.6)
                if tractor == 2 and day >= ANTENNA and not manual:
                    value += SHIFT_CM
                if nest:
                    value += nest[1] * {0: 1, 1: 0.55}.get(abs(k - nest[0]), 0)
                deviations.append(abs(value))
                measurements.append((code, strip, point, round(value, 1)))
            end = now + timedelta(minutes=length)
            strips.append((tractor, code, strip, f"{now + OFFSET:%Y-%m-%d %H:%M}", f"{end + OFFSET:%Y-%m-%d %H:%M}", "manual" if manual or nest else "automatic"))
            now = end + timedelta(minutes=1)
        assert now <= day + timedelta(hours=SHIFTS[shift] + 6)
        average = sum(deviations) / len(deviations)
        assert average > 11.5 or average < 7, (code, average)
        owner = "Miller" if i == miller else "Keller" if i == keller else rng.choice([o for o in OWNERS if o != "Keller"])
        fields.append((code, owner, 40, rng.randrange(360, 721, 20) if average > 10 else None))

    # The tractors sometimes send the same row again.
    strips += rng.sample(strips, 14)
    strips.sort(key=lambda s: (s[3], s[0]))

    # The schedule is written by hand, and everyone writes their own way.
    styles = [str, str, str, str.upper, str.lower, lambda name: name + " "]
    book = [(f"{d:%Y-%m-%d}", s, n, rng.choice(styles)(o)) for d, s, n, o in schedule]

    workshop = [("2024-04-29", 3, "GPS software updated"),
                ("2024-05-03", 2, "full service, from 8:00 to 11:00: oil, filters and cab wash"),
                ("2024-05-09", 1, "front tire replaced")]
    weather, day = [], datetime(2024, 4, 22)
    while day <= datetime(2024, 5, 18):
        text = f"{day:%m-%d}"
        wind = {"04-30": 58, "05-06": 63, "05-10": 17, "05-11": 14, "05-15": 55}.get(text, rng.randint(12, 40))
        weather.append((f"{day:%Y-%m-%d}", RAIN.get(text, 0), wind))
        day += timedelta(days=1)

    DATABASE.unlink(missing_ok=True)
    database = sqlite3.connect(DATABASE)
    database.executescript("""
        CREATE TABLE fields (field TEXT PRIMARY KEY, owner TEXT, acres INTEGER, discount_requested INTEGER);
        CREATE TABLE strips (tractor INTEGER, field TEXT, strip INTEGER, start_utc TEXT, end_utc TEXT, steering TEXT);
        CREATE TABLE measurements (field TEXT, strip INTEGER, point_m INTEGER, deviation_cm REAL);
        CREATE TABLE schedule (day TEXT, shift TEXT, tractor INTEGER, operator TEXT);
        CREATE TABLE workshop (day TEXT, tractor INTEGER, service TEXT);
        CREATE TABLE weather (day TEXT, rain_mm INTEGER, wind_kmh INTEGER);
        CREATE TABLE statements (person TEXT, role TEXT, statement TEXT);
    """)
    tables = {"fields": sorted(fields), "strips": strips, "measurements": sorted(measurements), "schedule": book,
              "workshop": workshop, "weather": weather, "statements": STATEMENTS}
    for table, rows in tables.items():
        database.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(rows[0]))})", rows)
    database.commit()
    database.execute("VACUUM")
    database.close()
    print("Database created: case20.db.")


if __name__ == "__main__":
    main()
