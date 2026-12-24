"""Generates the files for Case 14.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

Usage: python generate_data.py
All you need is Python, with nothing else to install. The result is always the same.
"""

import csv
import random
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

FOLDER = Path(__file__).parent
START, END = date(2027, 4, 5), date(2027, 5, 30)  # eight weeks, from Monday to Sunday
NEW_APP = date(2027, 5, 3)  # in the fifth week, the app changed
CLOCK_ARRIVAL = date(2027, 4, 14)
CLOCK_AWAY = (date(2027, 5, 11), date(2027, 5, 13))  # it went back to the client
BEATS = 120  # of the pendulum, per minute
RAIN = {date(2027, 4, d) for d in (8, 9, 17, 20, 21, 29)} | {date(2027, 5, d) for d in (4, 5, 12, 16, 19, 20, 27, 28)}
SEED = 13  # a draw in which the comparisons come out clear

WEEKDAYS = ["1 Mon", "2 Tue", "3 Wed", "4 Thu", "5 Fri", "6 Sat", "7 Sun"]
NAIR, EVALDO, DAVI, BRUNA, REGINA = "P07", "P23", "P15", "P31", "P12"
# name, age, neighborhood, occupation, typical pace (steps per minute), walks per day, takes long walks
PEOPLE = """Alice Moura,34,Centro,dentist,102,2,1|Benedito Reis,66,Praia,fisherman,94,2,1|Carla Nunes,41,Vila Nova,seamstress,99,1,0
Celso Braga,52,Coqueiral,bricklayer,101,3,0|Cida Rocha,58,Morro do Farol,market vendor,97,3,1|Diego Matos,27,Praia,surfer,108,2,1
Nair Lopes,78,Morro do Farol,lunch cook,92,5,0|Edite Campos,63,Centro,retired teacher,95,2,1|Fábio Leal,38,Centro,bank clerk,106,1,1
Gilda Torres,49,Vila Nova,nurse,104,3,0|Hélio Prado,71,Coqueiral,musician,88,1,0|Regina Alves,36,Centro,gym instructor,107,2,1
Iara Pinto,30,Praia,biologist,103,2,1|Jairo Melo,45,Vila Nova,driver,98,1,0|Davi Castro,24,Coqueiral,runner,158,1,1
Juliana Dias,33,Centro,architect,105,2,0|Kátia Ramos,55,Morro do Farol,hairdresser,96,2,1|Lauro Vieira,60,Praia,waiter,100,3,0
Leila Costa,43,Coqueiral,journalist,104,1,1|Márcio Luz,39,Vila Nova,electrician,103,2,0|Marta Freitas,68,Centro,florist,91,2,1
Nelson Barros,57,Praia,boat operator,95,2,1|Evaldo Pires,61,Centro,watchmaker,97,2,0|Neide Cunha,46,Morro do Farol,baker,101,2,0
Otto Farias,29,Vila Nova,programmer,109,1,1|Paula Rios,37,Coqueiral,veterinarian,106,2,1|Raul Teles,64,Praia,night guard,93,3,0
Rita Gomes,50,Centro,accountant,100,1,1|Sandra Melo,42,Vila Nova,photographer,103,2,1|Sérgio Paiva,59,Morro do Farol,mail carrier,105,3,0
Bruna Lins,26,Praia,triathlete,150,1,1|Tânia Porto,47,Coqueiral,lawyer,102,1,0|Tomé Araújo,73,Morro do Farol,cabinetmaker,87,2,0
Vera Duarte,53,Centro,librarian,98,2,1|Vitor Sales,31,Vila Nova,mechanic,107,1,0|Wanda Peixoto,69,Praia,confectioner,89,2,0
Yara Brito,28,Coqueiral,student,110,2,1|Zeca Fontes,56,Morro do Farol,gardener,99,3,1|Zilda Matias,75,Vila Nova,knitter,86,1,0
Ângela Serra,40,Praia,tour guide,104,3,1"""
PARTICIPANTS = {f"P{n:02d}": (*p[:1], int(p[1]), *p[2:4], int(p[4]), int(p[5]), p[6] == "1")
                 for n, p in enumerate((x.split(",") for x in PEOPLE.replace("\n", "|").split("|")), 1)}


