"""Tries to knock down the solution to Case 21. It tells the ending: don't open it before you finish.

A record is only evidence if it is rare. That is why each clue is measured twice:
on the night of the crime and on all the others. If the strange thing always happens, it
proves nothing, and the case is broken. Use it after running generate_data.py:

    python verify.py
"""

import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
c = sqlite3.connect(f"file:{(HERE / 'case21.db').as_posix()}?mode=ro", uri=True)
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(("ok    " if ok else "FAIL  ") + name + (f": {detail}" if detail != "" else ""))


def dt(t):
    return datetime.strptime(t, "%Y-%m-%d %H:%M")


def sql(query, *args):
    return c.execute(query, args).fetchall()


H = timedelta(hours=1)
MIN = timedelta(minutes=1)

# ---------------------------------------------------------------- badges ----
print("\n== Badges")
gate, chambers = defaultdict(list), defaultdict(list)
for t, name, reader, direction in sql("SELECT * FROM badges ORDER BY local_datetime"):
    (gate[name] if reader == "gatehouse" else chambers[name, reader]).append((dt(t), direction))

in_a_row = [(n, a[0], b[0]) for n, l in gate.items() for a, b in zip(l, l[1:]) if a[1] == b[1]]
check("only Ivo has two exits in a row at the gatehouse",
      [(n, a, b) for n, a, b in in_a_row]
      == [("Ivo Haas", dt("2025-11-11 22:05"), dt("2025-11-12 00:31"))], len(in_a_row))
check("after 00:14 Nivaldo's badge never appears again",
      max(t for t, _ in gate["Nivaldo Brum"]) == dt("2025-11-12 00:14"))
check("on other days Ivo only leaves after 23:00",
      all(t.hour == 23 for t, x in gate["Ivo Haas"] if x == "out"
          and t not in (dt("2025-11-11 22:05"), dt("2025-11-12 00:31"))))
check("Nivaldo never opened a chamber", not any(n == "Nivaldo Brum" for n, _ in chambers))

START, FINAL = dt("2025-11-01 00:00"), dt("2025-11-12 23:59")


def presences(name):
    """Periods inside the plant, according to the gatehouse badge."""
    blocks, entered = [], (START if gate[name][0][1] == "out" else None)
    for t, direction in gate[name]:
        if direction == "in":
            entered = t
        elif entered:
            blocks.append((entered, t))
            entered = None
    return blocks + ([(entered, FINAL)] if entered else [])


def inside(name, a, b=None):
    return any(x <= a and (b or a) <= y for x, y in presences(name))


exits = [t for t, s in gate["Nivaldo Brum"] if s == "out"]
early = [t for t in exits if t.hour < 6]
check("00:14 is Nivaldo's only exit before 6:00", early == [dt("2025-11-12 00:14")],
      f"{len(early)} of {len(exits)}")
cleared = {"Ivo Haas", "Doralice Mendes", "Everaldo Rocha"}
check("only cleared people open chamber 2",
      {n for n, l in chambers if l == "chamber 2"} <= cleared)

movements = defaultdict(list)
paired = True
for (name, reader), l in chambers.items():
    paired &= len(l) % 2 == 0
    for a, b in zip(l[::2], l[1::2]):
        paired &= a[1] == "in" and b[1] == "out"
        movements[name].append((a[0], b[0], reader))
check("every entry into a room has its exit", paired)
together = [n for n, l in movements.items()
            for i, a in enumerate(l) for b in l[i + 1:] if a[0] < b[1] and b[0] < a[1]]
check("nobody is in two rooms at the same time", not together, len(together))
outside = [(n, a) for n, l in movements.items() for a, b, _ in l if not inside(n, a, b)]
check("only Ivo opens a room without having entered the plant",
      {n for n, _ in outside} == {"Ivo Haas"} and len(outside) == 2, len(outside))

NIGHT = dt("2025-11-11 23:30")
cold = {n: any(a <= NIGHT <= b and l == "chamber 1" for a, b, l in movements[n])
        for n in ("Everaldo Rocha", "Jair Steiner")}
