"""Generates the database for Case 16.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
You only need Python, with nothing else to install. The result is always the same.
"""

import math
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

DATABASE = Path(__file__).parent / "case16.db"
DAYS = ["2024-04-05", "2024-04-06", "2024-04-07", "2024-04-08"]
LATITUDE, LONGITUDE, TIME_ZONE = 39.1653, -86.5264, -4  # Bloomington, Indiana, on daylight saving time
LIMIT = 50  # lux: below this in two readings in a row, the door closes
SEED = 1  # a draw in which the clues are clear

# Real times of the eclipse in Bloomington, according to the United States Naval Observatory.
START, DARK, MIDDLE, BRIGHT, END = (datetime(2024, 4, 8, *h) for h in
                                    ((13, 49, 7), (15, 4, 46), (15, 6, 48), (15, 8, 51), (16, 22, 24)))
MOON = 1.0546  # size of the Moon in the sky, compared to the Sun, that results in these times

# sensor, place, what it is for, how much of the light from the sky reaches it
SENSORS = [("S1", "henhouse", "opens and closes the hens' door", 0.35), ("S2", "gate", "turns on the stand's sign", 0.9),
           ("S3", "greenhouse", "turns on the seedling lamps", 0.6), ("S4", "porch", "turns on the house light", 0.2)]
CLEANING = (datetime(2024, 4, 6, 10, 10), datetime(2024, 4, 6, 10, 14))  # Ellen covers sensor S1 with a cloth


def sun_height(when):
    """The height of the Sun in the sky, in degrees, from an approximate formula."""
    day = when.timetuple().tm_yday
    g = 2 * math.pi / 365 * (day - 1 + (when.hour - 12) / 24)
    equation = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                         - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    declination = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
                   + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    minutes = when.hour * 60 + when.minute + equation + 4 * LONGITUDE - 60 * TIME_ZONE
    angle = math.radians(minutes / 4 - 180)
    lat = math.radians(LATITUDE)
    return math.degrees(math.asin(math.sin(lat) * math.sin(declination) + math.cos(lat) * math.cos(declination) * math.cos(angle)))


def uncovered_sun(when):
    """How much of the Sun the Moon leaves in sight, from 0 to 1."""
    if not START < when < END:
        return 1
    if DARK <= when <= BRIGHT:
        return 0
    if when < DARK:
        step = (DARK - when) / (DARK - START)
    else:
        step = (when - BRIGHT) / (END - BRIGHT)
    d = (MOON - 1) + 2 * step  # distance between the centers, with the Sun's radius equal to 1
    a = math.acos((d * d + 1 - MOON * MOON) / (2 * d))
    b = math.acos((d * d + MOON * MOON - 1) / (2 * d * MOON))
    covered = a - math.sin(2 * a) / 2 + MOON * MOON * (b - math.sin(2 * b) / 2)
    return max(0, 1 - covered / math.pi)


def clouds(rng, day):
    """How much light gets through the clouds, minute by minute. Each day's weather follows the city's real records."""
    target = {"2024-04-05": lambda h: 0.28 if h < 11.5 else 0.45, "2024-04-06": lambda h: 1,
              "2024-04-07": lambda h: 1 if h < 11 else 0.55 if h < 17 else 0.8, "2024-04-08": lambda h: 0.5 if h < 10.5 else 1}[day]
    value, output = target(6), []
    for n in range(901):
        center = target(6 + n / 60)
        noise = 0.03 if center < 1 else 0.004
        value = min(1, max(0.15, value + (center - value) * 0.08 + rng.gauss(0, noise)))
        output.append(value)
    return output


def measure(rng):
    """The light readings, one per minute, from 06:00 to 21:00: (day, time, sensor, lux)."""
    light = []
    for day in DAYS:
        passes = clouds(rng, day)
        for n in range(901):
            when = datetime.fromisoformat(day) + timedelta(hours=6, minutes=n)
            sun = sun_height(when)
            sky = 400 + 105000 * math.sin(math.radians(sun)) ** 1.15 * passes[n] if sun > 0 else 400 * 10 ** (sun * 0.345)
            sky *= max(uncovered_sun(when), 0.00012)
            for sensor, _, _, share in SENSORS:
                lux = sky * share * rng.uniform(0.97, 1.03)
                if sensor == "S1" and CLEANING[0] <= when <= CLEANING[1]:
                    lux = rng.uniform(1, 6)
                light.append((day, f"{when:%H:%M}", sensor, round(lux)))
    return light


def happen(rng, light):
    """What the devices recorded: the door obeys sensor S1, and the rooster obeys the light."""
    events, is_open = [], False
    readings = [(day, time, lux) for day, time, sensor, lux in light if sensor == "S1"]
    for before, now in zip(readings, readings[1:]):
        day, time = now[:2]
        if day != before[0]:
            continue
        daytime = "09:00" < time < "18:00"
        if is_open and max(before[2], now[2]) < LIMIT:
            is_open = False
            outside = 9 if day == DAYS[3] and daytime else 2 if daytime else 0
            events.append((day, time, "door", "closed", f"hens left outside: {outside}"))
            if daytime:
                events.append((day, time, "app", "alert", "low light during the day; likely cause: someone covered the sensor"))
        elif not is_open and min(before[2], now[2]) >= LIMIT:
            is_open = True
            events.append((day, time, "door", "opened", ""))
            crow = datetime.fromisoformat(f"{day} {time}") + timedelta(minutes=rng.randint(1, 3))
            if not (day == DAYS[1] and daytime):
                events.append((day, f"{crow:%H:%M}", "microphone", "rooster crowed", ""))
    events.append((DAYS[1], "10:09", "app", "sensor S1 cleaning", "logged by Ellen"))
    return sorted(events)


