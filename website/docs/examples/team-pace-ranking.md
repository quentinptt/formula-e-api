---
title: "Team pace ranking"
---

# Team pace ranking

We rank the teams by their typical race lap time, with a box plot.

Run the cells **from top to bottom**. Each step explains what the next cell does.

**You need:** `matplotlib`, `seaborn`, and Jupyter. From a terminal:
`pip install matplotlib seaborn jupyter`

:::tip Run it yourself

This page is generated from `examples/04_team_pace_ranking.ipynb` in the project.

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
fe.get_schedule(12)
````

````text
    round       name country              sessions
0       1  São Paulo     BRA         [FP1, Q1, R1]
1       2     Mexico     MEX    [FP1, FP2, Q2, R2]
2       3      Miami     USA    [FP1, FP2, Q3, R3]
3       4     Jeddah     KSA    [FP1, FP2, Q4, R4]
4       5     Jeddah     KSA         [FP3, Q5, R5]
5       6     Madrid     ESP    [FP1, FP2, Q6, R6]
6       7     Berlin     GER    [FP1, FP2, Q7, R7]
7       8     Berlin     GER         [FP3, Q8, R8]
8       9     Monaco     MON    [FP1, FP2, Q9, R9]
9      10     Monaco     MON       [FP3, Q10, R10]
10     11      Sanya     CHN  [FP1, FP2, Q11, R11]
11     12   Shanghai     CHN  [FP1, FP2, Q12, R12]
12     13   Shanghai     CHN       [FP3, Q13, R13]
13     14      Tokyo     JPN  [FP1, FP2, Q14, R14]
14     15      Tokyo     JPN            [Q15, R15]
15     16     London     GBR  [FP1, FP2, Q16, R16]
16     17     London     GBR       [FP3, Q17, R17]
````

````python
SEASON = 12
EVENT = 14

race = fe.get_session(SEASON, EVENT, "R")
race
````

````text
<Session season 12 Tokyo: Race (R14)>
````

## Step 3 – Select representative laps

We take all drivers, then remove in laps, out laps, deleted and incomplete laps
(`pick_clean`) and slow laps (`pick_quicklaps`).

````python
selected = race.laps.pick_clean().pick_quicklaps()
print(len(race.laps), "laps ->", len(selected), "representative laps")
````

````text
708 laps -> 334 representative laps
````

## Step 4 – Prepare the data

Each row is one lap, with its team and its time in seconds. The laps of both drivers of a
team are combined.

````python
import pandas as pd

data = pd.DataFrame({
    "Team": selected["team"].astype(str),
    "LapTime(s)": selected["lap_time"].dt.total_seconds(),
})
data.head()
````

````text
                     Team  LapTime(s)
12  Nissan Formula E Team      78.293
16  Nissan Formula E Team      78.136
17  Nissan Formula E Team      77.573
19  Nissan Formula E Team      75.532
20  Nissan Formula E Team      75.743
````

## Step 5 – Rank the teams

We use the **median**: half of the laps are faster and half are slower. A few unusual laps
change it much less than an average.

````python
medians = data.groupby("Team")["LapTime(s)"].median().sort_values()
team_order = list(medians.index)
team_palette = {team: race.team_color(team) for team in team_order}

ranking = pd.DataFrame({
    "Median (s)": medians.round(3),
    "Gap (s)": (medians - medians.iloc[0]).round(3),
    "Laps": data["Team"].value_counts().reindex(team_order),
})
ranking
````

````text
                                Median (s)  Gap (s)  Laps
Team                                                     
Jaguar TCS Racing                   75.970    0.000    35
CUPRA KIRO                          76.012    0.042    35
MAHINDRA RACING                     76.128    0.158    35
Citroën Racing                      76.308    0.338    35
DS PENSKE                           76.369    0.399    32
Andretti Formula E                  76.481    0.511    35
Envision Racing                     76.570    0.600    39
LOLA YAMAHA ABT FORMULA E TEAM      76.757    0.787    36
Porsche Formula E Team              76.914    0.944    18
Nissan Formula E Team               77.138    1.168    34
````

````python
def lap_label(seconds, _=None):
    """75.5 -> '1:15.5'. Matplotlib passes a second argument that we ignore."""
    minutes, seconds = divmod(seconds, 60)
    return f"{int(minutes)}:{seconds:04.1f}"
````

## Step 6 – Draw the box plot

`order` places the fastest team on the left. `fill` wraps long team names on several lines.

````python
from textwrap import fill

import matplotlib.pyplot as plt
import seaborn as sns

with plt.style.context("dark_background"):
    fig, ax = plt.subplots(figsize=(15, 8))
    sns.boxplot(
        data=data, x="Team", y="LapTime(s)", hue="Team", order=team_order,
        palette=team_palette, legend=False, ax=ax,
        whiskerprops={"color": "white"},
        boxprops={"edgecolor": "white"},
        medianprops={"color": "black", "linewidth": 2},
        capprops={"color": "white"},
        flierprops={"markeredgecolor": "white", "markersize": 4},
    )
    ax.set_xticks(range(len(team_order)), [fill(team, 14) for team in team_order])
    ax.yaxis.set_major_formatter(lap_label)
    ax.set(xlabel=None, ylabel="Lap time (m:ss)")
    ax.set_title(f"{race.event.name}, season {race.event.season}: team pace ranking")
    sns.despine(left=True, bottom=True)
    plt.tight_layout()
    plt.show()
````

![Chart produced by the code above](./img/team-pace-ranking-1.png)

## How to read it

- **Black line:** median lap time. Lower is faster.
- **Box:** the middle half of the laps. A short box means regular lap times.
- **Whiskers and circles:** the rest of the spread, and unusual laps.
- Small gaps between medians are not a clear ranking. Traffic and energy saving affect the
  laps, so this is not a measure of pure car speed.

## Try it yourself

- Study qualifying instead: `fe.get_session(SEASON, EVENT, "Q")`.
- Rank by the fastest lap: replace `.median()` with `.min()`, and update the labels.