check("at 23:30 Everaldo and Jair were in chamber 1", all(cold.values()))
check("at 23:30 Doralice wasn't in the plant", not inside("Doralice Mendes", NIGHT))
after = {n for n in gate if n != "Nivaldo Brum" and inside(n, dt("2025-11-12 00:20"))}
check("after midnight, with an entry on record, only the night shift",
      after == {"Jandir Possamai", "Everaldo Rocha", "Jair Steiner", "Cleusa Deon"})
check("the guard was there at midnight and at 5:40",
      inside("Jandir Possamai", dt("2025-11-12 00:00"), dt("2025-11-12 05:40")))

# ------------------------------------------------------------ unloadings ----
print("\n== Unloadings")
D = [(i, b, dt(arr), dt(start), dt(end), e, gw, g, conf) for i, b, arr, start, end, e, gw, g, conf in
     sql("SELECT * FROM unloadings ORDER BY arrival_local")]
november = [d for d in D if d[2] >= START]
absent = [d[0] for d in november if not inside(d[8], d[3], d[4])]
final_unloading = D[-1]
check("in November, only in the last unloading did the checker leave before the end",
      absent == [final_unloading[0]], f"{len(absent)} of {len(november)}")
by_nivaldo = [d for d in november if d[8] == "Nivaldo Brum"]
pace = [d[6] / ((d[4] - d[3]) / MIN - 10) for d in D]
check("the unloading takes as long as the weight demands", 145 <= min(pace) and max(pace) <= 265,
      f"{min(pace):.0f} to {max(pace):.0f} kg per minute")
check("Nivaldo has other nights to compare with", len(by_nivaldo) >= 8, len(by_nivaldo) - 1)
overlap = [(a[0], b[0]) for a, b in zip(D, D[1:]) if b[2] < a[4]]
check("the berth never takes two vessels at once", not overlap, len(overlap))
shift = {"Rubens Scheidt": range(7, 15), "Clóvis Mafra": range(15, 23)}
check("the checker is always the one on shift",
      all((d[3].hour in shift[d[8]]) if d[8] in shift else (d[3].hour >= 23 or d[3].hour < 7)
          for d in D))
check("no sardine is landed as sardine in the closed season",
      not [d for d in D if d[5] == "Brazilian sardine" and d[2] >= dt("2025-10-01 00:00")])
pct = [(d[2], 100 * d[7] / d[6]) for d in D]
CHANGE = dt("2025-09-15 00:00")
check("the ice deduction changes in one step, with no exception",
      max(p for t, p in pct if t < CHANGE) < 11 and min(p for t, p in pct if t >= CHANGE) > 16)
scheme = {"Novo Horizonte", "Mar Aberto", "Boa Esperança"}
heavy = [d for d in D if d[5] == "mixed" and d[6] > 5000]
check("heavy mixed fish only exists on the three vessels and only after October 1",
      {d[1] for d in heavy} == scheme and min(d[2] for d in heavy) >= dt("2025-10-01 00:00"),
      len(heavy))
check("no hidden cargo arrives while the law still allows landings",
      min(d[2] for d in heavy) >= dt("2025-10-04 00:00"), min(d[2] for d in heavy))
plant = {n.split()[-1] for (n,) in sql("SELECT name FROM people")}
captains = {n.split()[-1] for (n,) in sql("SELECT captain FROM vessels")}
check("nobody at the plant shares a last name with a captain", not plant & captains)

# --------------------------------------------------------------- tracker ----
print("\n== Tracker")
BERTH = (-26.9062, -48.6531)


def km(a, b=BERTH):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111
                      * math.cos(math.radians((a[0] + b[0]) / 2)))


pos = {(r, dt(t)): (la, lo) for r, t, la, lo in sql("SELECT * FROM positions")}
registered = {b: r for b, r in sql("SELECT vessel, tracker FROM vessels") if r}
swapped = {**registered, "Novo Horizonte": "7781", "Guarapari": "4412"}
check("one position per hour for each device", len(pos) == 12 * 24 * len(registered), len(pos))


def far(mapping):
    errors = []
    for d in november:
        if d[1] in mapping:
            t = d[2].replace(minute=0) + (H if d[2].minute else 0 * H)
            while t <= d[4]:
                if km(pos[mapping[d[1]], t]) > 0.2:
                    errors.append(d[1])
                    break
                t += H
    return errors


