"""Generates the files for Case 10.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
All you need is Python, with nothing else to install. The result is always the same.
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent
START, END = date(2026, 9, 1), date(2026, 11, 22)
DAYS = [START + timedelta(days=n) for n in range((END - START).days + 1)]

OUTLET = date(2026, 10, 5)  # the player piano starts sharing the dehumidifier's outlet
NEW_SENSOR = datetime(2026, 10, 13, 11)  # measures in Celsius, but is converted as if it were Fahrenheit
NEWS = date(2026, 10, 29)
REPAIR = (date(2026, 11, 16), date(2026, 11, 17))  # nights without the player mechanism
LIMIT = 70
ROLL = 12  # minutes


def days(month, *numbers):
    return [date(2026, month, n) for n in numbers]


# A "night" carries the date on which the shift starts, at 22:00.
HUMID_BEFORE = days(9, 4, 5, 12, 13, 19, 20, 27, 28) + days(10, 2)
HUMID_AFTER = (days(10, 5, 6, 7, 9, 10, 12, 14, 15, 19, 24, 25, 28, 30, 31)
               + days(11, 3, 7, 8, 13, 14, 16, 17, 18, 20))
UNEXPLAINED = date(2026, 11, 1)  # just over the limit, and the player piano stays silent
EXTRA_DAYS_OFF = days(9, 7) + days(10, 18) + days(11, 2)  # besides Wednesdays

# night: (into the workroom, start and end of the music, out of the workroom, name in the notebook)
IRIS_NIGHTS = {
    date(2026, 10, 21): ("23:31", "23:38", "00:12", "00:15", "Íris"),
    date(2026, 11, 4): ("00:18", "00:25", "01:06", "01:11", "I. M."),
    date(2026, 11, 12): ("23:44", "23:52", "00:20", "00:26", "iris moura"),
}
KEY_KEPT = days(10, 8) + days(11, 17)  # returned the next day, with no music from Íris

# Someone stayed late, but there was no music: an open door proves nothing.
DOORS_WITHOUT_MUSIC = [
    (date(2026, 9, 11), "22:41", "stage"), (date(2026, 9, 24), "23:05", "stage"),
    (date(2026, 10, 8), "22:20", "workroom"), (date(2026, 10, 8), "23:10", "workroom"),
    (date(2026, 10, 22), "00:40", "stage"), (date(2026, 11, 10), "01:15", "stage"),
    (date(2026, 11, 17), "23:48", "workroom"),
]

MAINTENANCE = [
    ("08/09/2026", "Davi", "Replaced six light bulbs in the auditorium."),
    ("22/09/2026", "Genaro", "Yearly piano tuning. Put a new roll in the mechanism."),
    ("30/09/2026", "Davi", "Mold stain behind the stage. Asked for a dehumidifier."),
    ("05/10/2026", "Davi", "Installed the dehumidifier on an automatic outlet, which reads the humidity from the "
     "stage sensor and only supplies power from midnight to 05:00, above 70%. There was only one outlet behind "
     "the stage, already in use. I used a splitter."),
    ("13/10/2026", "Davi", "The stage climate sensor burned out. Put in a new one, at 11:00. The program recognized "
     "it right away."),
    ("20/10/2026", "Davi", "Measured the stage at 15:00 with the handheld thermometer: 22 °C."),
    ("27/10/2026", "Davi", "Oiled the hinges on the street door."),
    ("09/11/2026", "Davi", "Changed the lock on the storeroom."),
    ("16/11/2026", "Genaro", "The piano roll was skipping notes. Took the mechanism to my shop."),
    ("18/11/2026", "Genaro", "Mechanism back in place, at 15:00. Good as new."),
]

PURCHASES = [
    ("12/03/2024", "TF-10 climate sensor (sends °F)", 2), ("12/03/2024", "Climate program for TF-10", 1),
    ("03/09/2026", "Light bulb", 12), ("10/09/2026", "Cotton fabric (meters)", 30),
    ("18/09/2026", "White thread (spools)", 20), ("21/09/2026", "Music roll for piano", 1),
    ("02/10/2026", "Dehumidifier", 1), ("02/10/2026", "Automatic outlet", 1),
    ("08/10/2026", "Set paint (liters)", 18), ("13/10/2026", "TC-20 climate sensor (sends °C)", 1),
    ("23/10/2026", "Poster paper (sheets)", 200), ("30/10/2026", "Flashlight", 10),
    ("06/11/2026", "Lock", 1), ("13/11/2026", "Velvet fabric (meters)", 12),
]

STATEMENTS = [
    ("Otília Campos", "chair of the board",
     "Of the 24 nights when the piano played, Benício was on duty for 18. That is three out of four. He always "
     "said he would do anything to keep the theater from closing."),
    ("Benício Rocha", "night doorman",
     "Forty years at this door. I have never touched that piano. I have heard beautiful things coming from the "
     "stage, yes, and some of them are not mine to tell."),
    ("Tadeu Lins", "substitute doorman",
     "I cover the nights off. Benício gave me just one piece of advice: if the music stops and starts again "
     "halfway through, leave whoever is there in peace."),
    ("Genaro Pires", "piano tuner",
     "Everybody says 'piano', but that thing is a player piano. The motor only needs power for it to play the "
     "whole roll, without missing a note. Twelve minutes, and it stops. You can also play it by hand."),
    ("Davi Nunes", "technician",
     "The cold on that stage gives you chills, on the computer. I went up there several times and never needed a "
     "coat. Maybe the ghost doesn't like me."),
    ("Lorena Dias", "journalist",
     "I published the story on October 29, under the headline 'The Woman in White of the Aurora'. We never sold "
     "so many papers."),
    ("Íris Moura", "seamstress",
     "When there are costumes to deliver, I stay late. A ghost? Never saw one. Whoever plays in the middle of the "
     "night must have their reasons for not playing during the day."),
    ("Irineu Matos", "set designer",
     "From November 2 to 8, I was building a set in another city. I came back, and all anyone talked about was "
     "the ghost."),
]

STAFF = {
    "Irineu": ["Irineu", "irineu", "Irineu Matos", "I. M.", "Irineu "],
    "Davi": ["Davi", "davi", "Davi Nunes", " Davi"],
    "Tarcísio": ["Tarcísio", "Tarcisio", "TARCÍSIO"],
    "Íris": ["Íris", "Iris", "íris", "Íris Moura", "ÍRIS ", "iris moura"],
}

VISITORS = ["Alba", "Bruno", "Cátia", "Diego", "Elza", "Fábio", "Gina", "Hugo", "Inês", "Jair", "Kátia",
            "Leandro", "Marta", "Nélio", "Olga", "Paulo", "Rute", "Sílvio", "Tânia", "Ugo", "Vera", "Wagner",
            "Yara", "Zeca", "Cida", "Edu", "Lia", "Nando", "Rosana", "Téo"]
SAW_THE_FIGURE = [
    "I saw the woman in white near the curtain.", "A woman in white crossed the stage!",
    "My daughter saw the woman in white in the wings.", "It was her, the woman in white, just like in the paper.",
    "A figure in white at the back of the stage. I got goosebumps.", "The woman in white looked at me.",
]
FELT_IT = [
    "I felt a chill on my neck as soon as the lights went out.", "I heard footsteps, but I didn't see anyone.",
    "I didn't see anything, but I loved the tour.", "The guide showed us the temperature on the computer. Minus six!",
]


def at_time(day, text):
    """A time during a night: before noon, it is already the next day."""
    hour, minute = map(int, text.split(":"))
    return datetime(day.year, day.month, day.day, hour, minute) + timedelta(days=1 if hour < 12 else 0)


def generate_climate(rng):
    """Returns the hourly readings, already the way the program shows them."""
    readings = []
    warmth = 0.0
    humid_nights = set(HUMID_BEFORE + HUMID_AFTER)
    for day in DAYS:
        warmth = 0.7 * warmth + rng.uniform(-1.2, 1.2)
        humid_afternoon = rng.random() < 0.2
        yesterday = day - timedelta(days=1)
        peak = rng.randint(0, 3) if yesterday in humid_nights else None
        for hour in range(24):
            moment = datetime(day.year, day.month, day.day, hour)
            distance = min(abs(hour - 15), 24 - abs(hour - 15))
            auditorium = 22.5 + warmth - 0.35 * distance + rng.uniform(-0.3, 0.3)
            if moment == datetime(2026, 10, 20, 15):
                auditorium = 22.4
            stage = auditorium - 0.4 + rng.uniform(-0.2, 0.2)
            if peak is not None and hour <= 5:
                humidity = rng.randint(64, 69) if hour < peak or hour == 5 else rng.randint(72, 81)
            elif humid_afternoon and 13 <= hour <= 18:
                humidity = rng.randint(71, 78)
            else:
                humidity = rng.randint(54, 66)
            if moment == at_time(UNEXPLAINED, "02:00"):
                humidity = LIMIT + 1
            shown = (stage - 32) * 5 / 9 if moment >= NEW_SENSOR else stage
            readings.append((moment, "auditorium", round(auditorium, 1), humidity - rng.randint(1, 4)))
            readings.append((moment, "stage", round(shown, 1), humidity))
    return readings


def player_piano_nights():
    return [night for night in HUMID_AFTER if night not in REPAIR]


def generate_sounds(rng, climate):
    """Returns (start, minutes, type, volume)."""
    sounds = []
    humidity = {moment: h for moment, sensor, _, h in climate if sensor == "stage"}
    for day in DAYS:
        base = datetime(day.year, day.month, day.day)
        if day.weekday() in (1, 2, 3, 5):  # rehearsals
            for _ in range(rng.randint(1, 3)):
                sounds.append((base + timedelta(minutes=rng.randint(14 * 60, 17 * 60)), rng.randint(5, 55),
                               "music", rng.randint(58, 82)))
        if day.weekday() in (4, 5):  # performances
            sounds.append((base + timedelta(hours=20, minutes=rng.randint(0, 9)), rng.randint(60, 95), "music",
                           rng.randint(74, 88)))
            sounds.append((base + timedelta(hours=21, minutes=rng.randint(40, 59)), rng.randint(1, 4), "applause",
                           rng.randint(80, 92)))
        for _ in range(rng.choice([0, 0, 1, 1, 2])):  # old wood creaks
            sounds.append((base + timedelta(minutes=rng.randint(0, 24 * 60 - 1)), 1, "knock", rng.randint(40, 60)))
    for night in player_piano_nights():
        hour = at_time(night, "00:00")
        while humidity[hour] <= LIMIT:
            hour += timedelta(hours=1)
        sounds.append((hour + timedelta(minutes=rng.randint(1, 3)), ROLL, "music", rng.randint(66, 68)))
    for night, (_, start, end, _, _) in IRIS_NIGHTS.items():
        start, end = at_time(night, start), at_time(night, end)
        sounds.append((start, int((end - start).total_seconds() // 60), "music", rng.randint(52, 60)))
    return sorted(sounds)


def generate_doors(rng):
    doors = []
    for day in DAYS:
        base = datetime(day.year, day.month, day.day)
        for hour in (6, 22):  # shift change
            doors.append((base + timedelta(hours=hour, minutes=rng.randint(0, 6)), "street"))
        if day.weekday() != 0:
            for door, times in (("street", 8), ("stage", 6), ("workroom", 4)):
                for _ in range(rng.randint(times - 3, times + 3)):
                    doors.append((base + timedelta(minutes=rng.randint(9 * 60, 21 * 60 + 30)), door))
    for night, (way_in, _, _, way_out, _) in IRIS_NIGHTS.items():
        doors.append((at_time(night, way_in), "workroom"))
        doors.append((at_time(night, way_out), "workroom"))
        doors.append((at_time(night, way_out) + timedelta(minutes=rng.randint(3, 6)), "street"))
    doors += [(at_time(night, time), door) for night, time, door in DOORS_WITHOUT_MUSIC]
    return sorted(doors)


def generate_keys(rng):
    """Returns (taken, returned, key, name as it was written)."""
    keys = []
    away = days(11, 2, 3, 4, 5, 6, 7, 8)
    for day in DAYS:
        if day.weekday() == 0:
            continue
        base = datetime(day.year, day.month, day.day)

        def take(key, name):
            keys.append((base + timedelta(minutes=rng.randint(9 * 60, 10 * 60 + 30)),
                         base + timedelta(minutes=rng.randint(17 * 60, 18 * 60 + 30)), key, name))

        out_overnight = day in IRIS_NIGHTS or day in KEY_KEPT
        if out_overnight:
            name = IRIS_NIGHTS[day][4] if day in IRIS_NIGHTS else rng.choice(STAFF["Íris"])
            keys.append((base + timedelta(minutes=rng.randint(9 * 60, 10 * 60)),
                         base + timedelta(days=1, minutes=rng.randint(8 * 60 + 30, 9 * 60)), "workroom", name))
        elif day.weekday() == 6:
            if day not in away and rng.random() < 0.5:
                take("workroom", rng.choice(STAFF["Irineu"]))
        else:
            take("workroom", rng.choice(STAFF["Íris"]))
        if day not in away and rng.random() < 0.6:
            take("storeroom", rng.choice(STAFF["Irineu"]))
        if rng.random() < 0.5:
            take("booth", rng.choice(STAFF["Davi"]))
        if rng.random() < 0.6:
            take("dressing rooms", rng.choice(STAFF["Tarcísio"]))
    return sorted(keys)


def doorman(day):
    return "Tadeu" if day.weekday() == 2 or day in EXTRA_DAYS_OFF else "Benício"


def generate_reports(rng):
    """Returns (sent, night, name, text)."""
    reports = [
        (datetime(2026, 10, 10, 8, 40), date(2026, 10, 9), "Norma, from the pharmacy",
         "I live across the street. The theater piano played in the middle of the night, just one song, and stopped."),
        (datetime(2026, 10, 22, 7, 55), date(2026, 10, 21), "Raul, taxi driver",
         "I drove by the square around midnight. Through the stage window, I saw a woman at the piano. Hair up, "
         "glasses on the tip of her nose and a long ribbon hanging around her neck. She would stop, go back and "
         "play the same part again."),
        (datetime(2026, 10, 26, 9, 15), date(2026, 10, 25), "Norma, from the pharmacy",
         "The piano again, the same song as the other day, from beginning to end."),
        (datetime(2026, 11, 5, 8, 20), date(2026, 11, 4), "Norma, from the pharmacy",
         "This time it was a different song, and whoever was playing made a mistake, laughed and started over. Do "
         "ghosts laugh?"),
    ]
    tours = [d for d in DAYS if d > NEWS and d.weekday() in (4, 5)]
    for night in tours:
        for _ in range(rng.randint(5, 8)):
            text = rng.choice(SAW_THE_FIGURE if rng.random() < 0.7 else FELT_IT)
            sent = at_time(night, "09:00") + timedelta(minutes=rng.randint(0, 700))
            reports.append((sent, night, rng.choice(VISITORS), text))
    return sorted(reports)


def generate_box_office(rng):
    sales = []
    for day in DAYS:
        if day.weekday() in (4, 5):
            sales.append((day, "performance", rng.randint(48, 85)))
            if day > NEWS:
                sales.append((day, "night tour", rng.randint(170, 220) - 40))
    return sales


def repeat(rng, rows, chance):
    """The network drops, and the device sends again what it had already sent."""
    output = []
    for row in rows:
        output.append(row)
        if rng.random() < chance:
            output.append(row)
    return output


def night_of(moment):
    return (moment - timedelta(hours=12)).date()


def check(climate, sounds, doors, keys, reports):
    """Makes sure every clue supports the solution and that Benício can be cleared."""
    humidity = {m: h for m, sensor, _, h in climate if sensor == "stage"}
    highest = {d: max(humidity[at_time(d, f"{h:02d}:00")] for h in range(5)) for d in DAYS[:-1]}
    music = {}
    for start, minutes, kind, _ in sounds:
        if kind == "music" and (start.hour >= 23 or start.hour < 6):
            assert night_of(start) not in music
            music[night_of(start)] = minutes

    # The outlet rule explains 21 of the 24 nights, and the other three are Íris's.
    assert len(music) == 24 and min(music) == OUTLET
    player = {d for d in music if highest[d] > LIMIT}
    assert player == set(player_piano_nights()) and len(player) == 21
    assert set(music) - player == set(IRIS_NIGHTS)
    assert all((music[d] == ROLL) == (d in player) for d in music)
    # Humid nights without music: before the outlet, with the mechanism in the shop, or the one left open.
    silent = {d for d in highest if highest[d] > LIMIT} - player
    assert silent == set(HUMID_BEFORE) | set(REPAIR) | {UNEXPLAINED}

    # Nobody enters the stage on the player piano's nights.
    entries = {night_of(m) for m, door in doors if door != "street" and (m.hour >= 22 or m.hour < 6)}
    assert not entries & player
    assert entries & set(music) == set(IRIS_NIGHTS)
    assert entries - set(music) == {night for night, _, _ in DOORS_WITHOUT_MUSIC}

    # Otília's count is right, but the proportion is lower on Benício's shifts.
    shifts = [d for d in DAYS[:-1] if d >= OUTLET]
    benicio = [d for d in shifts if doorman(d) == "Benício"]
    with_music = [d for d in music if doorman(d) == "Benício"]
    assert len(with_music) == 18
    assert len(with_music) / len(benicio) < (24 - 18) / (len(shifts) - len(benicio))

    # The workroom key stayed out for five nights, always with Íris or "I. M.".
    out = {t.date(): name for t, r, key, name in keys if key == "workroom" and r.date() > t.date()}
    assert set(out) == set(IRIS_NIGHTS) | set(KEY_KEPT)
    assert {d for d, name in out.items() if name == "I. M."} == {date(2026, 11, 4)}

    # The stage goes back to normal when the conversion is undone.
    auditorium = {m: t for m, sensor, t, _ in climate if sensor == "auditorium"}
    for m, sensor, t, _ in climate:
        if sensor == "stage":
            real = t * 9 / 5 + 32 if m >= NEW_SENSOR else t
            assert abs(real - auditorium[m]) < 1.2
    assert not any("white" in text for sent, _, _, text in reports if sent.date() <= NEWS)


def write(name, header, rows):
    with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    rng = random.Random(1924)
    climate = generate_climate(rng)
    sounds = generate_sounds(rng, climate)
    doors, keys, reports = generate_doors(rng), generate_keys(rng), generate_reports(rng)
    sales = generate_box_office(rng)
    check(climate, sounds, doors, keys, reports)

    def day_text(d):
        return d.strftime("%d/%m/%Y")

    def date_time(m):
        return m.strftime("%Y-%m-%d %H:%M")

    # The sound recorder changed version every month. The November file repeats October 31.
    def period(first, last):
        return repeat(rng, [s for s in sounds if first <= s[0].date() <= last], 0.06)

    write("sound_september.csv", ["start", "end", "type", "volume_db"],
          [(date_time(s), date_time(s + timedelta(minutes=n)), t, v)
           for s, n, t, v in period(START, date(2026, 9, 30))])
    write("sound_october.csv", ["began", "finished", "sound", "volume_db"],
          [(date_time(s), date_time(s + timedelta(minutes=n)), t.upper(), v)
           for s, n, t, v in period(date(2026, 10, 1), date(2026, 10, 31))])
    write("sound_november.csv", ["date_time", "duration_min", "type", "volume_db"],
          [(date_time(s), n, t.capitalize(), v) for s, n, t, v in period(date(2026, 10, 31), END)])

    write("climate.csv", ["date_time", "sensor", "temperature_c", "humidity"],
          [(date_time(m), *rest) for m, *rest in repeat(rng, climate, 0.02)])
    write("doors.csv", ["date_time", "door"], [(date_time(m), door) for m, door in doors])
    write("keys.csv", ["taken", "returned", "key", "name"],
          [(t.strftime("%d/%m/%Y %H:%M"), r.strftime("%d/%m/%Y %H:%M"), key, name) for t, r, key, name in keys])
    write("shifts.csv", ["date", "doorman"], [(day_text(d), doorman(d)) for d in DAYS])
    write("reports.csv", ["sent_at", "night", "name", "report"],
          [(date_time(s), day_text(n), name, text) for s, n, name, text in reports])
    write("box_office.csv", ["date", "session", "tickets"], [(day_text(d), s, n) for d, s, n in sales])
    write("maintenance.csv", ["date", "person", "work"], MAINTENANCE)
    write("purchases.csv", ["date", "item", "quantity"], PURCHASES)
    write("statements.csv", ["name", "role", "text"], STATEMENTS)
    print("Files created: 12 CSV tables.")


if __name__ == "__main__":
    main()
