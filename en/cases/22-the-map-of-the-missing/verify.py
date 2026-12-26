"""Tries to knock down the solution to Case 22. It tells the ending: don't open it before you finish.

A record is only evidence if it is rare. That is why each clue is measured twice:
on the nights of the case and on all the others. If the strange thing always happens, it
proves nothing, and the case is broken. Use it after running generate_data.py:

    python verify.py
"""

import itertools
import json
import math
import random
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
c = sqlite3.connect(f"file:{(HERE / 'case22.db').as_posix()}?mode=ro", uri=True)
failures = 0


def check(name, ok, detail=""):
    global failures
    failures += not ok
    print(("ok    " if ok else "FAIL  ") + name + (f": {detail}" if detail != "" else ""))


def sql(query, *args):
    return c.execute(query, args).fetchall()


def dt(t):
    return datetime.strptime(t, "%Y-%m-%d %H:%M")


def paper(t):
    return datetime.strptime(t, "%m/%d/%Y %I:%M %p")


def km(a, b):
    dy = (b[0] - a[0]) * 110.95
    dx = (b[1] - a[1]) * 111.32 * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot(dx, dy)


def night_of(t):
    """The night starts at 18:00: 1:00 in the morning is still the night before."""
    return (t - timedelta(hours=12)).date()


MIN = timedelta(minutes=1)
PLACE = {l: (la, lo) for l, la, lo in sql("SELECT place, latitude, longitude FROM places")}
STOP_AT = {p: (la, lo) for p, la, lo in sql("SELECT stop, latitude, longitude FROM stops")}
NAME = {p: n for p, n in sql("SELECT stop, name FROM stops")}
VIC = {l[0]: l for l in sql("SELECT * FROM victims")}
BODY = {v: (l[6], l[7]) for v, l in VIC.items()}
END6 = sql("SELECT stop FROM stops WHERE line = '6' ORDER BY sequence DESC LIMIT 1")[0][0]
START9 = sql("SELECT stop FROM stops WHERE line = '9' ORDER BY sequence LIMIT 1")[0][0]
STOP = STOP_AT[END6]
FOUR = {"V1": date(2024, 8, 14), "V3": date(2025, 2, 21), "V4": date(2025, 5, 15), "V5": date(2025, 8, 19)}
sol = (HERE / "solution.md").read_text(encoding="utf-8") if (HERE / "solution.md").exists() else ""

# --------------------------------------------------------------- calendar -----
print("\n== Calendar and clock")
check("the weekdays in the statements are right",
      [d.strftime("%w") for d in (date(2024, 8, 14), date(2024, 11, 3), date(2025, 2, 21), date(2025, 5, 15),
                                  date(2025, 8, 20), date(2025, 9, 27), date(2025, 3, 9), date(2025, 4, 20),
                                  date(2025, 3, 1), date(2025, 10, 2))]
      == ["3", "0", "5", "4", "3", "6", "0", "0", "6", "4"])