visits = sum(d[1] in registered for d in november)
check("with the swap, every vessel is at the berth when it unloads", not far(swapped),
      f"{visits} unloadings")
check("without the swap, only the two swapped vessels don't match",
      set(far(registered)) == {"Novo Horizonte", "Guarapari"}, len(far(registered)))
night = [dt("2025-11-11 20:00") + k * H for k in range(10)]
miles = [km(pos["4412", t]) / 1.852 for t in night]
check("4412 spent the night near the 38 miles", 34 <= min(miles) and max(miles) <= 43,
      f"{min(miles):.1f} to {max(miles):.1f}")
moored = [t for t in night if km(pos["7781", t]) < 0.1]
check("7781 stayed at the berth at 23:00, 00:00 and 01:00", [t.hour for t in moored] == [23, 0, 1])
step = max(km(pos[r, t], pos[r, t + H]) / 1.852 for r, t in pos if (r, t + H) in pos)
check("no vessel jumps", step < 9.5, f"{step:.1f} knots at most")
for t, vessel, *_ in sql("SELECT * FROM fuel"):
    if not any(d[1] == vessel and d[2] <= dt(t) <= d[4] for d in D):
        check(f"refueling of {vessel} with the vessel at the berth", False, t)
workshop = defaultdict(set)
for day, vessel, _serv in sql("SELECT * FROM tracker_service"):
    workshop[day].add(vessel)
    target = datetime.strptime(day, "%Y-%m-%d")
    if not any(d[1] == vessel and timedelta(0) <= target - d[2].replace(hour=0, minute=0) <= 24 * H
               for d in D):
        check(f"service of {vessel} with the vessel at the dock", False, day)

check("the swap only shows as two vessels inspected on the same day",
      [b for b in workshop.values() if len(b) > 1] == [{"Novo Horizonte", "Guarapari"}])

# ----------------------------------------------------------------- plant ----
print("\n== Plant")
gross = Counter()
for d in D:
    gross["scheme" if d in heavy else d[5]] += d[6]
created = dict(sql("SELECT lot, production_date FROM lots"))
entered, balance, late = Counter(), Counter(), Counter()
negative = []
for day, _chamber, lot, sp, count, kg, _op, _doc in sql("SELECT * FROM stock ORDER BY date, boxes DESC"):
    balance[lot] += count
    if balance[lot] < 0:
        negative.append((day, lot))
    if count > 0:
        is_late = day > created[lot]
        entered["scheme" if is_late else sp] += kg
        late[lot] += count if is_late else 0
ratio = {e: 100 * entered[e] / gross[e] for e in gross}
check("the balance closes the same way for every species and for the hidden cargo",
      all(88.5 <= r <= 92.5 for r in ratio.values()),
      ", ".join(f"{e} {r:.1f}%" for e, r in sorted(ratio.items())))
check("no lot sells what it doesn't have", not negative, len(negative))
sold = -sql("SELECT sum(boxes) FROM stock WHERE species = 'Brazilian sardine' AND boxes < 0 "
            "AND date >= '2025-10-01'")[0][0]
on_sep_30 = sql("SELECT sum(boxes) FROM stock WHERE species = 'Brazilian sardine' "
                "AND date < '2025-10-01'")[0][0]
at_the_end = sql("SELECT sum(boxes) FROM stock WHERE species = 'Brazilian sardine'")[0][0]
check("the sardine stock sells through the whole closed season and doesn't go down",
      abs(at_the_end - on_sep_30) < 200 and sold > 10000, f"{on_sep_30} -> {at_the_end}, sold {sold}")
four = {l for l, n in late.items() if n}
check("only four lots receive boxes after they were finished, all of them SV from September",
      len(four) == 4 and all(l.startswith("SV-09") for l in four), sorted(four))
peak = sql("SELECT max(h) FROM (SELECT sum(hours) h FROM production GROUP BY day, line)")[0][0]
check("no line goes over 16 hours a day", peak <= 16, f"{peak:.1f}")
check("no line produced sardine in the closed season",
      not sql("SELECT 1 FROM production WHERE species = 'Brazilian sardine' AND day >= '2025-10-01'"))
