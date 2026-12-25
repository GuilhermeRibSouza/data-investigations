"""Generates the database for Case 21. Everything here is fiction: people, company and vessels were made up.

WARNING, STUDENT: this file contains the solution to the case. Only read it after you finish!

All the tables come from the same timeline. The order is always this one:

    unloadings -> positions, fuel, checker's badge
    unloadings -> real fish -> production, lots, stock -> labels

That way, one record never contradicts another by accident: what doesn't match is what
the case hides. After generating, run verify.py, which tries to knock the solution down.
"""

import math
import os
import random
import sqlite3
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(HERE, "case21.db")
R = random.Random(21112025)      # weights, species and ice
S = random.Random(12112025)      # times, badges, routes, production and sales

START = date(2025, 8, 1)
END = date(2025, 11, 11)           # the last day with an unloading
LAST = date(2025, 11, 12)        # the last day of the records

# ---------------------------------------------------------------- people ----

PEOPLE = [
    ("Aldo Vanzin", "director", "morning", "C-001"),
    ("Sílvia Tomazzoni", "production manager", "morning", "C-003"),
    ("Ivo Haas", "cold storage supervisor", "afternoon", "C-087"),
    ("Nivaldo Brum", "fish checker", "night", "C-114"),
    ("Marlene Cardoso", "labeling", "morning", "C-140"),
    ("Jandir Possamai", "guard", "night", "C-160"),
    ("Edite Fronza", "weigh scale", "morning", "C-021"),
    ("Rubens Scheidt", "fish checker", "morning", "C-112"),
    ("Clóvis Mafra", "fish checker", "afternoon", "C-113"),
    ("Neuza Bitencourt", "labeling", "morning", "C-141"),
    ("Odete Girardi", "labeling", "afternoon", "C-142"),
    ("Valmor Búrigo", "forklift", "afternoon", "C-095"),
    ("Jair Steiner", "forklift", "night", "C-096"),
    ("Leocádia Pavan", "shipping", "morning", "C-070"),
    ("Tarcísio Lemos", "shipping", "afternoon", "C-071"),
    ("Doralice Mendes", "cold storage", "morning", "C-088"),
    ("Everaldo Rocha", "cold storage", "night", "C-089"),
    ("Sandra Bortolini", "office", "morning", "C-010"),
    ("Hélio Zanatta", "maintenance", "morning", "C-050"),
    ("Cleusa Deon", "cleaning", "night", "C-180"),
    ("Moacir Brandão", "guard", "afternoon", "C-161"),
    ("Iraci Sagaz", "weigh scale", "afternoon", "C-022"),
]

SHIFTS = {"morning": (7, 15), "afternoon": (15, 23), "night": (23, 7)}

# Whose badge opens each chamber (the manager's does, but she doesn't go in).
CHAMBER_2 = {"Ivo Haas", "Doralice Mendes", "Everaldo Rocha"}

# --------------------------------------------------------------- vessels ----
# (name, owner, captain, length_m, gross_tonnage, tracker on the register)
VESSELS = [
    ("Novo Horizonte", "Dorival Küster", "Dorival Küster", 24.0, 98, "4412"),
    ("Guarapari", "Dorival Küster", "Elpídio Küster", 23.4, 94, "7781"),
    ("Mar Aberto", "Pesca Marujo Ltda", "Osni Pereira", 22.1, 86, "4418"),
    ("Boa Esperança", "Pesca Marujo Ltda", "Lauro Tridapalli", 21.8, 82, "4421"),
    ("Rainha do Mar", "Armação Três Marias", "Gelson Vieira", 26.5, 120, "5102"),
    ("Pérola Negra", "Armação Três Marias", "Natal Furtado", 25.9, 116, "5108"),
    ("Vitória Régia", "Armação Três Marias", "Darci Luz", 19.6, 71, "5111"),
    ("São Jorge", "Irmãos Sgrott", "Vilmar Sgrott", 18.2, 63, "6203"),
    ("Catarina", "Irmãos Sgrott", "Nelson Sgrott", 17.8, 59, "6209"),
    ("Tainha de Ouro", "Jacinto Régis", "Jacinto Régis", 16.4, 52, "6215"),
    ("Netuno", "Pesca Oceano Azul", "Adílson Brandt", 28.3, 141, "7010"),
    ("Andorinha do Mar", "Pesca Oceano Azul", "Rogério Maia", 27.1, 133, "7014"),
    ("Flor de Maio", "Zenaide Coelho", "Zenaide Coelho", 14.2, 38, ""),
    ("Dois Irmãos", "Agenor Pacheco", "Agenor Pacheco", 13.6, 34, ""),
]

