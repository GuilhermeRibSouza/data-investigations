"""Generates the files for Case 08.

WARNING, STUDENT: this file contains the solution to the case. Read it only when you are done!

Usage: python generate_data.py
You only need Python, nothing else to install. The result is always the same.
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent
START, END = datetime(2026, 10, 1), datetime(2026, 12, 1)
FIRST_READING = 183412

POWER_CUT = datetime(2026, 11, 5, 14)  # the timer goes back to its factory settings
LEAK = datetime(2026, 11, 14, 10)  # a stake pierces the pipe in bed 4

EARLIER_BILLS = [("07/2026", 23.4), ("08/2026", 24.6), ("09/2026", 24.1)]

# day: millimeters of rain
RAIN = {
    date(2026, 10, 2): 12, date(2026, 10, 3): 5, date(2026, 10, 9): 18, date(2026, 10, 10): 7,
    date(2026, 10, 16): 22, date(2026, 10, 21): 9, date(2026, 10, 27): 14, date(2026, 10, 28): 4,
    date(2026, 11, 2): 16, date(2026, 11, 3): 8, date(2026, 11, 7): 21, date(2026, 11, 10): 11,
    date(2026, 11, 11): 6, date(2026, 11, 21): 19, date(2026, 11, 22): 13, date(2026, 11, 25): 9,
    date(2026, 11, 28): 24, date(2026, 11, 29): 5,
}

TIMER = [
    (1, "03:00", 30, "on", "off"),
    (2, "06:00", 30, "on", "on"),
]

LOGBOOK = [
    ("10/01/2026", "17:50", "Bento", "Watered everything with the hose. The lettuce looks wonderful."),
    ("10/05/2026", "09:20", "Célia", "Rosa is in bed with pneumonia and won't be coming for a few "
     "weeks. Her seedlings are in bed 2."),
    ("10/10/2026", "10:10", "Tarsila", "Rainy day. I used the time to tidy up the tools."),
    ("10/13/2026", "08:40", "Ivo", "The low battery light on the timer is blinking. Does anyone know "
     "what battery it takes?"),
    ("10/17/2026", "10:30", "Célia", "This month's harvest: twelve baskets. Thank you, everyone!"),
    ("10/22/2026", "17:45", "Tarsila", "Rosa's seedlings look lovely. Who is taking care of them?"),
    ("10/26/2026", "05:10", "Odete", "Saw Anselmo at the gate with two buckets. He didn't want to talk."),
    ("10/31/2026", "09:00", "Bento", "Planted cilantro in bed 1."),
    ("11/04/2026", "05:15", "Odete", "Anselmo again, with the two buckets."),
    ("11/05/2026", "16:20", "Tarsila", "The power was out in the neighborhood from 2 to 4 p.m. It came "
     "back by itself."),
    ("11/06/2026", "17:55", "Bento", "Planted forty lettuce seedlings in bed 5. They're going to drink "
     "plenty of water."),
    ("11/09/2026", "07:30", "Bento", "The beds were soaked first thing in the morning."),
    ("11/12/2026", "05:05", "Odete", "Anselmo, two buckets, the same hurry."),
    ("11/14/2026", "10:15", "Célia", "Tomato work party: we drove eight iron stakes into bed 4. It looks "
     "great!"),
    ("11/17/2026", "16:40", "Tarsila", "There's a puddle next to bed 4. Must be from the rain."),
    ("11/18/2026", "05:10", "Odete", "Anselmo and the buckets, once more."),
    ("11/20/2026", "23:05", "Ivo", "Came back for my coat. Taps closed, nobody in the garden, and the "
     "needle on the water meter was turning."),
    ("11/24/2026", "05:10", "Odete", "Fifth time I've seen Anselmo with the buckets."),
    ("11/30/2026", "18:00", "Célia", "Closed the month. We have never used so much water."),
]

STATEMENTS = [
    ("Célia Moura", "coordinator",
     "The bill doubled, and the seed money went with it. If someone is taking water, the gate will "
     "have to stay locked, with a single key. I didn't want it to come to this."),
    ("Odete Farias", "volunteer",
     "I saw Anselmo five times, always before sunrise, always with two ten-liter buckets. I wrote it "
     "all down in the logbook. People with nothing to hide don't hide."),
    ("Anselmo Prado", "volunteer",
     "The buckets are mine. What I do with them is my business and nobody else's. But I haven't taken "
     "a single drop of the garden's water."),
    ("Bento Lacerda", "volunteer",
     "It rained less in November. When the soil is dry, we use the hose more. Of course the bill goes "
     "up."),
    ("Ivo Tavares", "volunteer",
     "That water meter has gone crazy. It was turning at eleven at night, with everything closed. If "
     "you ask me, it's counting water that doesn't exist."),
    ("Rui Sales", "timer installer",
     "The device leaves the factory with two waterings turned on. Here, one was enough, so I turned "
     "the other off. When the power goes out, it's the battery that keeps that setting."),
    ("Rosa Nogueira", "volunteer, away because of illness",
     "I spent almost two months in bed and thought my seedlings would die. Tarsila sent me a picture: "
     "they're huge! I wonder who took care of them."),
]


def usage_in_hour(rng, hour):
    """Liters that go through the meter between `hour` and the next hour."""
    liters = 0
    if hour.hour == 6 or (hour.hour == 3 and hour > POWER_CUT):
        liters += rng.randint(590, 610)  # the timer
    if hour.hour == 17 and hour.date() not in RAIN:
        liters += rng.randint(150, 250)  # the hose
    if hour.hour in (8, 9, 10, 15, 16) and rng.random() < 0.3:
        liters += rng.randint(10, 50)  # washing hands, tools and the harvest
    if hour == LEAK - timedelta(hours=1):
        liters = 0
    if hour >= LEAK:
        liters += rng.randint(24, 28)
    return liters


def generate_usage(rng):
    usage = []
    hour = START
    while hour < END:
        usage.append((hour, usage_in_hour(rng, hour)))
        hour += timedelta(hours=1)
    return usage


def generate_readings(usage):
    reading = FIRST_READING
    readings = [(START, reading)]
    for hour, liters in usage:
        reading += liters
        readings.append((hour + timedelta(hours=1), reading))
    return readings


def month_total(usage, month):
    return sum(liters for hour, liters in usage if hour.month == month)


def check(usage):
    """Makes sure the data supports the solution and rules out the other explanations."""
    october, november = month_total(usage, 10), month_total(usage, 11)
    assert 1.95 < november / october < 2.05, november / october

    # Before the leak, the garden goes hours without using any water. After it, never.
    last_zero = max(hour for hour, liters in usage if liters == 0)
    assert last_zero == LEAK - timedelta(hours=1)

    # The 3 a.m. watering starts on the night after the power cut.
    first = min(hour for hour, liters in usage if hour.hour == 3 and liters > 0)
    assert first == datetime(2026, 11, 6, 3)

    # The buckets don't show up: at 5 a.m., there is only the leak.
    sightings = [datetime.strptime(d, "%m/%d/%Y").date() for d, _, who, _ in LOGBOOK if who == "Odete"]
    assert len(sightings) == 5 and sightings[0] < date(2026, 11, 1)
    for hour, liters in usage:
        if hour.hour == 5:
            assert liters == 0 if hour < LEAK else 24 <= liters <= 28

    # It rained more in November, and the hose was used less.
    rain = {month: sum(mm for day, mm in RAIN.items() if day.month == month) for month in (10, 11)}
    assert rain[11] > rain[10]
    # The lettuce planted on 11/6 doesn't explain the jump: usage at 5 p.m. barely changes.
    dry = [(hour, liters) for hour, liters in usage
           if hour.hour == 17 and hour < LEAK and hour.date() not in RAIN]
    before = [liters for hour, liters in dry if hour < datetime(2026, 11, 6)]
    after = [liters for hour, liters in dry if hour >= datetime(2026, 11, 6)]
    assert sum(after) / len(after) - sum(before) / len(before) < 30
    # The puddle on the 17th isn't from the rain.
    assert not any(date(2026, 11, 12) <= day <= date(2026, 11, 20) for day in RAIN)


def write(name, header, rows):
    with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    usage = generate_usage(random.Random(2026))
    check(usage)
    bills = EARLIER_BILLS + [
        (f"{month}/2026", round(month_total(usage, month) / 1000, 1)) for month in (10, 11)]
    days = [START.date() + timedelta(days=n) for n in range((END - START).days)]

    write("bills.csv", ["month", "cubic_meters"], bills)
    write("water_meter.csv", ["date_time", "reading"],
          [(hour.strftime("%m/%d/%Y %H:%M"), reading) for hour, reading in generate_readings(usage)])
    write("rain.csv", ["date", "millimeters"],
          [(day.strftime("%m/%d/%Y"), RAIN.get(day, 0)) for day in days])
    write("timer.csv", ["watering", "time", "minutes", "factory", "garden"], TIMER)
    write("logbook.csv", ["date", "time", "volunteer", "note"], LOGBOOK)
    write("statements.csv", ["name", "role", "text"], STATEMENTS)
    print("Files created: bills.csv, water_meter.csv, rain.csv, timer.csv, "
          "logbook.csv and statements.csv")


if __name__ == "__main__":
    main()