check("nobody produces or stocks on Sundays",
      not [1 for (x,) in sql("SELECT day FROM production UNION SELECT date FROM stock")
           if datetime.strptime(x, "%Y-%m-%d").weekday() == 6])


def produced_per_paid(a, b):
    """Fish frozen divided by fish paid for, without the species in the scheme."""
    excluded = "('mixed', 'Brazilian sardine')"
    p = sql(f"SELECT sum(tonnes) FROM production WHERE species NOT IN {excluded} "
            "AND day > ? AND day <= ?", a, b)[0][0]
    g = sql(f"SELECT sum(paid_weight_kg) / 1000.0 FROM payments JOIN unloadings USING (unloading) "
            f"WHERE declared_species NOT IN {excluded} AND arrival_local >= ? AND arrival_local < ?",
            a, b)[0][0]
    return p / g


before, since = produced_per_paid("2025-08-01", "2025-09-15"), produced_per_paid("2025-09-15", "2025-11-12")
check("production confirms the change: before, it freezes what it pays for; after, it freezes more",
      0.96 <= before <= 1.03 and since >= 1.10, f"{before:.3f} -> {since:.3f}")

# ---------------------------------------------------------------- labels ----
print("\n== Labels")
E = [(dt(t), l, n, u) for t, l, n, u in sql("SELECT * FROM labels ORDER BY local_datetime")]
by_lot = Counter()
for t, l, n, u in E:
    by_lot[l] += n
boxes = dict(sql("SELECT lot, sum(boxes) FROM stock WHERE boxes > 0 GROUP BY lot"))
check("one label per box, lot by lot", dict(by_lot) == boxes)
on_day = {(d_, l): n for d_, l, n in sql("SELECT substr(local_datetime, 1, 10), lot, "
                                         "sum(boxes) FROM labels GROUP BY 1, 2")}
received_on_day = {(d_, l): n for d_, l, n in sql("SELECT date, lot, sum(boxes) FROM stock "
                                                  "WHERE boxes > 0 GROUP BY 1, 2")}
check("the box enters the stock on the day of the label", on_day == received_on_day)
nov = [e for e in E if e[0] >= START]
without = [e for e in nov if not inside(e[3], e[0])]
check("in November, only Ivo's two print runs come out with the owner of the login outside",
      [(e[3], e[2]) for e in without] == [("Ivo Haas", 240), ("Ivo Haas", 180)],
      f"{len(without)} of {len(nov)}")
late_prints = [e for e in E if e[0].strftime("%Y-%m-%d") > created[e[1]]]
rest = [e for e in E if e[1] == "SV-0930" and e[0] >= dt("2025-11-11 00:00")]
morning_load = next(d for d in heavy if d[1] == "Mar Aberto" and d[2] >= dt("2025-11-11 00:00"))
check("the 420 boxes of the night are from the cargo of the Mar Aberto, weighed in the morning",
      88.5 <= 2000 * sum(e[2] for e in rest) / morning_load[6] <= 92.5
      and morning_load[4] < rest[0][0] < final_unloading[4], f"{sum(e[2] for e in rest)} boxes")
hers = [e for e in late_prints if e[3] == "Marlene Cardoso" and e[0].date() == dt("2025-10-24 00:00").date()]
check("Marlene's sheet matches: October 24, almost a thousand, one in the morning and one after lunch",
      900 <= sum(e[2] for e in hers) < 1000 and [e[0].hour < 12 for e in hers] == [True, False]
      and hers[0][0].weekday() == 4, sum(e[2] for e in hers))
check("Ivo never printed on any other date", sum(e[3] == "Ivo Haas" for e in E) == 2)
check("other than that night, nobody prints between 22:00 and 7:00",
      all(7 <= e[0].hour < 22 for e in E if e[3] != "Ivo Haas"))
check("Ivo wasn't in the chamber at the time he printed",
      not any(a <= e[0] <= b for e in without for a, b, _ in movements["Ivo Haas"]))
late_labels = [e for e in E if (e[0].date() - datetime.strptime(created[e[1]], "%Y-%m-%d").date()).days > 2]
check("late labels only in the four lots, and in the same number as the boxes",
      {e[1] for e in late_labels} == four and sum(e[2] for e in late_labels) == sum(late.values()),
      sum(e[2] for e in late_labels))