# Species and the price per kilo that the plant pays the vessel.
PRICE = {
    "Brazilian sardine": 3.80,
    "croaker": 6.50,
    "weakfish": 9.00,
    "bluefish": 12.00,
    "chub mackerel": 4.20,
    "mixed": 1.20,
}

SCHEME = {"Novo Horizonte", "Mar Aberto", "Boa Esperança"}
ICE_CHANGE = date(2025, 9, 15)   # when the "new ice policy" started
CLOSED_SEASON = date(2025, 10, 1)        # start of the closed season for the Brazilian sardine
LAST_LANDING = date(2025, 10, 3)   # the rule still allows landings up to this day
SWAP = date(2025, 10, 7)         # trackers 4412 and 7781 swap hulls


def at(d, h, m):
    return datetime(d.year, d.month, d.day, h, m)


def stamp(dt):
    return dt.strftime("%Y-%m-%d %H:%M")


def working_day(d):
    """The line, the labeling room and shipping don't work on Sundays."""
    return d + timedelta(days=1) if d.weekday() == 6 else d


# ------------------------------------------------------------ unloadings ----

def build_unloadings():
    """Draws the trips (vessel, day, species, weight and ice) and then books the times.

    There is a single unloading berth, so two vessels never unload at the same time.
    """
    trips = []
    for vessel, owner, captain, length, tonnage, tracker in VESSELS:
        day = START + timedelta(days=R.randint(0, 5))
        while day <= END:
            # The three vessels in the scheme alternate: most trips come back as
            # heavy "mixed" fish, with ordinary trips in between.
            in_scheme = vessel in SCHEME and day >= CLOSED_SEASON and R.random() < 0.72
            if in_scheme:
                species = "mixed"
                gross = R.randint(16200, 21400)
            elif length < 15:
                species = R.choice(["croaker", "weakfish", "mixed"])
                gross = R.randint(1800, 4600)
            else:
                if day < CLOSED_SEASON:
                    species = R.choice(
                        ["Brazilian sardine", "Brazilian sardine", "croaker",
                         "chub mackerel", "weakfish", "bluefish", "mixed"])
                else:
                    species = R.choice(
                        ["croaker", "chub mackerel", "chub mackerel", "weakfish",
                         "bluefish", "mixed"])
                gross = R.randint(6400, 19800) if species != "mixed" else R.randint(1400, 3200)

            if day < ICE_CHANGE:
                frac = R.uniform(0.070, 0.102)
            elif in_scheme:
                frac = R.uniform(0.221, 0.268)
            else:
                frac = R.uniform(0.171, 0.212)
            ice = int(round(gross * frac, -1))

            h = R.choice([4, 5, 6, 7, 16, 17, 18, 22, 23])
            arrival = at(day, h, R.choice([0, 10, 20, 30, 40, 50]))
            wait = R.randint(20, 70)
            # The scale weighs 150 to 250 kilos a minute, plus ten minutes to set up.
            duration = 10 + round(gross / (150 + (R.randint(70, 180) - 70) / 1.1))
            end = arrival + timedelta(minutes=wait + duration)
            # The night of the 11th belongs to the Novo Horizonte: nobody else unloads.
            if (datetime(2025, 11, 11, 21, 0) <= arrival <= datetime(2025, 11, 12, 5, 0)
                    or datetime(2025, 11, 11, 21, 0) <= end <= datetime(2025, 11, 12, 5, 0)):
                arrival -= timedelta(days=1)
            trips.append({"vessel": vessel, "wanted": arrival, "wait": wait,
                          "duration": duration, "species": species, "gross": gross,
                          "ice": ice, "scheme": in_scheme, "fixed": False})
            day += timedelta(days=R.randint(4, 9))

    # The night of the case: the Novo Horizonte docks at berth 2 and unloads 19.2 t of "mixed".
    trips.append({"vessel": "Novo Horizonte", "wanted": datetime(2025, 11, 11, 22, 10),
                  "wait": 55, "duration": 95, "species": "mixed", "gross": 19200,
                  "ice": 5050, "scheme": True, "fixed": True})

    for v in trips:
        if not v["scheme"] or v["fixed"]:
            continue
        d = max(v["wanted"].date(), LAST_LANDING + timedelta(days=1))
        if d == END:                          # the Mar Aberto on the 11th arrives early
            v["fixed"] = True
        elif d == SWAP:                      # both vessels need to be at the dock
            v["wanted"] = at(d, 1, 0)
        else:                                 # closed-season cargo prefers the small hours
            v["wanted"] = at(d, S.choice([0, 1, 2, 22, 23]), S.choice([0, 10, 20, 30, 40, 50]))

    busy = []

    def free(start, end):
        gap = timedelta(minutes=20)
        return all(end + gap <= a or start >= b + gap for a, b in busy)

    def book(v, arrival):
        v["arrival"] = arrival
        v["start"] = arrival + timedelta(minutes=v["wait"])
        v["end"] = v["start"] + timedelta(minutes=v["duration"])
        busy.append((v["arrival"], v["end"]))

    busy.append((datetime(2025, 11, 11, 21, 0), datetime(2025, 11, 11, 22, 9)))
    for v in sorted(trips, key=lambda v: (not v["fixed"], not v["scheme"], v["wanted"])):
        if v["fixed"]:
            book(v, v["wanted"])
            continue
        d = v["wanted"].date()
        options = [at(d, m // 60, m % 60) for m in range(0, 1440, 10)]
        total = timedelta(minutes=v["wait"] + v["duration"])
        options = [t for t in options if free(t, t + total)]
        book(v, min(options, key=lambda t: abs(t - v["wanted"])))

    trips.sort(key=lambda v: v["arrival"])
    unloadings, payments = [], []
    for n, v in enumerate(trips, 1):
        v["id"] = f"D{n:04d}"
        h = v["start"].hour
        v["checker"] = ("Rubens Scheidt" if 7 <= h < 15 else
                        "Clóvis Mafra" if 15 <= h < 23 else "Nivaldo Brum")
        unloadings.append((v["id"], v["vessel"], stamp(v["arrival"]), stamp(v["start"]),
                           stamp(v["end"]), v["species"], v["gross"], v["ice"], v["checker"]))
        net, price = v["gross"] - v["ice"], PRICE[v["species"]]
        payments.append((v["id"], net, price, round(net * price, 2)))
        # The fish that really exists. Before the change, the declared ice is the
        # real ice; after it, the real ice stays the same, and only the paper changes.
        real_ice = (v["ice"] / v["gross"] if v["arrival"].date() < ICE_CHANGE
                    else S.uniform(0.070, 0.102))
        v["fish"] = v["gross"] * (1 - real_ice) * S.uniform(0.988, 0.998)
    return trips, unloadings, payments


# ------------------------------------------------------------- positions ----

PIER = (-26.9062, -48.6531)          # berth 2, inside the river
ANCHORAGE = (-26.9040, -48.6615)       # where the vessel waits after unloading
RIVER_MOUTH = (-26.9005, -48.6290)
MILE = 1.852


def km_between(a, b):
    dy = (b[0] - a[0]) * 111.0
    dx = (b[1] - a[1]) * 111.0 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def move(p, km, heading):
    """Moves km from p. Heading in radians: 0 is north, pi/2 is east."""
    lat = p[0] + km * math.cos(heading) / 111.0
    return lat, p[1] + km * math.sin(heading) / (111.0 * math.cos(math.radians(lat)))


def along_route(points, km):
    """Position after moving km along a line of points."""
    for a, b in zip(points, points[1:]):
        leg = km_between(a, b)
        if km <= leg:
            f = km / leg if leg else 0
            return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        km -= leg
    return points[-1]


def build_positions(trips):
    """PREPS: one position per hour, from November 1 to 12.

    The route comes from the unloadings: the vessel is at the berth while it unloads,
    waits at the anchorage, goes out to sea at 7 or 8 knots, fishes at 2 to 4 and comes
    back in time for the next unloading. The device follows the hull it is installed in.
    """
    rows = []
    first, last = datetime(2025, 11, 1), datetime(2025, 11, 12, 23)
    for vessel, _owner, _captain, _length, _tonnage, registered in VESSELS:
        if not registered:
            continue
        device = {"Novo Horizonte": "7781", "Guarapari": "4412"}.get(vessel, registered)
        own = [v for v in trips if v["vessel"] == vessel]
        for v, following in zip(own, own[1:] + [None]):
            back = following["arrival"] if following else None
            if back and back < first:
                continue
            the_night = v["end"] == datetime(2025, 11, 12, 0, 40)
            if the_night:                                     # unloaded and vanished
                leaves_berth = leaves = datetime(2025, 11, 12, 1, 10)
            else:
                leaves_berth = v["end"] + timedelta(minutes=15)
                wait = 4 if vessel == "Guarapari" else S.uniform(6, 20)
                leaves = v["end"] + timedelta(hours=wait)
                if back:
                    leaves = min(leaves, back - timedelta(hours=48))
            miles = 38 if vessel == "Guarapari" else S.uniform(22, 52)
            heading = math.radians(97 if vessel == "Guarapari" else S.uniform(70, 112))
            ground = move(PIER, miles * MILE, heading)
            outbound = [ANCHORAGE if not the_night else PIER, PIER, RIVER_MOUTH, ground]
            outbound_km = sum(km_between(a, b) for a, b in zip(outbound, outbound[1:]))
            speed = S.uniform(7.3, 8.2) * MILE
            t = v["arrival"].replace(minute=0)
            if t < v["arrival"]:
                t += timedelta(hours=1)
            p, bearing, homeward = ground, S.uniform(0, 6.28), None
            while t <= last and (back is None or t < back):
                if t <= leaves_berth:
                    q = (PIER[0] + S.uniform(-.0003, .0003), PIER[1] + S.uniform(-.0003, .0003))
                elif t <= leaves:
                    q = (ANCHORAGE[0] + S.uniform(-.0006, .0006),
                         ANCHORAGE[1] + S.uniform(-.0006, .0006))
                elif (t - leaves).total_seconds() / 3600 * speed < outbound_km:
                    q = along_route(outbound, (t - leaves).total_seconds() / 3600 * speed)
                    p = q
                else:
                    if homeward is None and back:
                        remaining = (back - t).total_seconds() / 3600
                        route = [p, RIVER_MOUTH, PIER]
                        homeward_km = sum(km_between(a, b) for a, b in zip(route, route[1:]))
                        if (remaining - 1) * 8.0 * MILE <= homeward_km:
                            homeward = (t, route, homeward_km / remaining)
                    if homeward:
                        t0, route, homeward_speed = homeward
                        q = along_route(route, (t - t0).total_seconds() / 3600 * homeward_speed)
                    else:
                        bearing += S.uniform(-0.9, 0.9)
                        if km_between(p, ground) > 2.5 * MILE:      # doesn't leave the school of fish
                            dy = ground[0] - p[0]
                            dx = (ground[1] - p[1]) * math.cos(math.radians(p[0]))
                            bearing = math.atan2(dx, dy) + S.uniform(-0.4, 0.4)
                        p = move(p, S.uniform(2.0, 4.4) * MILE, bearing)
                        q = p
                if t >= first:
                    rows.append((device, stamp(t), round(q[0], 4), round(q[1], 4)))
                t += timedelta(hours=1)
    rows.sort(key=lambda r: (r[1], r[0]))
    return rows


# ----------------------------------------------- production, lots, stock ----

CODE = {"Brazilian sardine": "SV", "croaker": "CV", "weakfish": "PO",
        "bluefish": "AN", "chub mackerel": "CA", "mixed": "MX"}


def freezing_day(end):
    """The day the cargo becomes boxes: the same day if it arrived by eight."""
    d = end.date() if end.hour < 8 else end.date() + timedelta(days=1)
    return working_day(d)


def build_plant(trips):
    """Everything that enters the plant comes from the unloadings, species by species.

    Ordinary cargo: goes through the line, becomes the lot of the day and enters the stock.
    Scheme cargo: doesn't go through the line on paper. It becomes boxes of sardine inside
    a September lot.
    """
    by_lot = {}
    for v in trips:
        if not v["scheme"]:
            by_lot.setdefault((freezing_day(v["end"]), v["species"]), []).append(v)

    lots, production, stock, print_runs = [], [], [], []
    booked = {}                              # hours of each line on each day
    for (day, species), loads in sorted(by_lot.items(), key=lambda x: (x[0][0], CODE[x[0][1]])):
        kg = sum(v["fish"] for v in loads)
        boxes = int(kg // 20)
        lot = f"{CODE[species]}-{day:%m%d}"
        lots.append((lot, day.isoformat(), species, boxes))
        tonnes = round(kg / 1000, 2)
        # Goes to the line with more free time. The line runs from 7:00 to 23:00, at most.
        line = min(("line 1", "line 2"), key=lambda n: booked.get((day, n), 0))
        hours = round(tonnes / S.uniform(2.4, 3.1), 1)
        booked[day, line] = booked.get((day, line), 0) + hours
        production.append((day.isoformat(), line, species, hours, tonnes))
        stock.append([day, lot, species, boxes, "received"])
        early = 14 if any(v["end"].date() == day for v in loads) else 8
        print_runs.append((day, lot, boxes, early))
        # Sold little by little. Sardine leaves more slowly: it is stock for the closed season.
        slow = species == "Brazilian sardine"
        d, left = day, boxes
        for _ in range(S.randint(1, 3)):
            d = working_day(d + timedelta(days=S.randint(8, 24) if slow else S.randint(3, 14)))
            out = min(left, int(boxes * S.uniform(0.22, 0.40)))
            if d > LAST or out < 10:
                break
            stock.append([d, lot, species, -out, "sold"])
            left -= out

    # The scheme: the last four sardine lots of September serve as a hiding place.
    sardine = [l for l in lots if l[2] == "Brazilian sardine" and l[1] < "2025-10-01"]
    chosen = [l[0] for l in sorted(sardine, key=lambda l: l[1])[-4:]]
    i = 0
    for v in trips:
        if not v["scheme"]:
            continue
        boxes = int(v["fish"] // 20)
        if v["arrival"].date() == END and v["vessel"] == "Mar Aberto":
            # Frozen during the 11th. Ivo labels 420 boxes at night, away from the
            # day team; the rest goes out the next morning, the usual way.
            parts = [(END, chosen[-1], 240, None), (LAST, chosen[-1], 180, None),
                     (LAST, chosen[-1], boxes - 420, 8)]
        elif v["arrival"].date() == END:
            parts = [(LAST, chosen[0], boxes, 13)]
        else:
            entry = min(working_day(freezing_day(v["end"]) + timedelta(days=S.randint(1, 2))), LAST)
            parts = [(entry, chosen[i % 4], boxes, 8)]
            i += 1
        for entry, lot, count, early in parts:
            stock.append([entry, lot, "Brazilian sardine", count, "received"])
            print_runs.append((entry, lot, count, early))
            if entry == LAST:
                continue
            # This fish is sold right away, before it draws attention in the count.
            leaves = working_day(entry + timedelta(days=S.randint(5, 14)))
            if leaves <= LAST:
                stock.append([leaves, lot, "Brazilian sardine",
                              -int(count * S.uniform(0.62, 0.88)), "sold"])

    # Documents numbered in the order they were issued.
    stock.sort(key=lambda r: (r[0], r[4], r[1]))
    pr, nf, rows = 5200, 4100, []
    for day, lot, species, boxes, operation in stock:
        if operation == "received":
            pr += 1
            document = f"PR-{pr}"
        else:
            nf += 1
            document = f"NF-{nf}"
        chamber = "chamber 2" if species == "Brazilian sardine" else "chamber 1"
        rows.append((day.isoformat(), chamber, lot, species, boxes, boxes * 20,
                     operation, document))
    return lots, production, rows, print_runs


# ---------------------------------------------------------------- badges ----

def build_badges(trips):
    """From November 1 at 00:00 to November 12 at 23:59.

    Each person comes in before the shift and leaves after it. The checker only leaves after
    the last weighing that started, and works on Sundays if there is an unloading.
    """
    events = []
    d = date(2025, 10, 31)
    while d <= LAST:
        for name, role, shift, _ in PEOPLE:
            h0, h1 = SHIFTS[shift]
            opens = at(d, h0, 0)
            closes = opens + timedelta(hours=8)
            own = [v for v in trips if v["checker"] == name and opens <= v["start"] < closes]
            if d.weekday() == 6 and role not in ("guard", "cold storage") and not own:
                continue
            if name == "Nivaldo Brum" and d >= END:
                continue
            if name == "Ivo Haas" and d == END:
                continue
            enters = opens - timedelta(minutes=S.randint(2, 22))
            out = closes + timedelta(minutes=S.randint(1, 32))
            for v in own:
                out = max(out, v["end"] + timedelta(minutes=S.randint(6, 20)))
            if name == "Odete Girardi" and d == END:
                out = datetime(2025, 11, 11, 23, 9)
            events.append((stamp(enters), name, "gatehouse", "in"))
            events.append((stamp(out), name, "gatehouse", "out"))

            if d == END and name in ("Everaldo Rocha", "Jair Steiner"):
                continue                    # the night of the case is written below
            if role in ("cold storage", "cold storage supervisor", "forklift"):
                t = opens + timedelta(minutes=S.randint(20, 90))
                for _ in range(S.randint(2, 4)):
                    stays = S.randint(4, 25)
                    if t + timedelta(minutes=stays + 15) > closes:
                        break
                    chamber = S.choice(["chamber 1", "chamber 2"]) if name in CHAMBER_2 else "chamber 1"
                    events.append((stamp(t), name, chamber, "in"))
                    events.append((stamp(t + timedelta(minutes=stays)), name, chamber, "out"))
                    t += timedelta(minutes=stays + S.randint(40, 150))
            if role == "shipping":
                t = opens + timedelta(minutes=S.randint(30, 120))
                for _ in range(S.randint(1, 3)):
                    stays = S.randint(5, 40)
                    events.append((stamp(t), name, "shipping", "in"))
                    events.append((stamp(t + timedelta(minutes=stays)), name, "shipping", "out"))
                    t += timedelta(minutes=stays + S.randint(30, 100))
        d += timedelta(days=1)

    # The night of November 11 to 12.
    events += [
        ("2025-11-11 14:52", "Ivo Haas", "gatehouse", "in"),
        ("2025-11-11 16:20", "Ivo Haas", "chamber 2", "in"),
        ("2025-11-11 16:41", "Ivo Haas", "chamber 2", "out"),
        ("2025-11-11 19:12", "Ivo Haas", "chamber 1", "in"),
        ("2025-11-11 19:30", "Ivo Haas", "chamber 1", "out"),
        ("2025-11-11 22:05", "Ivo Haas", "gatehouse", "out"),
        ("2025-11-11 22:47", "Nivaldo Brum", "gatehouse", "in"),
        ("2025-11-12 00:14", "Nivaldo Brum", "gatehouse", "out"),
        ("2025-11-12 00:31", "Ivo Haas", "gatehouse", "out"),
        ("2025-11-11 23:36", "Ivo Haas", "chamber 2", "in"),
        ("2025-11-11 23:49", "Ivo Haas", "chamber 2", "out"),
        ("2025-11-12 00:19", "Ivo Haas", "chamber 2", "in"),
        ("2025-11-12 00:27", "Ivo Haas", "chamber 2", "out"),
        ("2025-11-11 23:21", "Everaldo Rocha", "chamber 1", "in"),
        ("2025-11-11 23:52", "Everaldo Rocha", "chamber 1", "out"),
        ("2025-11-12 00:34", "Everaldo Rocha", "chamber 1", "in"),
        ("2025-11-12 00:59", "Everaldo Rocha", "chamber 1", "out"),
        ("2025-11-12 03:10", "Everaldo Rocha", "chamber 1", "in"),
        ("2025-11-12 03:28", "Everaldo Rocha", "chamber 1", "out"),
        ("2025-11-11 23:26", "Jair Steiner", "chamber 1", "in"),
        ("2025-11-11 23:44", "Jair Steiner", "chamber 1", "out"),
        ("2025-11-12 00:02", "Jair Steiner", "chamber 1", "in"),
        ("2025-11-12 00:25", "Jair Steiner", "chamber 1", "out"),
        ("2025-11-12 04:05", "Jair Steiner", "chamber 1", "in"),
        ("2025-11-12 04:21", "Jair Steiner", "chamber 1", "out"),
    ]
    # At the gatehouse the window may cut a shift in half; in a room, it may not.
    def in_window(t):
        return "2025-11-01 00:00" <= t <= "2025-11-12 23:59"

    rooms = [e for e in events if e[2] != "gatehouse"]
    whole = [e for a, b in zip(rooms[::2], rooms[1::2])
             if in_window(a[0]) and in_window(b[0]) for e in (a, b)]
    return sorted([e for e in events if e[2] == "gatehouse" and in_window(e[0])] + whole)


# ---------------------------------------------------------------- labels ----

def build_labels(print_runs):
    """One label per box, on the day the box enters the stock.

    Whoever is on shift prints them: Marlene and Neuza in the morning, Odete in the afternoon.
    """
    rows = []
    for day, lot, boxes, early in print_runs:
        if early is None:
            when = "2025-11-11 23:58" if day == END else "2025-11-12 00:06"
            rows.append((when, lot, boxes, "Ivo Haas"))
            continue
        parts, left = [], boxes
        while left > 0:
            out = min(left, S.randint(240, 760))
            if left - out < 60:
                out = left
            parts.append(out)
            left -= out
        hours = sorted(S.sample([(h, m) for h in range(early, 22) for m in (5, 15, 25, 35, 45, 55)],
                                len(parts)))
        for out, (h, m) in zip(parts, hours):
            who = S.choice(["Marlene Cardoso", "Neuza Bitencourt"]) if h < 15 else "Odete Girardi"
            rows.append((stamp(at(day, h, m)), lot, out, who))
    return sorted(rows)


# --------------------------------------------------- tides, places, etc. ----

TIDES = [
    ("2025-11-10 04:10", 0.4, "low"), ("2025-11-10 10:20", 1.0, "high"),
    ("2025-11-10 16:30", 0.4, "low"), ("2025-11-10 22:30", 1.1, "high"),
    ("2025-11-11 05:00", 0.3, "low"), ("2025-11-11 11:10", 1.0, "high"),
    ("2025-11-11 17:20", 0.4, "low"), ("2025-11-11 23:20", 1.1, "high"),
    ("2025-11-12 05:50", 0.3, "low"), ("2025-11-12 12:00", 1.0, "high"),
    ("2025-11-12 18:10", 0.4, "low"), ("2025-11-13 00:10", 1.1, "high"),
]

PLACES = [
    ("river mouth", 0, "where the river meets the open sea"),
    ("berth 2", 2300, "the only unloading berth, with the dock gate beside it"),
    ("parking lot", 2350, "yard for cars and motorcycles, next to the gatehouse"),
    ("gatehouse", 2360, "entrance for people and cars, on the street, with the guard booth"),
    ("ramp 3", 2390, "public ramp at the end of the street, outside the wall, with ropes in the water"),
    ("chamber door", 2400, "facing the dock, with a lamp above it"),
    ("old jetty", 2420, "wooden platform behind the chambers, unused and unlit"),
    ("anchorage", 3200, "where the vessels wait at anchor after unloading"),
]


def build_fuel(trips):
    """The vessel refuels at the berth, between docking and the start of the unloading."""
    rows = [("2025-11-11 22:40", "Novo Horizonte", 2400, "pump 2")]
    liters = iter([3800, 3200, 2600, 2500, 3400, 1800, 1700])
    seen = {"Novo Horizonte"}
    for v in trips:
        if (v["arrival"].date() < date(2025, 11, 1) or v["vessel"] in seen
                or v["wait"] < 30 or v["vessel"] in ("Flor de Maio", "Dois Irmãos")):
            continue
        n = next(liters, None)
        if n is None:
            break
        seen.add(v["vessel"])
        t = v["arrival"] + timedelta(minutes=S.randrange(10, v["wait"] - 9, 5))
        rows.append((stamp(t), v["vessel"], n, S.choice(["pump 1", "pump 2"])))
    return sorted(rows)


def build_service(trips):
    """Work on a device only happens with the vessel at the dock."""
    def visit(vessel, after):
        return next(v for v in trips if v["vessel"] == vessel
                    and v["arrival"].date().isoformat() >= after)["end"].date().isoformat()
    return [
        (visit("Vitória Régia", "2025-08-18"), "Vitória Régia", "antenna replaced"),
        (visit("São Jorge", "2025-09-02"), "São Jorge",
         "device removed for wheelhouse painting and reinstalled"),
        # Dorival's two vessels on the same day: this is where the devices swapped
        # hulls. The record doesn't say so; the positions do.
        (SWAP.isoformat(), "Guarapari", "device removed for inspection and reinstalled"),
        (SWAP.isoformat(), "Novo Horizonte", "device removed for inspection and reinstalled"),
        (visit("Netuno", "2025-10-20"), "Netuno", "battery replaced"),
        (visit("Mar Aberto", "2025-11-01"), "Mar Aberto", "transmission test"),
    ]


STATEMENTS = [
    ("Jandir Possamai", "night guard",
     "At midnight I leave the booth and do my round inside, some forty minutes, every "
     "night. There was a vessel unloading at the dock, so I didn't go down there. At 5:40, from the booth, I saw the "
     "jacket floating at ramp 3 and called the police. Nivaldo's motorcycle was still in the yard, "
     "in its usual spot. The police took his wallet out of his pocket, with a hundred and eighty "
     "reais in it, and his watch was on his wrist."),
    ("Sílvia Tomazzoni", "production manager",
     "It's wet and slimy down there. I've asked the city for a handrail at ramp 3, three times. Nivaldo "
     "had worked with us for twenty-two years and knew every stone of that ground."),
    ("Ivo Haas", "cold storage supervisor",
     "I left at ten at night and went home. The people in the chambers after that are the ones "
     "on the night shift. My badge lives on the scale room table, anyone can grab it."),
    ("Dorival Küster", "captain of the Novo Horizonte",
     "That night I was at sea, thirty-eight miles out. Go ahead and check the tracker. "
     "I did argue with Nivaldo, over weight, and I argued to his face, on the radio, "
     "in front of everybody."),
    ("Marlene Cardoso", "labeling",
     "I'm not accusing anyone. I'll just say one thing, and you can write it down: a box of fish "
     "doesn't age backward."),
    ("Edite Fronza", "weigh scale",
     "The scale was calibrated on September 10 and it's within its due date. It weighs what they put on "
     "it. What they deduct afterward has nothing to do with me."),
    ("Maristela Brum", "widow",
     "He carried a notebook with a blue cover in his shirt pocket. He wrote down the weight of the boats "
     "and said it was fishermen's accounts. The notebook never came home."),
    ("Zenaide Coelho", "captain of the Flor de Maio",
     "Since September we've been delivering the same fish and getting paid less. I asked why, and "
     "they told me it was the ice. My boat has no tracker, it's fourteen meters long."),
]


# -------------------------------------------------------------- database ----

def main():
    if os.path.exists(DATABASE):
        os.remove(DATABASE)
    con = sqlite3.connect(DATABASE)
    c = con.cursor()

    c.execute("""CREATE TABLE vessels (vessel TEXT, owner TEXT, captain TEXT,
                 length_m REAL, gross_tonnage INTEGER, tracker TEXT)""")
    c.executemany("INSERT INTO vessels VALUES (?,?,?,?,?,?)", VESSELS)

    c.execute("""CREATE TABLE unloadings (unloading TEXT, vessel TEXT, arrival_local TEXT,
                 start_local TEXT, end_local TEXT, declared_species TEXT,
                 gross_weight_kg INTEGER, declared_ice_kg INTEGER, checker TEXT)""")
    trips, unloadings, payments = build_unloadings()
    c.executemany("INSERT INTO unloadings VALUES (?,?,?,?,?,?,?,?,?)", unloadings)

    c.execute("""CREATE TABLE payments (unloading TEXT, paid_weight_kg INTEGER,
                 price_per_kg REAL, amount_reais REAL)""")
    c.executemany("INSERT INTO payments VALUES (?,?,?,?)", payments)

    c.execute("""CREATE TABLE positions (tracker TEXT, local_time TEXT,
                 latitude REAL, longitude REAL)""")
    c.executemany("INSERT INTO positions VALUES (?,?,?,?)", build_positions(trips))

    c.execute("""CREATE TABLE tracker_service (date TEXT, vessel TEXT,
                 service TEXT)""")
    c.executemany("INSERT INTO tracker_service VALUES (?,?,?)", build_service(trips))

    c.execute("""CREATE TABLE fuel (local_datetime TEXT, vessel TEXT,
                 liters INTEGER, pump TEXT)""")
    c.executemany("INSERT INTO fuel VALUES (?,?,?,?)", build_fuel(trips))

    lots, production, stock, print_runs = build_plant(trips)
    c.execute("""CREATE TABLE lots (lot TEXT, production_date TEXT, species TEXT,
                 initial_boxes INTEGER)""")
    c.executemany("INSERT INTO lots VALUES (?,?,?,?)", lots)
    c.execute("""CREATE TABLE stock (date TEXT, chamber TEXT, lot TEXT, species TEXT,
                 boxes INTEGER, kg INTEGER, operation TEXT, document TEXT)""")
    c.executemany("INSERT INTO stock VALUES (?,?,?,?,?,?,?,?)", stock)

    c.execute("""CREATE TABLE production (day TEXT, line TEXT, species TEXT,
                 hours REAL, tonnes REAL)""")
    c.executemany("INSERT INTO production VALUES (?,?,?,?,?)", production)

    c.execute("""CREATE TABLE badges (local_datetime TEXT, person TEXT, reader TEXT,
                 direction TEXT)""")
    c.executemany("INSERT INTO badges VALUES (?,?,?,?)", build_badges(trips))

    c.execute("""CREATE TABLE labels (local_datetime TEXT, lot TEXT, boxes INTEGER,
                 user TEXT)""")
    c.executemany("INSERT INTO labels VALUES (?,?,?,?)", build_labels(print_runs))

    c.execute("CREATE TABLE tides (local_datetime TEXT, height_m REAL, type TEXT)")
    c.executemany("INSERT INTO tides VALUES (?,?,?)", TIDES)

    c.execute("CREATE TABLE places (place TEXT, meters_from_mouth INTEGER, description TEXT)")
    c.executemany("INSERT INTO places VALUES (?,?,?)", PLACES)

    c.execute("CREATE TABLE people (name TEXT, role TEXT, shift TEXT, badge TEXT)")
    c.executemany("INSERT INTO people VALUES (?,?,?,?)", PEOPLE)

    c.execute("CREATE TABLE statements (person TEXT, role TEXT, statement TEXT)")
    c.executemany("INSERT INTO statements VALUES (?,?,?)", STATEMENTS)

    con.commit()

    tables = [t for (t,) in c.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    for name in tables:
        n = c.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
        print(f"{name:24s} {n:6d}")
    con.close()
    print("Database ready:", DATABASE)


if __name__ == "__main__":
    main()
