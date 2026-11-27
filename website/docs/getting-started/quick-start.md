---
title: Quick start
---

# Quick start

Run these lines from the project folder.

## Load a race

```python
import formulae_api as fe

fe.set_data_dir("data")            # default: ./data or $FORMULAE_DATA

fe.get_seasons()                   # season folders in the data folder
fe.get_schedule(12)                # events of a season

race = fe.get_session(12, "Sao Paulo", "R")
```

The last argument is the session: `"R"` (race), `"Q"` (qualifying) or `"FP1"`,
`"FP2"`, `"FP3"` (practice). When a city hosts two rounds, use the round number:
`fe.get_session(12, 4, "R")`.

## Read the tables

```python
race.results      # official classification, one row per driver
race.laps         # one row per driver and lap
race.weather      # weather samples
```

## Filter the laps

Filters can be chained.

```python
den = race.laps.pick_driver("DEN").pick_clean()
den["lap_time"].median()

race.laps.pick_team("Nissan").pick_quicklaps()
race.laps.pick_fastest()
```

## Add the weather

```python
den.with_weather()[["lap_number", "lap_time", "track_temp"]]
```

## Qualifying groups

```python
quali = fe.get_session(12, 1, "Q")
quali.segments                                     # ['Group A', 'Group B']
quali.laps.pick_segment("Group A").pick_fastest()
```

## Plot with team colours

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
for code in ("ROW", "NAT"):
    laps = race.laps.pick_driver(code).pick_quicklaps()
    ax.plot(laps["lap_number"].astype(int),
            laps["lap_time"].dt.total_seconds(),
            label=code, **race.driver_style(code))
ax.set_xlabel("Lap")
ax.set_ylabel("Lap time (s)")
ax.legend()
plt.show()
```

Both drivers get the Nissan colour: one solid line, one dotted.