# ----------------------------------------------------------------- tides ----
print("\n== Tides")
tides = [(dt(t), kind) for t, _h, kind in sql("SELECT * FROM tides ORDER BY local_datetime")]
check("the tide goes out without stopping from 23:30 to 5:40",
      any(a[1] == "high" and a[0] <= NIGHT and b[0] >= dt("2025-11-12 05:40")
          for a, b in zip(tides, tides[1:])))
meters = dict(sql("SELECT place, meters_from_mouth FROM places"))
check("berth 2 < ramp 3 < old jetty, in the order of the river",
      meters["berth 2"] < meters["ramp 3"] < meters["old jetty"])
view = meters["chamber door"] - meters["berth 2"]
check("the chamber door can be seen from the berth", view <= 120, f"{view} m")
walk = (meters["gatehouse"] - meters["berth 2"]) + view
check("one can walk from the gatehouse to chamber 2 along the dock, from 00:14 to 00:19",
      walk / 300 < 1.4, f"{walk} m, {walk / 300:.1f} m/s")
crossings = [t for t in gate["Ivo Haas"] if t[1] == "out" and t[0].hour == 23
             and inside("Nivaldo Brum", t[0])]
check("Ivo and Nivaldo crossed paths at the change of shift", len(crossings) >= 5, len(crossings))
check("Ivo has no overtime to make up for",
      all(t.hour < 23 or t.minute <= 35 for t, x in gate["Ivo Haas"] if x == "out"))

# ----------------------------------------------------------------- texts ----
print("\n== Texts")


def text(name):
    return (HERE / name).read_text(encoding="utf-8")


def fmt(x, places=0):
    return f"{x:,.{places}f}"


sol, guide = text("solution.md"), text("README.md")
before_ = [d for d in D if d[2] < CHANGE]
base = sum(d[7] for d in before_) / sum(d[6] for d in before_)     # one reference for the fleet
price = dict(sql("SELECT unloading, price_per_kg FROM payments"))
loss = Counter()
for d in D:
    if d[2] >= CHANGE:
        loss[d[1]] += (d[7] - d[6] * base) * price[d[0]]
illegal = sum((d[7] - d[6] * base) * price[d[0]] for d in heavy)
association = sum(loss.values()) - illegal
on_oct_3 = sql("SELECT sum(boxes) FROM stock WHERE species = 'Brazilian sardine' "
               "AND date <= '2025-10-03'")[0][0]
paid = sum(d[6] - d[7] for d in heavy)
born = 20 * (sum(late.values()) * 20 - paid) / sum(d[6] for d in heavy)
check("Marlene's riddle works out: from 20 t, 3 are born", 2.7 <= born <= 3.3, f"{born:.2f} t")
small_hours = [t for l in gate.values() for t, _ in l
               if dt("2025-11-11 23:30") <= t <= dt("2025-11-12 05:40")]
check("the gatehouse only moves during the guard's round, from midnight to 00:40",
      len(small_hours) == 2 and dt("2025-11-12 00:00") <= min(small_hours)
      and max(small_hours) <= dt("2025-11-12 00:40"), len(small_hours))
sold_after = -sql("SELECT sum(boxes) FROM stock WHERE species = 'Brazilian sardine' "
                  "AND boxes < 0 AND date > '2025-10-03'")[0][0]
owner = dict(sql("SELECT vessel, owner FROM vessels"))
click = {"zenaide": 0, "dorival": 0, "dorival all": 0}
by_owner, by_species = Counter(), Counter()
for d in D:
    if d[2] < CHANGE:
        continue
    amount = (d[7] - d[6] * base) * price[d[0]]
    by_owner[owner[d[1]]] += amount
    by_species[d[5]] += amount
    click["zenaide"] += amount * (d[1] == "Flor de Maio" and d[2].month == 10)
    click["dorival"] += amount * (owner[d[1]] == "Dorival Küster" and d not in heavy)
    click["dorival all"] += amount * (owner[d[1]] == "Dorival Küster")
check("the click test has one owner and one species in the lead, by a clear margin",
      by_owner.most_common()[0][1] > 1.2 * by_owner.most_common()[1][1]
      and by_species.most_common()[0][1] > 1.02 * by_species.most_common()[1][1],
      f"{by_owner.most_common(1)[0][0]}, {by_species.most_common(1)[0][0]}")
