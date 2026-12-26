# Toolbox: Python

Each item teaches one command, with a small story that has nothing to do with the case. Not all of them are useful here.

The examples run in your notebook, after its first two cells.

<details>
<summary><b>Put points on a map</b>: <code>scatter</code>, <code>plot</code> and <code>annotate</code></summary>

`map-background.png` is an ordinary image. What makes it a map is the `open_map` function, in your notebook, which tells the program which latitude and which longitude are at each edge. After it, everything you draw uses real coordinates.

A parrot escaped from home, in Northshore, and was seen in four places:

```python
parrot = pd.DataFrame({
    "sighting": [1, 2, 3, 4],
    "latitude": [35.0607, 35.0650, 35.0712, 35.0683],
    "longitude": [-85.3068, -85.3021, -85.3079, -85.2990],
})

ax = open_map(frame=[-85.330, -85.280, 35.050, 35.080])
ax.plot(parrot["longitude"], parrot["latitude"], color="#257de0", linewidth=1.5)
ax.scatter(parrot["longitude"], parrot["latitude"], s=90, color="#f47230", edgecolor="white", zorder=3)
for p in parrot.itertuples():
    ax.annotate(str(p.sighting), (p.longitude, p.latitude), xytext=(7, 7), textcoords="offset points")
plt.show()
```

- **Longitude goes on the X axis, latitude on the Y.** Swapping them is the most common mistake, and the map stays blank.
- If you call more than one `scatter` on the same `ax`, you stack layers.
- With hundreds of points, `s=8` and `alpha=0.5` let you see where they pile up. With `s=column`, the size of the point becomes information.
</details>

<details>
<summary><b>Measure the distance between two points</b>: <code>distance_km</code></summary>

The function is already in your notebook, and it takes numbers or whole columns:

```python
first, last = parrot.iloc[0], parrot.iloc[-1]
round(distance_km(first["latitude"], first["longitude"], last["latitude"], last["longitude"]), 2)
```

It gives **1.1 km**, in a straight line. Adding up the three legs of the flight gives **2.38 km**. Neither of them is the distance **by road**, which is always longer than the straight line: only a map service gives you that one.
</details>

<details>
<summary><b>Read dates written another way</b>: <code>format</code></summary>

Each country, and each machine, writes dates its own way. The program reads any of them, if you tell it the order:

```python
print(pd.to_datetime("04/07/2025 21:30", format="%d/%m/%Y %H:%M"))
print(pd.to_datetime("07/04/2025 09:30 PM", format="%m/%d/%Y %I:%M %p"))
print(pd.to_datetime("4 Jul 2025", format="%d %b %Y"))
```

| Code | What it is | Code | What it is |
|---|---|---|---|
| `%d` | day | `%H` | hour, from 0 to 23 |
| `%m` | month, as a number | `%I` | hour, from 1 to 12 |
| `%b` | month, abbreviated in English | `%p` | `AM` or `PM` |
| `%Y` | year, with four digits | `%M` | minute |

Always check a date whose day is past 12: it is the only one that gives away a swapped order. And be careful with midnight: `12:15 AM` is 00:15.
</details>

<details>
<summary><b>Find out whether a result is rare</b>: repeat chance many times</summary>

Beto's die came up six on 11 of 30 throws. Is the die loaded, or is Beto lucky? Throw an honest die 30 times, repeat that a hundred thousand times, and count how often chance does as well or better:

```python
draw = np.random.default_rng(1)
throws = draw.integers(1, 7, size=(100_000, 30))      # a hundred thousand rounds of 30
sixes = (throws == 6).sum(axis=1)
print(f"{100 * (sixes >= 11).mean():.2f}% of the rounds")
```

Less than 1%. It doesn't prove the die is loaded, but now it's worth weighing it.

- **The draw has to imitate the situation.** Before you write the code, complete the sentence: *"if it were only chance, then..."*. Whatever comes next is what you are going to draw.
- **Say how many things you tested.** Whoever tests twenty ideas almost always finds one at 5%.
- To draw without repeating, like taking names out of a hat, use `draw.choice(items, size=how_many, replace=False)`.
</details>

<details>
<summary><b>Summarize by week or by month</b>: <code>dt.to_period</code></summary>

```python
sales = pd.DataFrame({"day": pd.to_datetime(["2025-05-03", "2025-05-28", "2025-06-02"]), "loaves": [6, 4, 10]})
sales.groupby(sales["day"].dt.to_period("M"))["loaves"].sum()
```

If you change `"M"` to `"W"`, it comes out by week. Good for seeing a trend, and bad for seeing a single night.
</details>

<details>
<summary><b>See how the values are spread out</b>: <code>hist</code></summary>

```python
wait = pd.Series([4, 5, 5, 6, 6, 6, 7, 7, 8, 21])
wait.plot.hist(bins=range(0, 25, 1), color="#257de0")
plt.show()
```

The average of these waits is 7.5 minutes, and only two people in ten waited longer than that. The chart shows what the average hides.
</details>