def sell(rng):
    """The sales at the gate stand, from 10:00 to 18:00."""
    sales = []
    for day, how_many in zip(DAYS, (7, 19, 16, 74)):
        minutes = set()
        while len(minutes) < how_many:
            n = rng.randint(0, 479) if day != DAYS[3] else round(rng.triangular(0, 479, 225))
            if day != DAYS[3] or not 297 < n < 317:  # from 14:58 to 15:16, nobody bought anything
                minutes.add(n)
        for n in sorted(minutes):
            product, price = rng.choices([("lemonade", 3), ("cookie", 2), ("eggs (dozen)", 5)], [6, 3, 2])[0]
            quantity = rng.choice([1, 1, 2, 2, 3] if day == DAYS[3] else [1, 1, 1, 2])
            sales.append((day, f"{10 + n // 60:02d}:{n % 60:02d}", product, quantity, quantity * price))
    return sales


STATEMENTS = [
    ("Ellen Carver", "owner of the farm", "I was on a plane, coming back from Lisbon. I landed at night, and the first thing I read was the alert. There was only one person on the farm."),
    ("Wes Tanner", "farmhand, 16", "I didn't touch the sensor. I was at the gate all afternoon. At that hour, nobody was looking at the henhouse, and neither was I."),
    ("Doris Hale", "neighbor", "Traffic on the road was crazy from early on. Around three, I heard the rooster crow and laughed to myself."),
]


def check(light, events, sales):
    """Makes sure each clue supports the solution."""
    lux = {(d, t, s): x for d, t, s, x in light}
    door = [(d, t, e) for d, t, a, e, _ in events if a == "door"]
    assert [x for x in door if x[0] == DAYS[3]][1:3] == [(DAYS[3], "15:06", "closed"), (DAYS[3], "15:11", "opened")]
    assert [x for x in door if x[0] == DAYS[1]][1:3] == [(DAYS[1], "10:11", "closed"), (DAYS[1], "10:16", "opened")]
    assert [sum(x[0] == d for x in door) for d in DAYS] == [2, 4, 2, 4]
    # On April 8, all four sensors go dark together. During the cleaning, only S1 does.
    assert max(lux[DAYS[3], t, s] for t in ("15:05", "15:06", "15:07", "15:08") for s in ("S1", "S2", "S3", "S4")) < 15
    assert min(lux[DAYS[1], "10:12", s] for s in ("S2", "S3", "S4")) > 8000 > 6 >= lux[DAYS[1], "10:12", "S1"]
    # The drop is gradual on April 8, and the clouds never come close to it.
    assert lux[DAYS[3], "13:45", "S1"] > 28000 and 10000 < lux[DAYS[3], "14:30", "S1"] < 20000
    assert min(x for (d, t, s), x in lux.items() if d in (DAYS[0], DAYS[2]) and s == "S1" and "10:00" <= t <= "17:00") > 2500
    assert [t for d, t, a, _, _ in events if d == DAYS[3] and a == "microphone"][1] > "15:11"
    afternoon = [s[1] for s in sales if s[0] == DAYS[3]]
    assert max(t for t in afternoon if t < "15:06") >= "14:50" and min(t for t in afternoon if t > "15:06") <= "15:22"


def main():
    rng = random.Random(SEED)
    light = measure(rng)
    events = happen(rng, light)
    sales = sell(rng)
    check(light, events, sales)

    DATABASE.unlink(missing_ok=True)
    database = sqlite3.connect(DATABASE)
    database.executescript("""
        CREATE TABLE sensors (sensor TEXT PRIMARY KEY, place TEXT, purpose TEXT);
        CREATE TABLE light (day TEXT, time TEXT, sensor TEXT REFERENCES sensors (sensor), lux INTEGER);
        CREATE TABLE events (day TEXT, time TEXT, device TEXT, event TEXT, detail TEXT);
        CREATE TABLE sales (day TEXT, time TEXT, product TEXT, quantity INTEGER, amount INTEGER);
        CREATE TABLE statements (person TEXT, role TEXT, statement TEXT);
    """)
    for table, rows in (("sensors", [s[:3] for s in SENSORS]), ("light", light), ("events", events),
                        ("sales", sales), ("statements", STATEMENTS)):
        database.executemany(f"INSERT INTO {table} VALUES ({', '.join('?' * len(rows[0]))})", rows)
    database.commit()
    database.execute("VACUUM")
    database.close()
    print("Database created: case16.db.")


if __name__ == "__main__":
    main()
