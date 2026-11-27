---
title: "Lap time distribution of the top 10"
---

# Lap time distribution of the top 10

We compare how the lap times of the first ten finishers are spread, with a violin plot.

Run the cells **from top to bottom**. Each step explains what the next cell does.

**You need:** `matplotlib`, `seaborn`, and Jupyter. From a terminal:
`pip install matplotlib seaborn jupyter`

:::tip Run it yourself

This page is generated from `examples/02_lap_time_distribution.ipynb` in the project.

:::

## Step 1 – Import the library

The notebook lives in `examples/`, one level below the project. These lines find the
project folder, so that Python can import `formulae_api` and read the `data/` folder.

````python
import sys
from pathlib import Path

ROOT = Path.cwd() if (Path.cwd() / "formulae_api").is_dir() else Path.cwd().parent
sys.path.insert(0, str(ROOT))

import formulae_api as fe

fe.set_data_dir(ROOT / "data")
````

## Step 2 – Choose and load a race

`get_session(season, event, session)` takes:

- the **season** number, for example `11`;
- the **event**, as a name (`"Mexico"`) or a round number (`2`). Use the number when a
  city hosts two rounds;
- the **session**: `"R"` for the race, `"Q"` for qualifying, `"FP1"` for practice.

Change these values to study another race. `get_schedule` lists the events available.

````python
fe.get_schedule(11)
````

````text
    round       name country              sessions
0       1  São Paulo     BRA    [FP1, FP2, Q1, R1]
1       2     Mexico     MEX    [FP1, FP2, Q2, R2]
2       3     Jeddah     KSA    [FP1, FP2, Q3, R3]
3       4     Jeddah     KSA         [FP3, Q4, R4]
4       5      Miami     USA    [FP1, FP2, Q5, R5]
5       6     Monaco     MON    [FP1, FP2, Q6, R6]
6       7     Monaco     MON         [FP3, Q7, R7]
7       8      Tokyo     JPN        [FP1, FP2, R8]
8       9      Tokyo     JPN         [FP3, Q9, R9]
9      10   Shanghai     CHN  [FP1, FP2, Q10, R10]
10     11   Shanghai     CHN       [FP3, Q11, R11]
11     12    Jakarta     INA  [FP1, FP2, Q12, R12]
12     13     Berlin     GER       [FP1, Q13, R13]
13     14     Berlin     GER       [FP3, Q14, R14]
14     15     London     GBR  [FP1, FP2, Q15, R15]
15     16     London     GBR       [FP3, Q16, R16]
````

````python
SEASON = 11
EVENT = "Mexico"

race = fe.get_session(SEASON, EVENT, "R")
race
````

````text
<Session season 11 Mexico: Race (R2)>
````

## Step 3 – Find the top 10

`race.results` is the official classification. Drivers who are not classified have no
position, so we remove them before taking the first ten rows.

````python
top10 = race.results.dropna(subset=["position"]).head(10)
top10[["position", "car_number", "driver_code", "team", "laps", "best_lap_time"]]
````

````text
   position  car_number driver_code                              team  laps  \
0         1          23         ROW             Nissan Formula E Team    36   
1         2          13         DAC  TAG Heuer Porsche Formula E Team    36   
2         3           1         WEH  TAG Heuer Porsche Formula E Team    36   
3         4          27         DEN                Andretti Formula E    36   
4         5          25         JEV                         DS PENSKE    36   
5         6           7         GUE                         DS PENSKE    36   
6         7           2         VAN               Maserati MSG Racing    36   
7         8          21         DEV                   MAHINDRA RACING    36   
8         9          51         MUE                Andretti Formula E    36   
9        10          55         HUG               Maserati MSG Racing    36   

           best_lap_time  
0 0 days 00:01:13.629000  
1 0 days 00:01:13.668000  
2 0 days 00:01:13.675000  
3 0 days 00:01:13.552000  
4 0 days 00:01:13.775000  
5 0 days 00:01:13.661000  
6 0 days 00:01:13.824000  
7 0 days 00:01:13.852000  
8 0 days 00:01:13.863000  
9 0 days 00:01:13.955000
````

## Step 4 – Select their laps

The filters can be chained:

1. `pick_drivers(...)` keeps the ten drivers;
2. `pick_clean()` removes in laps, out laps, race lap 0, deleted and incomplete laps;
3. `pick_quicklaps()` keeps laps within 107 % of the fastest lap among these drivers.

````python
all_laps = race.laps.pick_drivers(*top10["car_number"])
clean = all_laps.pick_clean()
selected = clean.pick_quicklaps()
print(len(all_laps), "laps ->", len(clean), "clean ->", len(selected), "quick")
````

````text
360 laps -> 360 clean -> 310 quick
````

## Step 5 – Prepare a table for seaborn

Seaborn needs plain numbers and text. We build a small table with the driver and the lap time
in seconds.

````python
import pandas as pd

data = pd.DataFrame({
    "Driver": selected["driver_code"].astype(str),
    "LapTime(s)": selected["lap_time"].dt.total_seconds(),
})
data.head()
````

````text
  Driver  LapTime(s)
1    WEH      77.822
2    WEH      76.769
3    WEH      76.344
4    WEH      75.974
5    WEH      75.956
````

## Step 6 – Order and colours

The drivers are drawn in finishing order. Each violin takes the colour of its team;
teammates therefore share a colour.

````python
order = [code for code in top10["driver_code"] if code in set(data["Driver"])]
palette = {row.driver_code: race.team_color(row.team) for row in top10.itertuples()}
order
````

````text
['ROW', 'DAC', 'WEH', 'DEN', 'JEV', 'GUE', 'VAN', 'DEV', 'MUE', 'HUG']
````

````python
def lap_label(seconds, _=None):
    """75.5 -> '1:15.5'. Matplotlib passes a second argument that we ignore."""
    minutes, seconds = divmod(seconds, 60)
    return f"{int(minutes)}:{seconds:04.1f}"
````

## Step 7 – Draw the chart

Two layers share the same axes:

- `violinplot` shows the **shape** of the distribution;
- `swarmplot` shows **every lap** as a dot.

`plt.style.context` applies the dark style to this chart only.

````python
import matplotlib.pyplot as plt
import seaborn as sns

with plt.style.context("dark_background"):
    fig, ax = plt.subplots(figsize=(12, 6))
    sns.violinplot(data=data, x="Driver", y="LapTime(s)", hue="Driver", order=order,
                   palette=palette, inner=None, density_norm="area", legend=False, ax=ax)
    for violin in ax.collections:
        violin.set_alpha(0.55)   # let the dots stand out
    sns.swarmplot(data=data, x="Driver", y="LapTime(s)", order=order, color="#ffffff", linewidth=0, size=3, ax=ax)
    ax.yaxis.set_major_formatter(lap_label)
    ax.set_xlabel("Driver (finishing order)")
    ax.set_ylabel("Lap time (m:ss)")
    ax.set_title(f"{race.event.name}, season {race.event.season}: lap time distributions")
    sns.despine(left=True, bottom=True)
    plt.tight_layout()
    plt.show()
````

![Chart produced by the code above](./img/lap-time-distribution-1.png)

## How to read it

- A **wide** part of a violin means many laps around that time.
- A **short** violin means regular lap times.
- The violin is a smoothed shape, so it extends beyond the real fastest and slowest laps.
  The dots are the actual values.
- Drivers can have different numbers of quick laps.

## Try it yourself

- Use `head(5)` in step 3 to compare only the first five.
- Change the 107 % limit: `pick_quicklaps(1.03)`.
