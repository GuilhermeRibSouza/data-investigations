# The map on the dashboard: which one to use with the account you have

This file **isn't part of the help folder**. Power BI's map depends on the kind of account you have, and that isn't part of the challenge. Read it without fear: there is nothing about the case here.

| Your Microsoft account | In Power BI | In Tableau Public |
|---|---|---|
| Work or school | [Path 1](#path-1-azure-maps): the map visual | [Path 3](#path-3-tableau-public) |
| Personal (Gmail, Hotmail, Outlook.com) or none | [Path 2](#path-2-points-on-top-of-the-image): points on top of the map image | [Path 3](#path-3-tableau-public) |

**All three count the same in your delivery.** If you only have a personal account and want a map that zooms in and out, use Tableau Public: it doesn't ask for an account to draw. The rest of the dashboard, with filters and counts, works without an account in both programs.

> **Why is it like this?** Power BI [doesn't accept personal emails](https://learn.microsoft.com/en-us/power-bi/fundamentals/service-self-service-signup-purchase-for-power-bi). Microsoft suggests starting a Microsoft 365 trial, but it asks for a credit card. **You don't need that** for this case.

In all three paths, the table has one row per point, with `latitude` and `longitude`. The numbers below use a point for decimals. If your computer is set to a language that uses a comma, type a comma.

## Path 1: Azure Maps

1. Sign in with your work or school account, at the top of the window.
2. Click on `latitude`, open **Column tools** and, under **Summarization**, choose **Don't summarize**. Do the same with `longitude`. Without this, it adds up the latitudes.
3. Insert the **Azure Maps** visual. Drag `latitude` to **Latitude**, `longitude` to **Longitude**, and the column for the colors to **Legend**.
4. Wait. The points show up first, on a gray background, and the streets can take half a minute.

If you see *"To display Azure Maps visuals, sign in"*, or if the background never loads, your account doesn't work for this or the administrator turned the visual off. Take path 2. The old visuals, with *(retiring)* in their name, are leaving the program: don't count on them.

## Path 2: points on top of the image

It works without an account. The image is [map-background.png](map-background.png), and the secret is making the edges of the chart match its edges.

1. Set `latitude` and `longitude` to **Don't summarize**, as in step 2 of path 1.
2. Insert a **Scatter chart**. Drag `longitude` to the **X Axis**, `latitude` to the **Y Axis**, and the column for the colors to **Legend**. Leave **Values** and **Size** empty.
3. In the visual's format, open **X-axis** and **Range**: minimum **-85.385** and maximum **-85.235**.
4. In the **Y-axis**: minimum **34.982** and maximum **35.080**.
5. Open **Plot area background** and, under **Image**, choose `map-background.png`.
6. **Don't skip this one:** under **Image fit**, change *Center* to ***Stretch***, the option that stretches the image to all four edges. With *Center* and with *Fill*, the map moves out of place **without a warning**, and the points land on the wrong street.
7. Make the chart a quarter wider than it is tall, so the city doesn't look squashed.

**Check it:** the credit *© OpenStreetMap contributors* has to appear in full, in the bottom right corner. If it is gone, the image was cropped: go back to step 6.

If you use the **Size** field, the points may swell when only one layer is on.

## Path 3: Tableau Public

1. Drag `Longitude` to **Columns** and `Latitude` to **Rows**. The map shows up with **only one point**, because the program took the average.
2. Right-click each of the two fields, up on the shelves, and choose **Dimension**. Now all of them appear.
3. Drag the column for the colors to **Color**.
4. To see the street names, open **Map > Background Maps > Streets**.

Without internet, use **Map > Background Images**, with the same image and the same four limits as in path 2.

> **Don't use Ctrl+S in Tableau Public:** it publishes to the internet. Save with **File > Save As** and choose the `.twbx` type.

---

Map: streets, trails and rivers © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the ODbL license.
