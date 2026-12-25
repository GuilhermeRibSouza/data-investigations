"""Generates the files for Case 15.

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
SEASONS = {2026: (date(2026, 6, 1), date(2026, 10, 9)), 2027: (date(2027, 6, 1), date(2027, 10, 8))}
NEW_SCALE = date(2027, 8, 2)
EMPTY_BUCKET = 2  # pounds, which the new scale adds to the honey
SEED = 81  # a draw in which the comparisons come out clear

MONTHS = {6: "06_Jun", 7: "07_Jul", 8: "08_Aug", 9: "09_Sep", 10: "10_Oct"}
JUNE, WALT = "A07", "A19"
# name, lid mark, years in the co-op, hives in 2026, hives in 2027, pounds per bucket, pounds per hive
BEEKEEPERS = {f"A{n:02d}": (p[0], p[1], *map(int, p[2:])) for n, p in enumerate((x.split(",") for x in """Abigail Stone,star,12,14,15,44,40
Bernard Cole,anchor,8,10,10,22,38
Clara Whitman,leaf,5,8,9,18,42
Dennis Boyd,horseshoe,15,16,15,47,37
Edith Lang,moon,21,9,9,20,41
Frances Reed,clover,3,6,8,30,39
June Hollis,bell,20,26,26,39,44
Gordon Pike,axe,17,18,17,50,36
Harold Finch,key,25,12,12,33,41
Irene Walsh,pinecone,9,11,12,26,43
Jacob Marsh,fish,4,7,8,24,37
Kate Sutton,sun,6,13,13,41,42
Leonard Hayes,wheel,14,15,14,48,38
Marina Duarte,flower,7,12,14,36,45
Norman Bell,pine,18,10,10,19,40
Olive Grant,apple,11,9,9,28,41
Peggy Shaw,feather,13,14,13,43,39
Quentin Moss,owl,2,5,7,21,36
Walt Perkins,windmill,31,22,3,37,42
Ruth Abbott,heart,16,11,11,31,43
Samuel Dean,boat,10,16,16,49,37
Thelma York,cup,22,8,8,17,42
Vernon Clark,mountain,19,13,12,45,38
Wendy Price,butterfly,1,4,6,25,35""".split("\n")), 1)}


def open_days(start, end):
    """The days the co-op is open: Monday to Saturday."""
    return [d for d in (start + timedelta(days=n) for n in range((end - start).days + 1)) if d.weekday() < 6]


def generate(rng):
    """Returns the true deliveries, with the owner, the real weight and the fate of each bucket."""
    deliveries = []
    for season, (start, end) in SEASONS.items():
        days = open_days(start, end)
        for code, (_, mark, _, h26, h27, bucket, per_hive_yield) in BEEKEEPERS.items():
            total = (h26 if season == 2026 else h27) * per_hive_yield * rng.uniform(0.92, 1.08) * (1 if season == 2026 else 0.97)
            for day in rng.choices(days, k=max(3, round(total / bucket))):
                weight = min(56, max(12, round(bucket * rng.uniform(0.78, 1.22))))
                deliveries.append({"owner": code, "beekeeper": code, "date_in": day, "weight": weight, "mark": mark})
    deliveries.sort(key=lambda e: (e["date_in"], rng.random()))
    for n, e in enumerate(deliveries, 1):
        e["delivery"] = f"E{n:04d}"
        e["received_by"] = rng.choices(["June", "Pete", "Rosa"], [50, 28, 22])[0]
        date_out = e["date_in"] + timedelta(days=rng.randint(1, 8))
        e["date_out"] = date_out + timedelta(days=date_out.weekday() == 6)
        e["jars"] = e["weight"] - (rng.random() < e["weight"] * 0.012)  # the wax that stays in the filter
        e["new"] = e["date_in"] >= NEW_SCALE
        e["scale"] = e["weight"] + EMPTY_BUCKET * e["new"]

    # June moves 14 of her deliveries to Walt.
    hers = [e for e in deliveries if e["owner"] == JUNE and date(2027, 6, 21) <= e["date_in"] <= date(2027, 10, 1)]
    for e in rng.sample(hers, 14):
        e["beekeeper"] = WALT

    # A few swapped lids, with someone else's mark.
    ordinary = [e for e in deliveries if e["owner"] not in (JUNE, WALT)]
    for e in rng.sample(ordinary, 9):
        e["mark"] = BEEKEEPERS[rng.choice([c for c in BEEKEEPERS if c not in (e["owner"], JUNE, WALT)])][1]

    # On some nights, a storm knocks out the power and the fence goes off. On four of them, the bear comes.
    nights = [SEASONS[2027][0] + timedelta(days=n) for n in range(137)]
    dark = set(rng.sample(nights[20:130], 14))
    visits = sorted(rng.sample(sorted(n for n in dark if n >= date(2027, 7, 1)), 4))
    for n, night in enumerate(visits):
        inside = [e for e in deliveries if e["date_in"] <= night < e["date_out"] and e["owner"] != JUNE and "bear" not in e]
        for e in rng.sample(inside, 2 if n == 2 else 1):
            e["bear"] = night
    return deliveries, nights, dark, visits


def record(rng, deliveries):
    """Writes the deliveries as each scale exported them, with a few duplicate rows."""
    old, new = [], []
    duplicated = set(id(e) for e in rng.sample([e for e in deliveries if e["new"] and "bear" not in e and e["owner"] != JUNE], 4))
    for e in deliveries:
        for _ in range(1 + (id(e) in duplicated)):
            code = e["beekeeper"]
            if e["new"]:
                code = rng.choices([code, code.lower(), f" {code}", f"{code} "], [72, 14, 7, 7])[0]
            (new if e["new"] else old).append((e["delivery"], code, e["date_in"], e["received_by"], e["scale"]))
    rows = [(f"R{n:04d}", *x) for n, x in enumerate(old + new, 1)]
    return rows[:len(old)], rows[len(old):]


def change(rng, deliveries):
    """The history of changes: the system stores who changed what field, but not what was there before."""
    rows = []
    for e in deliveries:
        if e["beekeeper"] != e["owner"]:
            rows.append((e["delivery"], e["date_in"], f"17h{rng.randint(31, 58)}", "June", "beekeeper"))
    others = [e for e in deliveries if e["date_in"].year == 2027 and e["beekeeper"] == e["owner"] and "bear" not in e]
    for n, e in enumerate(rng.sample(others, 7)):
        rows.append((e["delivery"], e["date_in"], f"{rng.randint(9, 16):02d}h{rng.randint(0, 59):02d}", "Pete" if n < 4 else "Rosa", "date"))
    rows.sort(key=lambda x: (x[1], x[2]))
    return [(f"M{n:02d}", *x) for n, x in enumerate(rows, 1)]


def count(deliveries, nights, dark):
    """The bucket count in the shed, at the end of the day and the next morning."""
    rows = []
    for night in nights:
        inside = [e for e in deliveries if e["date_in"] <= night < e["date_out"] and e.get("bear", night) >= night]
        taken = sum(e.get("bear") == night for e in inside)
        rows.append((night, "off" if night in dark else "on", len(inside), len(inside) - taken))
    return rows


def check(deliveries, old, new, changes, shed):
    """Makes sure every clue supports the solution and that the wrong explanations can be ruled out."""
    this_season = [e for e in deliveries if e["date_in"].year == 2027]
    bottled = [e for e in this_season if "bear" not in e]
    received = sum(x[5] for x in old + new if x[3].year == 2027)
    missing = received - sum(e["jars"] for e in bottled)
    tare = EMPTY_BUCKET * sum(e["new"] for e in bottled)
    bear = sum(e["scale"] for e in this_season if "bear" in e)
    repeated = received - sum(e["scale"] for e in this_season)
    wax = sum(e["weight"] - e["jars"] for e in bottled)
    assert missing == tare + bear + repeated + wax and 760 <= missing <= 860
    assert tare > 0.45 * missing and bear < 0.27 * missing and repeated < 0.2 * missing

    # The 14 deliveries June changed all went into jars, and they seem to explain much of the shortfall.
    hers = [e for e in deliveries if e["beekeeper"] != e["owner"]]
    assert len(hers) == 14 and all("bear" not in e for e in hers)
    assert 0.6 < sum(e["scale"] for e in hers) / missing < 0.72

    # The difference per bucket jumps in August and doesn't depend on weight, who received it or time in the shed.
    def average(group):
        group = list(group)
        return sum(e["scale"] - e["jars"] for e in group) / len(group)
    new_ones = [e for e in bottled if e["new"]]
    assert all(2 <= e["scale"] - e["jars"] <= 3 for e in new_ones) and average(e for e in bottled if not e["new"]) < 0.6
    assert max(average(e for e in new_ones if e["received_by"] == r) for r in ("June", "Pete", "Rosa")) - average(new_ones) < 0.12
    short, long = ([e for e in new_ones if ((e["date_out"] - e["date_in"]).days <= 4) == c] for c in (True, False))
    assert abs(average(short) - average(long)) < 0.12

    # Per hive, only June and Walt are out of the ordinary in 2027. In 2026, nobody is.
    for season, column in ((2026, 3), (2027, 4)):
        honey = Counter()
        for e in deliveries:
            if e["date_in"].year == season:
                honey[e["beekeeper"]] += e["scale"]
        per_hive = {c: honey[c] / a[column] for c, a in BEEKEEPERS.items()}
        order = sorted(per_hive, key=per_hive.get)
        if season == 2027:
            assert order[0] == JUNE and order[-1] == WALT and per_hive[WALT] > 3 * per_hive[order[-2]]
            assert per_hive[JUNE] < 0.8 * per_hive[order[1]]
        else:
            assert per_hive[order[-1]] < 1.5 * per_hive[order[0]]

    # Buckets only vanish with the fence off, and not every time it is off.
    gone = {g[0]: g[2] - g[3] for g in shed if g[2] != g[3]}
    assert len(gone) == 4 and sum(gone.values()) == 5 and all(g[1] == "off" for g in shed if g[0] in gone)
    assert min(g[2] for g in shed if g[1] == "off") >= 4 and shed[-1][3] == 0
    assert sum(x[4] == "June" for x in changes) == 14 and len({x[1] for x in changes}) == len(changes)
    return missing


def main():
    rng = random.Random(SEED)
    deliveries, nights, dark, visits = generate(rng)
    old, new = record(rng, deliveries)
    changes = change(rng, deliveries)
    shed = count(deliveries, nights, dark)
    check(deliveries, old, new, changes, shed)

    def save(name, header, data):
        with open(FOLDER / name, "w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(data)

    save("old_scale.csv", ["record", "delivery", "beekeeper", "date", "received_by", "pounds"], old)
    save("new_scale.csv", ["record", "delivery", "member", "date", "received_by", "weight"], new)
    save("bottling.csv", ["delivery", "bottling_date", "days_in_shed", "mark", "pounds_in_jars"],
         [(e["delivery"], e["date_out"], (e["date_out"] - e["date_in"]).days, e["mark"], e["jars"])
          for e in sorted(deliveries, key=lambda e: (e["date_out"], e["delivery"])) if "bear" not in e])
    save("beekeepers.csv", ["beekeeper", "name", "lid_mark", "years_in_coop", "hives_2026", "hives_2027"],
         [(c, *a[:5]) for c, a in BEEKEEPERS.items()])
    save("days.csv", ["day", "season", "month"],
         [(d, f"{year} season", MONTHS[d.month]) for year in SEASONS for d in
          (date(year, 6, 1) + timedelta(days=n) for n in range(153)) if d.month in MONTHS])
    save("shed.csv", ["night", "fence", "buckets_evening", "buckets_morning"], shed)
    save("changes.csv", ["change", "delivery", "date", "time", "who", "field"], changes)
    found = [f"{d:%B} {d.day}" for d in (visits[0] + timedelta(days=1), visits[2] + timedelta(days=1))]
    save("statements.csv", ["person", "role", "statement"], [
        ("Harold Finch", "treasurer and beekeeper", "Numbers don't have feelings. Honey is missing, and someone changed the records. She confirms it herself."),
        ("June Hollis", "reception desk and beekeeper", "I changed 14, yes. Honey, I didn't take a spoonful. I'll explain the rest after I talk to someone."),
        ("Pete Novak", "reception desk", "The new scale is a beauty: put the bucket on, press a button and that's it. On the old one, it took three steps. Too bad the internet here can't keep up."),
        ("Rosa Lind", "reception desk", "A storm knocks out the power, and the shed fence goes off with it. I've already asked for a battery. If you ask me, the honey evaporates in the heat, sitting in there."),
        ("Abe Turner", "washes the buckets", "They're all the same, on loan from the co-op. I wash about 40 a week, and each one weighs two pounds, empty. Just ask my back. Sometimes the lids get mixed up, but it's rare."),
        ("Nell Brooks", "bottling", "I weigh the honey once it's in the jars. A little wax stays in the filter, less than a pound per bucket. It's always been that way."),
        ("Walt Perkins", "beekeeper", "The winter was hard on my bees. This year, I had almost nothing to take to the co-op."),
        ("Dale Whitcomb", "neighbor", f"I found a lid all chewed up by the creek on the morning of {found[0]}. And two more on the morning of {found[1]}. There's no shortage of bear tracks."),
        ("Marina Duarte", "beekeeper", "I've known June for seven years. If she says she'll explain later, I'll wait."),
    ])
    print("Eight .csv files created.")


if __name__ == "__main__":
    main()
