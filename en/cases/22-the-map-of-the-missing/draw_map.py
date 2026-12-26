"""Draws map-background.png for Case 22 from base_map.json.

Usage: py draw_map.py        (needs matplotlib)

The streets, trails and waters come from OpenStreetMap:
© OpenStreetMap contributors, ODbL 1.0 license, https://www.openstreetmap.org/copyright
The image has no margin at all: its edges are exactly the "frame" in the file.
"""

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PathCollection
from matplotlib.path import Path as Outline

FOLDER = Path(__file__).parent
WIDTH = 1600                        # pixels

LABELS = [                          # text, latitude, longitude, rotation, size
    ("Tennessee River", 35.0405, -85.3452, 84, 9),
    ("Lookout Mountain", 35.0005, -85.3575, 62, 10),
    ("Downtown", 35.0465, -85.3058, 0, 9),
    ("St. Elmo", 35.0022, -85.3262, 0, 9),
    ("Lookout Valley", 35.0135, -85.3745, 0, 9),
    ("Northshore", 35.0665, -85.3035, 0, 9),
    ("Highland Park", 35.0338, -85.2822, 0, 9),
    ("Alton Park", 34.9990, -85.3085, 0, 9),
    ("Brainerd", 35.0165, -85.2445, 0, 9),
    ("I-24", 35.0302, -85.3560, 0, 8),
]
STROKE = {"highway": ("#d9a78f", 3.0), "ramp": ("#d9a78f", 1.2), "avenue": ("#c9c4b8", 1.9),
          "wide street": ("#d3cfc5", 1.3), "street": ("#dedbd3", 0.8)}


def flip(line):
    return [(lon, lat) for lat, lon in line]


def main():
    base = json.loads((FOLDER / "base_map.json").read_text(encoding="utf-8"))
    la0, la1, lo0, lo1 = base["frame"]
    middle = math.radians((la0 + la1) / 2)
    height = round(WIDTH * (la1 - la0) * 110.95 / ((lo1 - lo0) * 111.32 * math.cos(middle)))

    fig = plt.figure(figsize=(WIDTH / 100, height / 100), dpi=100, facecolor="#f7f5f0")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()

    waters = []
    for body in base["water"]:
        points, codes = [], []
        for ring in body:
            ring = flip(ring)
            points += ring
            codes += [Outline.MOVETO] + [Outline.LINETO] * (len(ring) - 2) + [Outline.CLOSEPOLY]
        waters.append(Outline(points, codes))
    ax.add_collection(PathCollection(waters, facecolor="#cfe0ea", edgecolor="none", zorder=1))

    ax.add_collection(LineCollection([flip(t) for t in base["rails"]],
                                     colors="#c4c0b6", linewidths=0.6, linestyles=":", zorder=2))
    ax.add_collection(LineCollection([flip(t) for _, t in base["trails"]],
                                     colors="#a9bf9d", linewidths=1.0, zorder=2))
    for category in ("street", "wide street", "avenue", "ramp", "highway"):
        color, thickness = STROKE[category]
        ax.add_collection(LineCollection([flip(v) for c, v in base["roads"] if c == category],
                                         colors=color, linewidths=thickness, zorder=3))

    for text, lat, lon, turn, size in LABELS:
        ax.text(lon, lat, text, fontsize=size, rotation=turn, color="#77736a",
                ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="#f7f5f0", edgecolor="none", alpha=0.75))
    ax.text(lo1 - 0.0008, la0 + 0.0008, "© OpenStreetMap contributors", fontsize=8,
            color="#55524b", ha="right", va="bottom", zorder=6)

    ax.set_xlim(lo0, lo1)
    ax.set_ylim(la0, la1)
    fig.savefig(FOLDER / "map-background.png", metadata={"Software": None})
    print(f"map-background.png: {WIDTH} x {height}")


if __name__ == "__main__":
    main()
