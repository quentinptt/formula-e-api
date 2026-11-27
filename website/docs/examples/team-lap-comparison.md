---
title: "Comparing teams lap by lap"
---

# Comparing teams lap by lap

We plot the lap time of every driver of a few teams, lap after lap.

Run the cells **from top to bottom**. Each step explains what the next cell does.

**You need:** `matplotlib`, and Jupyter. From a terminal:
`pip install matplotlib jupyter`

:::tip Run it yourself

This page is generated from `examples/01_team_lap_comparison.ipynb` in the project.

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
TEAMS = ["Nissan", "Porsche", "Jaguar"]   # any part of each team name

race = fe.get_session(SEASON, EVENT, "R")
race
````

````text
<Session season 11 Mexico: Race (R2)>
````

## Step 3 – Look at the lap data

`race.laps` is a pandas DataFrame with **one row per driver and per lap**. Lap and sector
times are `Timedelta` values (durations).

````python
laps = race.laps
laps[["driver_code", "team", "lap_number", "lap_time", "s1", "s2", "s3", "pit_in", "pit_out"]].head()
````

````text
  driver_code                              team  lap_number  \
0         WEH  TAG Heuer Porsche Formula E Team           1   
1         WEH  TAG Heuer Porsche Formula E Team           2   
2         WEH  TAG Heuer Porsche Formula E Team           3   
3         WEH  TAG Heuer Porsche Formula E Team           4   
4         WEH  TAG Heuer Porsche Formula E Team           5   

                lap_time                     s1                     s2  \
0 0 days 00:01:21.611000 0 days 00:00:27.519000 0 days 00:00:31.005000   
1 0 days 00:01:17.822000 0 days 00:00:25.088000 0 days 00:00:30.113000   
2 0 days 00:01:16.769000 0 days 00:00:24.787000 0 days 00:00:29.584000   
3 0 days 00:01:16.344000 0 days 00:00:24.564000 0 days 00:00:29.516000   
4 0 days 00:01:15.974000 0 days 00:00:24.479000 0 days 00:00:29.378000   

                      s3  pit_in  pit_out  
0 0 days 00:00:23.087000   False    False  
1 0 days 00:00:22.621000   False    False  
2 0 days 00:00:22.398000   False    False  
3 0 days 00:00:22.264000   False    False  
4 0 days 00:00:22.117000   False    False
````

````python
sorted(laps["team"].unique())   # team names you can use in TEAMS
````

````text
['Andretti Formula E',
 'Cupra Kiro',
 'DS PENSKE',
 'Envision Racing',
 'Jaguar TCS Racing',
 'LOLA YAMAHA ABT Formula E Team',
 'MAHINDRA RACING',
 'Maserati MSG Racing',
 'NEOM McLaren Formula E Team',
 'Nissan Formula E Team',
 'TAG Heuer Porsche Formula E Team']
````

## Step 4 – Keep representative laps

Slow laps (safety car, pit stop, incident) would stretch the vertical axis and hide the
differences between drivers.

- `pick_team("Nissan")` keeps the laps of one team.
- `pick_quicklaps()` keeps the laps within **107 %** of the fastest lap *of the selection it is
  applied to*, here one team.

The table shows how many laps remain. A team without laps in this race is skipped.

````python
selections = {}
for name in TEAMS:
    all_laps = laps.pick_team(name)
    quick = all_laps.pick_quicklaps()
    print(f"{name:10} {len(all_laps):3} laps -> {len(quick):3} quick laps")
    if len(quick):
        selections[name] = quick
````

````text
Nissan      72 laps ->  62 quick laps
Porsche     72 laps ->  62 quick laps
Jaguar      66 laps ->  57 quick laps
````

## Step 5 – Colours and line styles

`race.driver_style(driver)` returns the arguments Matplotlib needs:

- the **colour** of the team for this season (defined in `data/teams.json`);
- a **solid** line for the first driver of the team (lowest car number) and a **dotted** line
  for the second.

````python
for name, team_laps in selections.items():
    for code in team_laps["driver_code"].unique():
        print(name, code, race.driver_style(code))
````

````text
Nissan NAT {'color': '#ff5fa2', 'linestyle': '-'}
Nissan ROW {'color': '#ff5fa2', 'linestyle': ':'}
Porsche WEH {'color': '#d5001c', 'linestyle': '-'}
Porsche DAC {'color': '#d5001c', 'linestyle': ':'}
Jaguar EVA {'color': '#00897b', 'linestyle': '-'}
Jaguar CAS {'color': '#00897b', 'linestyle': ':'}
````

## Step 6 – Format the lap times

Matplotlib works best with plain numbers, so we plot **seconds** and use a small function to
write the axis labels as minutes and seconds.

````python
def lap_label(seconds, _=None):
    """75.5 -> '1:15.5'. Matplotlib passes a second argument that we ignore."""
    minutes, seconds = divmod(seconds, 60)
    return f"{int(minutes)}:{seconds:04.1f}"
````

## Step 7 – Draw the chart

One line per driver. `**race.driver_style(car)` passes the colour and line style to `plot`.
`MultipleLocator` adds a small tick for every lap.

````python
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

fig, ax = plt.subplots(figsize=(12, 5))

for team_laps in selections.values():
    for car, driver_laps in team_laps.groupby("car_number"):
        driver_laps = driver_laps.sort_values("lap_number")
        ax.plot(
            driver_laps["lap_number"].astype(int),
            driver_laps["lap_time"].dt.total_seconds(),
            marker="o", markersize=4,
            label=driver_laps["driver_code"].iloc[0],
            **race.driver_style(car),
        )

ax.yaxis.set_major_formatter(lap_label)
ax.xaxis.set_major_locator(MultipleLocator(5))
ax.xaxis.set_minor_locator(MultipleLocator(1))
ax.set_xlabel("Lap")
ax.set_ylabel("Lap time (m:ss)")
ax.set_title(f"{' vs '.join(selections)}: {race.event.name}, season {race.event.season}")
ax.grid(alpha=0.3)
ax.legend(handlelength=3, ncols=3)
plt.tight_layout()
plt.show()
````

![Chart produced by the code above](./img/team-lap-comparison-1.png)

## How to read it

- **Lower is faster.**
- A line that jumps over several laps means that those laps were filtered out.
- A line that stops early can mean a retirement, or no more quick laps. Check `race.results`.

## Numbers behind the chart

````python
import pandas as pd

chosen = pd.concat(selections.values())
(chosen.assign(seconds=chosen["lap_time"].dt.total_seconds())
       .groupby(["team", "driver_code"])["seconds"]
       .agg(["count", "median", "min"])
       .round(3))
````

````text
                                              count  median     min
team                             driver_code                       
Jaguar TCS Racing                CAS             31  75.910  72.661
                                 EVA             26  76.078  74.136
Nissan Formula E Team            NAT             31  75.878  73.274
                                 ROW             31  75.896  73.629
TAG Heuer Porsche Formula E Team DAC             31  75.668  73.668
                                 WEH             31  75.790  73.675
````

## Try it yourself

- Change `TEAMS`, `SEASON` or `EVENT`, then run all cells again.
- Replace `pick_quicklaps()` with `pick_clean().pick_quicklaps()` to also remove pit laps.
