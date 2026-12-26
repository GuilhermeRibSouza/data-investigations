# Toolbox: Power BI and Tableau

Each item teaches one step, with a small story that has nothing to do with the case.

The examples use two practice files. Paste this cell in your notebook to create them, in the `practice` folder:

```python
Path("practice").mkdir(exist_ok=True)
Path("practice/bakeries.csv").write_text("""bakery,latitude,longitude
Sprout,35.0620,-85.3060
Corner,35.0730,-85.3000
Old Oven,35.0460,-85.3090
""", encoding="utf-8")
Path("practice/pigeons.csv").write_text("""seen_at,latitude,longitude
2025-05-03 08:10,35.0625,-85.3055
2025-05-03 09:20,35.0611,-85.3072
2025-05-03 17:40,35.0632,-85.3041
2025-05-04 08:30,35.0465,-85.3095
2025-05-04 08:45,35.0452,-85.3081
2025-05-04 12:05,35.0471,-85.3102
2025-05-04 18:20,35.0448,-85.3097
2025-05-04 19:00,35.0560,-85.2900
""", encoding="utf-8")
```

There are three bakeries and eight pigeons. Open both files in your tool and **don't connect them to each other**: they have no column in common.

<details>
<summary><b>The coordinates came in as 350620, or as text</b></summary>

The file uses a point for decimals, and your computer is expecting a comma. Change the locale of the column, as in the box **"Did the price become 85, or turn into text?"** in the [Case 21 lesson](https://github.com/GuilhermeRibSouza/data-investigations/blob/main/en/cases/21-what-the-ice-took/lesson.ipynb).
</details>

<details>
<summary><b>Put points on a map</b></summary>

It is in [map-on-the-dashboard.md](../map-on-the-dashboard.md), with a path for each kind of account. That file doesn't count as help.
</details>

<details>
<summary><b>Show more than one table on the same map</b></summary>

The way that works in both programs is to stack everything into a single table, with a column that says what each row is. You do that beforehand, in the notebook:

```python
bakeries = pd.read_csv("practice/bakeries.csv")
pigeons = pd.read_csv("practice/pigeons.csv")

layers = pd.concat([bakeries.rename(columns={"bakery": "name"}).assign(layer="bakery"),
                    pigeons.assign(layer="pigeon")])
layers.to_csv("practice/layers.csv", index=False, encoding="utf-8-sig")
```

With `layer` in the legend and in a **Slicer**, whoever opens the dashboard turns each one on and off.
</details>

<details>
<summary><b>Count what there is around the chosen place</b></summary>

How many pigeons are there within 500 meters of each bakery? In **Power BI**, create the measure in `pigeons`:

```dax
Pigeons nearby =
VAR la = SELECTEDVALUE(bakeries[latitude])
VAR lo = SELECTEDVALUE(bakeries[longitude])
RETURN
    COUNTROWS(
        FILTER(
            pigeons,
            SQRT(
                ((pigeons[latitude] - la) * 111) ^ 2
                    + ((pigeons[longitude] - lo) * 111 * COS(RADIANS(la))) ^ 2
            ) <= 0.5
        )
    ) + 0
```

- `SELECTEDVALUE` returns the latitude of the **chosen** bakery: the one in the slicer, or the one in the row of the table where the measure appears. With none chosen, or with several, it returns nothing.
- `FILTER` keeps only the pigeons up to 0.5 km away, and `COUNTROWS` counts them.
- The `+ 0` turns a blank into a zero. Without it, the table hides the rows that have none.

In **Tableau**, drag both tables to the data source canvas. Below, in the relationship's two field lists, the last item is **Create Relationship Calculation**: type `1` on one side and `1` on the other. Then create the field:

```text
SUM(IF DISTANCE(MAKEPOINT([Latitude], [Longitude]),
                MAKEPOINT([Latitude (Pigeons.Csv)], [Longitude (Pigeons.Csv)]), 'km') <= 0.5
    THEN 1 ELSE 0 END)
```

Tableau gives repeated columns a new name, and it tells uppercase from lowercase: `[Latitude (pigeons.csv)]` gives an error. When in doubt, drag the field from the list into the formula instead of typing it.

**Practice.** Make a table with the three bakeries and the measure. What does each one give?

<details>
<summary>See the answer</summary>

Sprout 3, Corner 0 and Old Oven 4. The eighth pigeon isn't close to any of them.
</details>
</details>

<details>
<summary><b>Filter by hour and by day of the week</b></summary>

They are two new columns in `pigeons`:

```dax
Hour = HOUR(pigeons[seen_at])
Day of week = WEEKDAY(pigeons[seen_at], 2)
```

The `2` makes Monday count as 1, and Sunday as 7. In Tableau, use `DATEPART('hour', [Seen At])` and `DATENAME('weekday', [Seen At])`. Right-click the hour and choose **Convert to Dimension**. For the same filter to apply to the whole page, open its menu and choose **Apply to Worksheets > All Using This Data Source**.

**Practice.** Count only the pigeons from before noon. The three bakeries now have 2, 0 and 2.
</details>