def type_code(rng, code):
    """The code, the way people type it."""
    return rng.choices([code, code.lower(), f" {code}", f"{code} "], [70, 14, 8, 8])[0]


def generate(rng):
    """Returns the real walks: (person, day, start, minutes, steps, meters, is it the pendulum?)."""
    walks = []

    def log(person, day, hour, minutes, pace, pendulum=False):
        steps = round(minutes * pace)
        stride = 0.68 if pendulum else rng.uniform(0.6, 0.76)
        walks.append((person, day, f"{hour:02d}h{rng.randint(0, 59):02d}", minutes, steps, round(steps * stride), pendulum))

    day = START
    while day <= END:
        raining = day in RAIN
        for person, (_, _, _, _, pace, times, long_walks) in PARTICIPANTS.items():
            mood = 0.93 if person == NAIR else 0.8
            if raining and person != REGINA:  # she walks on the treadmill
                mood *= 0.4
            hours = [6, 8, 11, 13, 16] if person == NAIR else rng.sample([6, 7, 17, 18, 19], times)
            for hour in hours:
                if rng.random() < mood:
                    minutes = rng.randint(30, 50) if person == NAIR else rng.randint(15, 48)
                    if person in (DAVI, BRUNA) or (long_walks and day.weekday() >= 5 and rng.random() < 0.5):
                        minutes = rng.randint(50, 105)
                    log(person, day, hour, minutes, pace * rng.uniform(0.92, 1.08))
            if person == NAIR and day.weekday() == 4:
                log(person, day, 20, rng.randint(80, 120), rng.uniform(98, 116))  # forró, rain or no rain
            if person == EVALDO and day >= CLOCK_ARRIVAL and not CLOCK_AWAY[0] <= day <= CLOCK_AWAY[1]:
                log(person, day, rng.randint(9, 13), rng.randint(130, 180), BEATS, True)
        day += timedelta(days=1)
    return walks


def make_messy(rng, walks):
    """Turns the walks into what each app exported, with duplicate submissions."""
    old, new = [], []
    for c in walks:
        submissions = 1 + (rng.random() < (0.3 if c[0] == NAIR else 0.015))
        for _ in range(submissions):
            code = type_code(rng, c[0])
            (new if c[1] >= NEW_APP else old).append((code, *c[1:6]))
    for n in range(6):  # tests by whoever installed the app
        new.append(("TEST", NEW_APP, f"00h{n * 7:02d}", 10, 1000, 700))
    for rows in (old, new):
        rng.shuffle(rows)
        rows.sort(key=lambda x: x[1])
    return old, new


