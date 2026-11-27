---
title: Laps
---

# Laps

`session.laps` is a subclass of `pandas.DataFrame` with extra filters. All
DataFrame operations work, and filters can be chained.

```python
race.laps.pick_team("Porsche").pick_clean().pick_quicklaps()
```

## Filters

| Method | Keeps |
|---|---|
| `pick_driver(driver)` | one driver: car number, driver code or last name |
| `pick_drivers(*drivers)` | several drivers |
| `pick_team(team)` | teams whose name contains `team` |
| `pick_segment(segment)` | one segment, e.g. `"Group A"` |
| `pick_clean()` | complete laps, without in laps, out laps, lap 0 or deleted laps |
| `pick_quicklaps(threshold=1.07)` | laps within `threshold` times the fastest lap of the selection, without deleted laps |

Text comparisons ignore case and accents.

## pick_fastest()

The fastest lap that is not deleted, as a `Series`. Returns `None` if there is
no such lap.

```python
lap = race.laps.pick_fastest()
lap["driver_code"], lap["lap_time"]
```

## with_weather()

Returns the laps with the weather sample closest to the end of each lap. Added
columns: `weather_time_utc`, `air_temp`, `track_temp`, `humidity`, `pressure`,
`wind_speed`, `wind_direction`, `rain`.

It needs a weather file, and a `timezone` for the event in `events.json`.
Without the time zone it raises `FormulaEError`; without the file,
`DataNotFoundError`.
