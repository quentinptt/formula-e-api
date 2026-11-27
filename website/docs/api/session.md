---
title: Session
---

# Session

One practice, qualifying or race session. Files are read the first time you use
them.

```python
race = fe.get_session(12, "Sao Paulo", "R")
```

## Attributes

| Attribute | Content |
|---|---|
| `laps` | [`Laps`](laps.md), one row per driver and lap |
| `results` | classification ([columns](tables.md#results)) |
| `weather` | weather samples ([columns](tables.md#weather)) |
| `segments` | parts of the session, e.g. `['Group A', 'Group B']`; empty for a race |
| `code` | `"FP"`, `"Q"` or `"R"` |
| `number` | number taken from the file names |
| `name` | `"Free Practice"`, `"Qualifying"` or `"Race"` |
| `date` | calendar date, read from the weather file |
| `event` | parent [`Event`](event.md) |

`laps`, `results` and `weather` return copies: changing them does not change
what the session holds.

## team_color(team)

Colour of a team in this season, from `teams.json`.

```python
race.team_color("Nissan")                  # '#ff5fa2'
```

`team` is the full name, or a part that matches one team only. An unknown team
returns grey (`#808080`) and emits a `UserWarning`.

## driver_style(driver)

Colour and line style of a driver, ready for Matplotlib.

```python
race.driver_style("ROW")    # {'color': '#ff5fa2', 'linestyle': '-'}
race.driver_style("NAT")    # {'color': '#ff5fa2', 'linestyle': ':'}

ax.plot(x, y, **race.driver_style("ROW"))
```

`driver` is a car number, driver code, last name or full name. Within a team,
drivers are ordered by car number: the first has a solid line (`-`), the second
a dotted line (`:`), then `--` and `-.`. An unknown driver raises
`DataNotFoundError`.
