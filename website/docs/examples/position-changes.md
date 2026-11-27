---
title: "Position changes during a race"
---

# Position changes during a race

We follow the position of every driver, lap after lap.

Run the cells **from top to bottom**. Each step explains what the next cell does.

**You need:** `matplotlib`, and Jupyter. From a terminal:
`pip install matplotlib jupyter`

:::tip Run it yourself

This page is generated from `examples/03_position_changes.ipynb` in the project.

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
SEASON = 12
EVENT = 17

race = fe.get_session(SEASON, EVENT, "R")
race
````

````text
<Session season 12 London: Race (R17)>
````

## Step 3 – Understand the `position` column

For race laps, `position` is the **order in which cars completed each lap**. It does not
include time penalties, so the last lap can differ from the official results.

````python
columns = ["lap_number", "position", "driver_code", "elapsed"]
first_lap = race.laps["lap_number"].min()
race.laps[race.laps["lap_number"] == first_lap].sort_values("position")[columns].head()
````

````text
     lap_number  position driver_code                elapsed
252           1         1         DEV 0 days 00:01:19.994000
531           1         2         MOR 0 days 00:01:20.459000
636           1         3         WEH 0 days 00:01:21.005000
566           1         4         MUE 0 days 00:01:21.917000
105           1         5         EVA 0 days 00:01:22.353000
````

## Step 4 – Follow one driver

We take the winner. `pick_driver` accepts a car number, a driver code or a last name.

````python
winner = race.results.iloc[0]
race.laps.pick_driver(winner["car_number"])[columns].head(10)
````

````text
     lap_number  position driver_code                elapsed
601           1         6         BAR 0 days 00:01:22.925000
602           2         7         BAR 0 days 00:02:41.916000
603           3         7         BAR 0 days 00:03:58.771000
604           4         8         BAR 0 days 00:05:12.993000
605           5         5         BAR 0 days 00:06:24.559000
606           6         4         BAR 0 days 00:07:34.894000
607           7         3         BAR 0 days 00:08:45.243000
608           8         3         BAR 0 days 00:09:57.055000
609           9         3         BAR 0 days 00:11:10.868000
610          10         3         BAR 0 days 00:12:24.867000
````

## Step 5 – Draw all drivers

We loop over the results, so that the legend lists drivers in finishing order. For each one:

- `driver_style` gives the team colour, solid for the first driver and dotted for the second;
- a cross marks the last lap of a driver who was **not classified**.

The vertical axis is reversed to put first place at the top. `MultipleLocator` adds a small
tick for every lap and every position.

````python
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

with plt.style.context("dark_background"):
    fig, ax = plt.subplots(figsize=(12, 6.5))

    for result in race.results.itertuples():
        own = race.laps.pick_driver(result.car_number).sort_values("lap_number")
        if own.empty:
            continue
        style = race.driver_style(result.car_number)
        ax.plot(own["lap_number"].astype(int), own["position"].astype(int),
                linewidth=1.8, label=result.driver_code, **style)
        if result.status == "Not classified":
            last = own.iloc[-1]
            ax.plot(last["lap_number"], last["position"], "x", color=style["color"],
                    markersize=8, markeredgewidth=2)

    entries = len(race.results)
    ax.set_ylim(entries + 0.5, 0.5)
    ax.set_yticks([1, *range(5, entries + 1, 5)])
    ax.set_xlim(race.laps["lap_number"].min(), race.laps["lap_number"].max())
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.yaxis.set_minor_locator(MultipleLocator(1))
    ax.tick_params(which="major", length=6)
    ax.tick_params(which="minor", length=3)
    ax.set_xlabel("Lap")
    ax.set_ylabel("Position")
    ax.set_title(f"{race.event.name}, season {race.event.season}: position changes")
    ax.legend(bbox_to_anchor=(1.01, 1.0), loc="upper left", frameon=False, handlelength=3)
    plt.tight_layout()
    plt.show()
````

![Chart produced by the code above](./img/position-changes-1.png)

## How to read it

- A line going **up** means places gained.
- The chart starts at the end of the first recorded lap, not on the starting grid.
- A lapped driver is ranked among the cars that completed the same lap number.

## Places gained since the first recorded lap

This compares each classified driver's position at the end of that lap with the official result.

````python
start_order = (race.laps[race.laps["lap_number"] == first_lap]
               .set_index("car_number")["position"])
summary = race.results.dropna(subset=["position"])[["driver_code", "car_number", "position"]]
summary = summary.assign(first_lap=summary["car_number"].map(start_order))
summary["gained"] = summary["first_lap"] - summary["position"]
summary.sort_values("gained", ascending=False).head()
````

````text
  driver_code  car_number  position  first_lap  gained
9         NAT          23        10         20      10
8         ROW           1         9         18       9
4         BUE          16         5         10       5
7         MAR           3         8         13       5
0         BAR          77         1          6       5
````