simple = sum(d[7] / d[6] for d in before_) / len(before_)        # the average of the percentages
ordinary = [d for d in D if d[2] >= CHANGE and d not in heavy]
by_average = sum((d[7] - d[6] * simple) * price[d[0]] for d in ordinary)
check("the simple average of the percentages changes the claim by less than 1%",
      0 < by_average / association - 1 < 0.01, f"{100 * (by_average / association - 1):.2f}%")
light = [d[6] for d in D if d[5] == "mixed" and d not in heavy]
check("any cutoff between 5 and 16 tonnes separates the same 15 cargoes",
      max(light) < 5000 and min(d[6] for d in heavy) > 16000,
      f"{max(light)} and {min(d[6] for d in heavy)} kg")
numbers = {
    "claim by the simple average": fmt(by_average, 2),
    "simple average": f"{fmt(100 * simple, 2)}%",
    **{f"click: {n}": fmt(v, 2) for n, v in click.items()},
    "click: owner": fmt(by_owner.most_common(1)[0][1], 2),
    "click: species": fmt(by_species.most_common(1)[0][1], 2),
    "sardine on Oct 3": fmt(on_oct_3),
    "sardine sold after Oct 3": fmt(sold_after),
    "total ice": fmt(sum(loss.values()), 2),
    "the association's part": fmt(association, 2),
    "ice in the closed-season cargo": fmt(illegal, 2),
    "late boxes": fmt(sum(late.values())),
    "hidden tonnes": fmt(sum(late.values()) * 20 / 1000, 1),
    "heavy mixed (t)": fmt(sum(d[6] for d in heavy) / 1000, 1),
    "trips in the scheme": str(len(heavy)),
    "sardine sold in the closed season": fmt(sold),
    "sardine on Sep 30": fmt(on_sep_30),
    "sardine at the end": fmt(at_the_end),
    **{f"loss of {b}": fmt(v, 2) for b, v in loss.items()},
    **{f"late boxes in {l}": fmt(late[l]) for l in four},
}
phrases = {
    "other unloadings in November": f"in the other {len(november) - 1} unloadings",
    "other print runs in November": f"in the other {len(nov) - 2} print runs",
    "other print runs": f"in the other {len(E) - 2} |",
    "lots": f"Of {len(created)} lots",
}
numbers.update(phrases)
wrong = [f"{n} = {v}" for n, v in numbers.items() if v not in sol]
check("the numbers in the solution are the ones in the database", not wrong, "; ".join(wrong))
cited_lots = set(re.findall(r"\b(?:SV|MX|CV|PO|AN|CA)-\d{4}\b", sol))
check("every lot cited in the solution exists", cited_lots <= set(created), sorted(cited_lots - set(created)))
cited_unloadings = set(re.findall(r"\bD\d{4}\b", sol))
check("every unloading cited in the solution exists", cited_unloadings <= {d[0] for d in D})
for (table,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'"):
    n = sql(f"SELECT count(*) FROM {table}")[0][0]
    m = re.search(rf"^\| `{table}` \| ([\d,]+) rows", guide, re.M)
    if not m or m.group(1) != fmt(n):
        check(f"the guide counts the rows of {table}", False, fmt(n))
secrets = r"4412|7781|October 7|SV-\d|22:40|2,400|23:36|23:58|00:06|00:14|00:31|\b420\b|tracker swap"
leaks = {f: re.findall(secrets, text(f), re.I) for f in
         ["README.md", "lesson.ipynb", "reserve-rule.md"]
         + [f"interviews/{n}.md" for n in ("how-to-use", "dorival", "ivo", "marlene", "silvia")]}
leaks = {f: v for f, v in leaks.items() if v}
check("no student file gives away a record of the solution", not leaks, leaks or "")

addressed = {n: text(f"interviews/{n}.md").count(" sir") for n in
             ("dorival", "ivo", "marlene", "silvia")}
check("no sheet assumes the detective's gender", not any(addressed.values()), addressed)

print(f"\n{'ALL GOOD' if not failures else str(failures) + ' FAILURE(S)'}")
sys.exit(bool(failures))