def check(walks, old, new):
    """Makes sure every clue supports the solution and that Dona Nair can be cleared."""
    def total(rows):
        result = Counter()
        for x in rows:
            result[x[0].strip().upper()] += x[4]
        return result

    messy, clean = total([x for x in old + new if x[0] != "TEST"]), total(walks)
    honest = total([x for x in walks if not x[6]])
    assert len(messy) == 40 and len({(x[0], x[1], x[2]) for x in walks}) == len(walks)

    # Before the cleaning, Nair leads. After it, Evaldo. Without the pendulum, Nair, by far.
    assert [p for p, _ in messy.most_common(2)] == [NAIR, EVALDO] and messy[NAIR] > 1.06 * messy[EVALDO]
    assert [p for p, _ in clean.most_common(2)] == [EVALDO, NAIR] and clean[EVALDO] > 1.05 * clean[NAIR]
    assert honest.most_common(1)[0][0] == NAIR and honest[NAIR] > 1.3 * honest.most_common(2)[1][1]
    assert sorted(honest, key=honest.get, reverse=True).index(EVALDO) >= 15

    # Removing the duplicates before fixing the codes leaves some behind.
    raw = {(x[0], x[1], x[2]) for x in old + new if x[0] != "TEST"}
    assert len(raw) > len(walks) + 20

    # In the rain, everyone walks much less, except Evaldo and Regina, who uses the treadmill.
    per_day = defaultdict(lambda: [0, 0])
    for x in walks:
        per_day[x[0]][x[1] in RAIN] += x[4]
    days = (END - START).days + 1
    ratio = {p: (rain / len(RAIN)) / (dry / (days - len(RAIN))) for p, (dry, rain) in per_day.items()}
    assert set(sorted(ratio, key=ratio.get)[-2:]) == {EVALDO, REGINA} and ratio[NAIR] < 0.6
    assert min(ratio[EVALDO], ratio[REGINA]) > 0.75 and sorted(ratio.values())[-3] < 0.7

    # Among the long walks, only Evaldo's always have the same pace.
    paces = defaultdict(list)
    for x in walks:
        if x[3] >= 60:
            paces[x[0]].append(x[4] / x[3])
    assert max(paces[EVALDO]) == min(paces[EVALDO]) == BEATS and len(paces[EVALDO]) == 44
    assert all(max(r) - min(r) > 5 for p, r in paces.items() if p != EVALDO and len(r) >= 5)
    assert sum(len(r) >= 5 for r in paces.values()) >= 15
    assert not any(x[4] == BEATS * x[3] for x in walks if not x[6])

    # On the three days without the clock, Evaldo keeps walking, as always.
    away = [x for x in walks if x[0] == EVALDO and CLOCK_AWAY[0] <= x[1] <= CLOCK_AWAY[1]]
    assert len({x[1] for x in away}) == 3


def main():
    rng = random.Random(SEED)
    walks = generate(rng)
    old, new = make_messy(rng, walks)
    check(walks, old, new)

    def save(name, header, data):
        with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(data)

    save("old_app.csv", ["record", "participant", "date", "start", "minutes", "steps", "meters"],
           [(f"A{n:04d}", *x) for n, x in enumerate(old, 1)])
    save("new_app.csv", ["record", "code", "date", "start", "seconds", "steps", "meters"],
           [(f"N{n:04d}", *x[:3], x[3] * 60, *x[4:]) for n, x in enumerate(new, 1)])
    save("participants.csv", ["person", "name", "age", "neighborhood", "occupation"],
           [(code, *p[:4]) for code, p in PARTICIPANTS.items()])
    all_days = [START + timedelta(days=n) for n in range((END - START).days + 1)]
    save("days.csv", ["day", "week", "weekday", "weather"],
           [(d, f"W{n // 7 + 1}", WEEKDAYS[d.weekday()], "rain" if d in RAIN else "dry") for n, d in enumerate(all_days)])

    (FOLDER / "sealed_evidence.txt").write_text(
        "PIRES WATCH AND CLOCK REPAIR\nRepair ticket 0312\n\n"
        "Item: wall clock, with a pendulum\n"
        "Client: Hotel Farol\n"
        "Received: April 14, 2027\n"
        f"Problem: it ran slow. Set to {BEATS} beats per minute.\n"
        "Returned to the client: May 11, early in the morning\n"
        "Back at the workshop: May 13, at the end of the day\n\n"
        "Note, in the hotel receptionist's handwriting:\n"
        "\"The ticking is just right, thank you. We only brought it back because there was a\n"
        "little gadget tied to the pendulum. Is it yours? It never stops counting.\"\n", encoding="utf-8", newline="\n")
    print("Files created: old_app.csv, new_app.csv, participants.csv, days.csv and sealed_evidence.txt.")


if __name__ == "__main__":
    main()