def nth_sunday(year, month, which):
    d = date(year, month, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(days=7 * (which - 1))


check("daylight saving time ended on the day of Carol's hike", nth_sunday(2024, 11, 1) == date(2024, 11, 3))
check("and started on the night of Ruth Ann's report", nth_sunday(2025, 3, 2) == date(2025, 3, 9))


def easter(year):
    a, b, d = year % 19, year // 100, year % 100
    e = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    f = (32 + 2 * (b % 4) + 2 * (d // 4) - e - d % 4) % 7
    g = e + f - 7 * ((a + 11 * e + 22 * f) // 451) + 114
    return date(year, g // 31, g % 31 + 1)


check("Easter 2025 was on April 20", easter(2025) == date(2025, 4, 20))

# ---------------------------------------------------------------- the map -----
print("\n== The map of the six points")
center = tuple(sum(p[i] for p in BODY.values()) / 6 for i in (0, 1))
house = PLACE["Boone residence"]
check("the center of the six points falls less than 100 m from Walter's house", km(center, house) < 0.1,
      f"{1000 * km(center, house):.0f} m")
finds = [((la, lo), who) for la, lo, who in sql("SELECT latitude, longitude, handed_in_by FROM trail_finds")]
hillside = [p for p, _ in finds if p[0] < 35.03]
finds_center = tuple(sum(p[i] for p in hillside) / len(hillside) for i in (0, 1))
check("the center of the objects found on the mountainside also falls near his house", km(finds_center, house) < 0.6,
      f"{1000 * km(finds_center, house):.0f} m, {len(hillside)} objects")
luck = random.Random(1)
near = sum(km(tuple(sum(p[i] for p in six) / 6 for i in (0, 1)), house) < 0.5
           for six in (luck.sample(hillside, 6) for _ in range(20000))) / 20000
check("six objects drawn at random often do the same", 0.15 < near < 0.6, f"{100 * near:.0f}% within 500 m")
by_walter = sum(q == "Walter Boone" for _, q in finds)
check("Walter finds a lot of things", by_walter == 36, f"{by_walter} of {len(finds)}")
mornings = [dt(t).hour for t, in sql("SELECT date_time FROM trail_finds WHERE handed_in_by = 'Walter Boone'")]
check("and always early in the morning", set(mornings) <= {6, 7})
close_by = {v: sum(km(p, q) < 0.3 for q, _ in finds) for v, p in BODY.items()}
check("almost all the bodies are where objects are also found", sum(n >= 3 for n in close_by.values()) >= 5, close_by)

# -------------------------------------------------------- the void in the map -
print("\n== The void")
calls = [(la, lo) for la, lo in sql("SELECT latitude, longitude FROM calls")]
boardings = Counter(p for p, in sql("SELECT stop FROM taps"))
RADIUS = 0.5
near_to = {p: sum(km(q, x) < RADIUS for x in calls) for p, q in STOP_AT.items()}
zeros = {p for p, n in near_to.items() if n == 0}
check("the stop on Broad at 27th has no calls at all nearby", END6 in zeros, [NAME[p] for p in zeros])
check("and it is one of the two stops with the most boardings of the night", END6 in dict(boardings.most_common(2)),
      [(NAME[p], n) for p, n in boardings.most_common(3)])
others = [near_to[p] for p, _ in boardings.most_common(15) if p != END6]
check("the other busy stops have calls", min(others) >= 2, sorted(others))
check("the other voids have almost no passengers", all(boardings[p] < 200 for p in zeros - {END6}),
      {NAME[p]: boardings[p] for p in zeros})
check("every call and every object fits inside the frame of the map",
      all(34.982 <= p[0] <= 35.080 and -85.385 <= p[1] <= -85.235 for p in calls + [a for a, _ in finds]))
ring = [sum(a <= km(STOP, x) < b for x in calls) / (math.pi * (b * b - a * a)) for a, b in ((0.5, 0.65), (0.9, 1.2))]
check("the edge of the void isn't drawn with a compass", ring[0] < 0.6 * ring[1], [round(x, 1) for x in ring])
check("no calls between the freeway and the creek, on both sides of Broad",
      not any(35.0222 <= la <= 35.0291 and -85.3200 <= lo <= -85.3112 for la, lo in calls))

# ------------------------------------------------------------------ cards -----
print("\n== The cards")
taps = defaultdict(list)
for card, t, line, stop in sql("SELECT * FROM taps ORDER BY date_time"):
    taps[card].append((dt(t), line, stop))
cards = {l[0]: l[1:] for l in sql("SELECT * FROM cards")}


def candidates(test):
    return [x for x, l in cards.items() if test(x, l)]


def uses(card, line, spot):
    return sum(l == line and km(STOP_AT[p], spot) < 0.12 for _, l, p in taps[card])


M = candidates(lambda x, l: x.endswith("0619"))
H = candidates(lambda x, l: l[2] == "2024-10-01")
D = candidates(lambda x, l: x.endswith("0707"))
P = candidates(lambda x, l: l[1] == "Hotel Marlow")
check("there is more than one card for each clue", (len(M), len(H), len(D), len(P)) == (2, 3, 2, 6), (len(M), len(H), len(D), len(P)))
marcus = [x for x in M if uses(x, "6", PLACE["St. Brendan Hospital"])]
hannah = [x for x in H if uses(x, "6", PLACE["Ducky Wash & Dry"])]
denise = [x for x in D if uses(x, "6", PLACE["Corwin Building"])]
peter = [x for x in P if uses(x, "6", PLACE["Hotel Marlow"]) and taps[x][-1][0].date() < date(2025, 9, 1)]
check("but only one fits in each case", [len(x) for x in (marcus, hannah, denise, peter)] == [1, 1, 1, 1])
OWNER = {"V1": marcus[0], "V3": hannah[0], "V4": denise[0], "V5": peter[0]}
check("the hotel's other cards are still in use until the end of October",
      all(taps[x][-1][0].date() > date(2025, 10, 20) for x in P if x != peter[0]))
last = {}
for v, x in OWNER.items():
    night = [y for y in taps[x] if night_of(y[0]) == FOUR[v]]
    last[v] = night[-1] if night else None
    check(f"{v}: on the last night boarded the 6 and never the 9", [y[1] for y in night] == ["6"],
          f"{night[0][0]:%m/%d %H:%M} at {NAME[night[0][2]]}")
    after = [y for y in taps[x] if night_of(y[0]) > FOUR[v]]
    if v == "V3":
        check("Hannah's card is used again after her death", len(after) > 10,
              f"{len(after)} times, from {after[0][0]:%m/%d} to {after[-1][0]:%m/%d}")
        check("always on the 9, always at the stop on Broad at 27th", {y[1:] for y in after} == {("9", START9)})
        used_after = {y[0].date() for y in after}
    else:
        check(f"{v}: the card never appears again", not after)
junes = [x for x, l in taps.items() if len(l) > 300 and {y[1:] for y in l} == {("9", START9)}
         and not any(date(2025, 3, 3) <= y[0].date() <= date(2025, 3, 28) for y in l)
         and l[0][0].date() < date(2025, 2, 1) and l[-1][0].date() > date(2025, 9, 1)]
check("one card stops exactly while Hannah's is being used", len(junes) == 1, junes)
check("the first Saturday of March 2025 is the 1st", date(2025, 3, 1).weekday() == 5)

# ---------------------------------------------------------- the last trip -----
print("\n== The nights when the 6 misses the 9")
u6 = {n: l for n, *l in sql("SELECT night, scheduled_departure, actual_departure, scheduled_arrival, actual_arrival FROM last_trips WHERE line = '6'")}
u9 = {n: l for n, *l in sql("SELECT night, scheduled_departure, actual_departure, scheduled_arrival, actual_arrival FROM last_trips WHERE line = '9'")}
MISSED = {date.fromisoformat(n) for n in u6 if u6[n][3] > u9[n][1]}
NIGHTS = [date.fromisoformat(n) for n in u6]
check("there are 43 in 549 nights", (len(MISSED), len(NIGHTS)) == (43, 549), f"{100 * len(MISSED) / len(NIGHTS):.1f}%")
check("the four nights are among them", set(FOUR.values()) <= MISSED)
chance4 = math.comb(len(NIGHTS) - 4, len(MISSED) - 4) / math.comb(len(NIGHTS), len(MISSED))
check("by chance, four out of four is almost impossible", chance4 < 1e-4, f"1 in {round(1 / chance4):,}")
official = {v: date.fromisoformat(l[4]) for v, l in VIC.items()}
check("by the official dates, only three of the six", sum(d in MISSED for d in official.values()) == 3)
check("the 6 never ties with the 9", all(u6[n][3] != u9[n][1] for n in u6))
slack = min(int(u9[n][1][3:]) - int(u6[n][3][3:]) for n in u6 if u6[n][3] <= u9[n][1])
check("on the good nights there is at least one minute to spare", slack >= 1, slack)
RIDDEN = [0.0]                       # km of line up to each stop of the 6
stops6 = [p for p, in sql("SELECT stop FROM stops WHERE line = '6' ORDER BY sequence")]
for a, b in zip(stops6, stops6[1:]):
    RIDDEN.append(RIDDEN[-1] + km(STOP_AT[a], STOP_AT[b]))


def on_last_6(t, line, stop):
    """Was this boarding on the last trip of the 6, and not on the one half an hour before?"""
    if line != "6":
        return False
    n = night_of(t)
    scheduled = datetime(n.year, n.month, n.day, 22, 50) + 41 * MIN * (RIDDEN[stops6.index(stop)] / RIDDEN[-1])
    return t > scheduled - 12 * MIN


transfers = defaultdict(lambda: [0, 0])
for x, l in taps.items():
    by_night = defaultdict(list)
    for t, line, stop in l:
        by_night[night_of(t)].append((t, line, stop))
    habit = sum({"6", "9"} <= {y[1] for y in n} for n in by_night.values())
    if habit < 5:
        continue
    for n, ys in by_night.items():
        if any(on_last_6(*y) for y in ys):
            transfers[n in MISSED][0] += 1
            transfers[n in MISSED][1] += "9" not in {y[1] for y in ys}
check("people who change from the 6 to the 9 rarely fail to on the good nights", transfers[False][1] / transfers[False][0] < 0.03,
      f"{transfers[False][1]} of {transfers[False][0]}")
check("and always fail to on the late nights", transfers[True][1] == transfers[True][0], transfers[True][0])
stranded = Counter()
for x, l in taps.items():
    for t, line, stop in l:
        if on_last_6(t, line, stop) and night_of(t) in FOUR.values() and sum(y[1] == "9" for y in l) >= 5:
            stranded[night_of(t)] += 1
check("on the four nights at most three were stranded, and on Denise's there were three",
      max(stranded.values()) <= 3 and stranded[FOUR["V4"]] == 3, {f"{k:%m/%d/%y}": v for k, v in stranded.items()})
vanished = []
for x, l in taps.items():
    t, line, _ = l[-1]
    if len(l) >= 20 and line == "6" and night_of(t) in MISSED and t.hour >= 22 and sum(y[1] == "9" for y in l) >= 5:
        vanished.append((x, night_of(t)))
check("few cards stop on a late night", len(vanished) <= 6,
      [(x, f"{n:%m/%d/%y}") for x, n in vanished])
reports = [date(2024, 10, 31), date(2024, 11, 27), date(2025, 3, 9), date(2025, 6, 12), date(2025, 4, 20), date(2025, 7, 3)]
check("the six reports to the tip line fall on late nights", set(reports) <= MISSED)
check("Carol's and Dennis's nights were normal", not {date(2024, 11, 3), date(2025, 9, 27)} & MISSED)

# ------------------------------------------------------- the lines on the map -
print("\n== The lines on the map")
SEEN = {"V1": PLACE["St. Brendan Hospital"], "V3": PLACE["Ducky Wash & Dry"], "V4": PLACE["Corwin Building"],
        "V5": PLACE["Hotel Marlow"], "V2": PLACE["Cravens parking lot"], "V6": PLACE["Rourke & Sewell Hardware"]}


def to_the_line(a, b, p):
    k = math.cos(math.radians(35.03))
    ax, ay, bx, by = [z for q in (a, b) for z in ((q[1] - p[1]) * 111.32 * k, (q[0] - p[0]) * 110.95)]
    f = max(0, min(1, -(ax * (bx - ax) + ay * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return math.hypot(ax + f * (bx - ax), ay + f * (by - ay))


pass_by = {v: to_the_line(SEEN[v], BODY[v], STOP) for v in BODY}
check("four lines go by less than 400 m from the stop", all(pass_by[v] < 0.4 for v in FOUR),
      {v: round(1000 * d) for v, d in pass_by.items()})
check("the other two go by far away", all(pass_by[v] > 1 for v in ("V2", "V6")))
swaps = [max(to_the_line(SEEN[a], BODY[b], STOP) for a, b in zip(FOUR, perm)) for perm in itertools.permutations(FOUR)]
better = sum(x <= max(pass_by[v] for v in FOUR) + 1e-9 for x in swaps)
check("but swapping the pairs sometimes does just as well: the line points, it doesn't prove", better >= 1, f"{better} of 24 combinations")
homes = {n: (la, lo) for n, la, lo in sql("SELECT name, home_latitude, home_longitude FROM missing_persons WHERE outcome = 'found dead'")}
check("five of the six homes are on the mountainside or near it", sum(km(p, house) < 3.1 for p in homes.values()) == 5,
      {n: round(km(p, house), 1) for n, p in homes.items()})
check("66 missing, 60 found alive",
      Counter(d == "found dead" for d, in sql("SELECT outcome FROM missing_persons")) == {False: 60, True: 6})
names = Counter(n for n, in sql("SELECT name FROM missing_persons"))
check("no repeated names among the missing", max(names.values()) == 1, names.most_common(1))

# --------------------------------------------------------------- the truck ----
print("\n== The truck")
trips = [(q, dt(a), dt(b), round(o2 - o1, 1), m, o1, o2) for q, a, b, o1, o2, m in
         sql("SELECT driver, left_at, returned_at, odometer_out, odometer_in, reason FROM vehicle_trips WHERE vehicle = 'HY-2' ORDER BY left_at")]
gaps = 0
for (v,) in sql("SELECT DISTINCT vehicle FROM vehicle_trips"):
    l = sql("SELECT odometer_out, odometer_in, left_at, returned_at FROM vehicle_trips WHERE vehicle = ? ORDER BY left_at", v)
    gaps += sum(a[1] != b[0] or a[3] > b[2] for a, b in zip(l, l[1:]))
check("no odometer jumps and no trip starts before the previous one ends", gaps == 0, gaps)


def sheet_of(n):
    return next(s[0] for s in trips if night_of(s[1]) == n)


def window(t):
    return t.hour == 23 and t.minute >= 40


late = [s for s in trips if window(s[1])]
on_missed = {night_of(s[1]) for s in late if night_of(s[1]) in MISSED}
on_good = {night_of(s[1]) for s in late if night_of(s[1]) not in MISSED}
check("on the four nights the truck leaves between 23:40 and midnight", set(FOUR.values()) <= on_missed,
      {v: next(f"{s[1]:%H:%M}-{s[2]:%H:%M} {s[3]}mi {s[0]} {s[4]}" for s in late if night_of(s[1]) == n) for v, n in FOUR.items()})
check("trips like that are rare on the good nights", len(on_good) / (len(NIGHTS) - len(MISSED)) < 0.02,
      f"{len(on_missed)} of {len(MISSED)} late nights, {len(on_good)} of {len(NIGHTS) - len(MISSED)} of the others")
for v in ("V1", "V3", "V5"):
    s = next(x for x in late if night_of(x[1]) == FOUR[v])
    straight = 2 * km(STOP, BODY[v]) / 1.609344
    check(f"{v}: the miles fit the round trip to where the body was found", 1.0 < s[3] / straight < 2.0,
          f"{s[3]} miles, {straight:.1f} in a straight line")
    check(f"{v}: the bus arrived before the truck left",
          0 < (s[1] - dt(f"{FOUR[v]} {u6[str(FOUR[v])][3]}")) / MIN < 16, u6[str(FOUR[v])][3])
stopped = {x: n for x, n in vanished if n in on_missed and x not in OWNER.values()}
check("on a night when the truck went out, only one other card stops: that of Jerome, who bought a car",
      list(stopped.values()) == [date(2025, 4, 20)], stopped)
check("on the six nights of the reports the sheet shows the truck going out", set(reports) <= on_missed)
by_others = {n for n in MISSED if sheet_of(n) != "N. Hargrove" and n != FOUR["V5"]}
check("with another guard on duty, it never goes out on the late nights", not by_others & on_missed, len(by_others))
wide = []
for a, b in ((700, 719), (695, 719), (630, 780)):
    far = {night_of(s[1]) for s in trips if s[3] > 2 and a <= (s[1].hour * 60 + s[1].minute - 720) % 1440 <= b}
    wide.append((len(far & MISSED), len(far - MISSED)))
check("the long trips survive wider windows", wide == [(11, 2), (11, 3), (11, 4)], wide)
check("none of Otis's patrols goes over 1.8 miles",
      not [s for s in trips if s[0] == "O. Grady" and s[4] == "patrol" and s[3] > 1.8 and night_of(s[1]) != FOUR["V5"]])
patrols = [s[3] for s in trips if s[4] == "patrol" and not window(s[1]) and s[1].hour != 1]
check("an ordinary patrol is 1.2 to 1.8 miles", sorted(patrols)[len(patrols) // 100] >= 1.2 and sorted(patrols)[-len(patrols) // 100] <= 1.8,
      f"{min(patrols)} to {max(patrols)}")
towing = [(dt(a), dt(b)) for a, b in sql("SELECT left_at, returned_at FROM vehicle_trips WHERE vehicle = 'DT-1'")]
idle = {}
for v, n in FOUR.items():
    t = dt(f"{n} {u6[str(n)][3]}")
    idle[v] = not any(a < t + 25 * MIN and b > t for a, b in towing)
check("the tow truck was on a job on the four nights", not any(idle.values()))
in_garage = [n for n in reports if not any(a <= (s := next(x[1] for x in late if night_of(x[1]) == n)) <= b for a, b in towing)]
check("the tow truck was in the garage on three of the six nights of the reports", len(in_garage) == 3, len(in_garage))
hours = Counter(f"{a:%H:%M}" for a, _ in towing if night_of(a) in FOUR.values())
check("the nights of the case don't repeat times in the tow truck's notebook", max(hours.values()) == 1, hours.most_common(2))
park = [dt(b) for b, in sql("SELECT returned_at FROM vehicle_trips WHERE vehicle = 'SP-4'")]
check("the park pickup is never out after 22:30", max(t.hour * 60 + t.minute for t in park) < 22 * 60 + 30)

# ------------------------------------------------ receipts and time zone ------
print("\n== Receipts and time zone")
rec = [(p, l, cid, paper(t), i, how) for p, l, cid, t, i, how in
       sql("SELECT person, store, city, printed, items, payment FROM receipts")]
HOUR = timedelta(hours=1)
w = next(r for r in rec if r[0] == "Walter Boone" and r[3].date() == FOUR["V3"])
text_h = datetime(2025, 2, 21, 23, 44)
check("read without the time zone, Walter has time to spare to get back", w[3] + 35 * MIN < text_h, w[3])
check("with the time zone, he pays in Kimball after her text", w[3] + HOUR > text_h, w[3] + HOUR)
speed = 27.3 / ((w[3] + HOUR - text_h) / HOUR)
check("and the trip would be impossible", speed > 100, f"{speed:.0f} miles per hour")
n_ = next(r for r in rec if r[0] == "Neal Hargrove" and r[3].date() == FOUR["V4"])
s4 = next(s for s in late if night_of(s[1]) == FOUR["V4"])
check("read without the time zone, Neal's alibi contradicts his own sheet", (n_[3] - s4[1]) / MIN < 15,
      f"left {s4[1]:%H:%M}, paid {n_[3]:%H:%M}")
check("with the time zone, everything fits: mountainside, road and receipt", s4[1] + 60 * MIN < n_[3] + HOUR < s4[2] - 30 * MIN,
      f"{s4[1]:%H:%M} -> {n_[3] + HOUR:%H:%M} -> {s4[2]:%H:%M}, {s4[3]} miles")
check("the miles exceed the 54.6 there and back to Kimball", s4[3] > 54.6 + 1, f"{s4[3]}")
boarded = last["V4"][0]
check("the text read in Nashville at 22:46 is from 23:46 here",
      boarded > datetime(2025, 5, 15, 22, 46) and dt(f"2025-05-15 {u6['2025-05-15'][3]}") < datetime(2025, 5, 15, 23, 46) < s4[1],
      f"boarding {boarded:%H:%M}, arrival {u6['2025-05-15'][3]}, truck leaves {s4[1]:%H:%M}")
check("all the tow truck's diesel falls inside a trip in the notebook",
      all(any(a <= r[3] <= b for a, b in towing) for r in rec if r[0] == "Cal Dugan"))
pins = [(night_of(r[3]), r[5].split("PIN of ")[1]) for r in rec if "PIN of" in r[5]]
sheet = {night_of(s[1]): s[0] for s in trips}
different = [(n, s, sheet[n]) for n, s in pins if sheet[n] != s]
check("the fuel PIN only disagrees with the sheet on August 19",
      different == [(FOUR["V5"], "N. Hargrove", "O. Grady")], f"{len(pins)} slips")
check("there are slips from both guards", {s for _, s in pins} == {"N. Hargrove", "O. Grady"}, Counter(s for _, s in pins))
slips_ok = all(any(night_of(s[1]) == night_of(r[3]) and s[1] <= r[3] <= s[2] and s[4] == "fuel" for s in trips)
               for r in rec if r[0] == "Halloran Yards")
check("each fuel slip falls inside a trip on the sheet", slips_ok)
otis = sorted(r[3] for r in rec if r[0] == "Otis Grady")
s5 = next(s for s in late if night_of(s[1]) == FOUR["V5"])
check("Otis was at the hospital while the truck was moving", otis[0] < s5[2] and otis[1] > s5[2], otis[:2])
check("on the sheet, Neal was on duty on the Saturday of the card", sheet[date(2025, 3, 1)] == "N. Hargrove")
grant = [r[3] for r in rec if r[0] == "Grant Sewell" and r[3].date() == date(2025, 9, 27)]
check("the receipt contradicts Grant's 'I went straight home'", grant and grant[0].hour == 21, grant)

# ------------------------------------------------------- Carol and Dennis -----
print("\n== The other two")
belongings = defaultdict(dict)
for v, item, note in sql("SELECT * FROM belongings"):
    belongings[v][item] = note
check("the bus card is missing in five, and only Carol has hers",
      [v for v in belongings if any("bus card" in i for i in belongings[v])] == ["V2"])
check("only two bodies have no watch", [v for v in sorted(belongings) if not any("watch" in i for i in belongings[v])] == ["V1", "V6"])
check("only Carol's boots have mud", [v for v in sorted(belongings) if any("mud" in o for o in belongings[v].values())] == ["V2"])
tate = next(r for r in sql("SELECT left_at, returned_at FROM vehicle_trips WHERE vehicle = 'SP-4' AND left_at LIKE '2024-11-03%'"))
check("the park pickup was out at 18:10 on November 3", tate[0][11:] < "18:10" < tate[1][11:], tate)
amber = [e for e in sql("SELECT company FROM companies WHERE description LIKE '%amber light%'")]
check("three companies have a white truck with an amber light", len(amber) == 3)

# ------------------------------------------------------------------ texts -----
print("\n== Texts")


def text(name):
    return (HERE / name).read_text(encoding="utf-8")


def fmt(x, places=0):
    return f"{x:,.{places}f}"


def at(t):
    """09:40 becomes 9:40, and 00:36 stays 00:36, the way the solution writes it."""
    h, m = (t if isinstance(t, str) else f"{t:%H:%M}").split(":")
    return f"{h if h == '00' else int(h)}:{m}"


def day(n):
    return f"{n:%B} {n.day}, {n.year}"


guide = text("README.md")
TRIP = {v: next(s for s in late if night_of(s[1]) == n) for v, n in FOUR.items()}
SHORT = {"V1": "Marcus", "V3": "Hannah", "V4": "Denise", "V5": "Peter"}
by_stop = [(p, n) for p, n in boardings.most_common(6)]
near_finds = sum(km(PLACE["Cravens parking lot"], p) <= RADIUS for p, _ in finds)
marlow = [dt(t) for t, la, lo in sql("SELECT date_time, latitude, longitude FROM calls")
          if km(PLACE["Hotel Marlow"], (la, lo)) <= RADIUS]
friday4 = sum(dt(t).weekday() == 4 for t, in sql("SELECT date_time FROM taps WHERE line = '4'"))
by_place = Counter({l: sum(km(q, x) <= RADIUS for x in calls) for l, q in PLACE.items()}).most_common()
no_calls = {l for l, n in by_place if n == 0}
on_6 = {v: {night_of(y[0]) for y in taps[x] if y[1] == "6"} for v, x in OWNER.items()}
phrases = {
    "center of the six points": f"**{round(1000 * km(center, house), -1):.0f} meters**",
    "drawing objects": f"**{100 * near:.0f}%** of the draws",
    "Walter's objects": f"**{by_walter} of the {len(finds)} objects**",
    "objects on the mountainside": f"# {len(hillside)} of the {len(finds)}",
    "late nights": f"**{len(MISSED)} nights in {len(NIGHTS)}**",
    "chance": f"**{fmt(round(1 / chance4))}**",
    "chance among each person's nights": f"**{fmt(round(1 / math.prod(len(d & MISSED) / len(d) for d in on_6.values())))}**",
    "ordinary patrols": f"**{fmt(sum(1.2 <= s[3] <= 1.8 and s[4] == 'patrol' for s in trips))} patrols**",
    "people who change on the good nights": f"**{100 * (1 - transfers[False][1] / transfers[False][0]):.0f}%** of the time",
    **{f"last boarding of {v}": f"| {OWNER[v]} | {day(last[v][0])}, {at(last[v][0])} | {NAME[last[v][2]]} |" for v in FOUR},
    **{f"bus on the night of {v}": f"| {day(n)}, {SHORT[v]} | {at(u6[str(n)][3])} | {at(u9[str(n)][1])} |"
       for v, n in FOUR.items()},
    **{f"truck on the night of {v}": f"| {SHORT[v]} | {at(u6[str(FOUR[v])][3])} | {at(s[1])} | {at(s[2])} | {fmt(s[3], 1)} |"
       for v, s in TRIP.items()},
    **{f"boardings at {NAME[p]}": f"| {fmt(n)} | {near_to[p]} |".replace("| 4,617 | 0 |", "| **4,617** | **0** |") for p, n in by_stop},
    "the lines on the map": "{}, {}, {} and {} meters".format(*(f"{round(1000 * pass_by[v], -1):.0f}" for v in FOUR)),
    "swapping the pairs": f"{better} of the 24 combinations",
    "late trips": f"**{len(on_missed)} of the {len(MISSED)}** nights with a missed connection, and on **{len(on_good)} of the other {len(NIGHTS) - len(MISSED)}**",
    "uses of Hannah's card": f"**{sum(night_of(y[0]) > FOUR['V3'] for y in taps[OWNER['V3']])} times**",
    "June's card": f"card {junes[0]}",
    "click: hotel": f"**{len(marlow)}** calls, **{sum(t.hour >= 22 or t.hour < 4 for t in marlow)}** between 22:00 and 4:00",
    "click: park": f"**{near_finds}** objects, **{sum(km(PLACE['Cravens parking lot'], p) <= RADIUS and q == 'Walter Boone' for p, q in finds)}** from Walter",
    "click: buses": f"**{friday4}** boardings",
    "click: sheriff": f"**{by_place[0][0]}: {by_place[0][1]}**",
}
if not sol:
    check("the solution exists", False)
wrong = [f"{n} = {v}" for n, v in phrases.items() if v not in sol]
check("the numbers in the solution are the ones in the database", not wrong, "; ".join(wrong) or f"{len(phrases)} phrases")
check("four places with no calls at all",
      no_calls == {"Cravens parking lot", "Sunset Rock", "June's Kiosk", "Halloran Yards"}, no_calls)
check("the first on the sheriff's list wins by a clear margin", by_place[0][1] > by_place[1][1] + 3, by_place[:3])
check("every card cited in the solution exists", set(re.findall(r"\b\d{4}-\d{4}\b", sol)) - {"2024-2025"} <= set(cards))
check("every receipt cited in the solution exists",
      set(re.findall(r"\bR\d\d\b", sol)) <= {r for r, in sql("SELECT receipt FROM receipts")})

# The same distance has more than one honest formula: the notebook's, the dashboard's and the sphere's.
FORMULAS = {
    "the notebook's": km,
    "111 km per degree": lambda a, b: math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 111 * math.cos(math.radians(a[0]))),
    "sphere": lambda a, b: 2 * 6371.0088 * math.asin(math.sqrt(
        math.sin(math.radians(b[0] - a[0]) / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0]))
        * math.sin(math.radians(b[1] - a[1]) / 2) ** 2)),
}
counts = {n: [sum(f(q, x) <= RADIUS for x in calls) for q in [*PLACE.values(), *STOP_AT.values()]]
          + [sum(f(q, x) <= RADIUS for x, _ in finds) for q in PLACE.values()] for n, f in FORMULAS.items()}
differ = {n: sum(a != b for a, b in zip(l, counts["the notebook's"])) for n, l in counts.items()}
check("the click test answers don't change with the distance formula",
      all(counts[n][:len(PLACE)] == counts["the notebook's"][:len(PLACE)]
          and counts[n][-len(PLACE):] == counts["the notebook's"][-len(PLACE):] for n in FORMULAS), differ)

for (table,) in sql("SELECT name FROM sqlite_master WHERE type = 'table'"):
    n = sql(f"SELECT count(*) FROM {table}")[0][0]
    m = re.search(rf"^\| `{table}` \| ([\d,]+) rows", guide, re.M)
    if not m or m.group(1) != fmt(n):
        check(f"the guide counts the rows of {table}", False, fmt(n))

SHEETS = ["walter", "monica", "june", "otis", "neal"]
secrets = (r"2520-0619|3864-4993|6087-0707|1186-3116|3068-5634|30,337|\b43 (?:of|in|out|nights)|4,617|23:50|00:58|56\.3|1:34|"
           r"23:58|time zone|Central Time|Eastern")
HELP = ["READ-FIRST", "nudges", "sql", "python", "dashboard"]
leaks = {f: re.findall(secrets, text(f), re.I) for f in ["README.md", "notebook.ipynb", "map-on-the-dashboard.md"] + [f"interviews/{n}.md" for n in ["how-to-use", *SHEETS]]
         + [f"help/{n}.md" for n in HELP]}
leaks = {f: v for f, v in leaks.items() if v}
check("no student file gives away the solution", not leaks, leaks or "")
leftover = re.findall(r"Neal|Walter|Hargrove|Halloran|[Ll]ine 6|receipt", text("help/outside-the-data.md"))
check("the file about what is outside the data talks about the world, not about the case", not leftover, leftover or "")
people = [p.split()[0] for p, in sql("SELECT name FROM victims")] + ["Neal", "Hargrove", "Otis", "June", "Walter", "Halloran", "truck", "pickup", " ride"]
boxes = {n: [g for g in people if g in text(f"{n}.md")] for n in ("help/sql", "help/python", "help/dashboard", "map-on-the-dashboard")}
check("the toolboxes don't talk about the case", not any(boxes.values()), boxes)
loose = re.sub(r"<details>.*?</details>", "", text("help/nudges.md") + text("help/outside-the-data.md"), flags=re.S)
map_limits = [m in text("map-on-the-dashboard.md") and m in guide for m in ("-85.385", "-85.235", "34.982", "35.080")]
check("the limits of the map are the same in the guide and in the map file", all(map_limits), map_limits)
check("every nudge is closed", "?" not in loose.replace("What is outside the data", ""), re.findall(r"[^\n]*\?", loose))
answers = re.findall(r"\bcards?\b|\bbus(?:es)?\b|\bvoid\b|empty|time zone|objects?\b|\bzero\b|night of \w+", text("help/nudges.md"))
check("no nudge gives the answer", not answers, answers or "")
hints = re.findall(r"did(?:n't| \*?\*?not\*?\*?) happen|no stop|ordinary things|where nothing", guide)
check("the guide doesn't tell the method", not hints, hints or "")
addressed = {n: len(re.findall(r"\b[Ss]ir\b|\bma'am\b|\bmadam\b|\blady\b detective|\bMr\. Detective\b", text(f"interviews/{n}.md"))) for n in SHEETS}
check("no sheet assumes the detective's gender", not any(addressed.values()), addressed)
limits = {n: re.findall(r"`\(answer \d of (\d)\)`", text(f"interviews/{n}.md")) for n in SHEETS}
check("each sheet says how many answers it has", all(len(set(v)) == 1 for v in limits.values()), limits)

print(f"\n{'ALL RIGHT' if not failures else str(failures) + ' FAILURE(S)'}")
sys.exit(bool(failures))
