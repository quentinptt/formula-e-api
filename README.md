# formulae-api

Load and analyse Formula E timing data with pandas.

## Documentation

The documentation website is in [`website/`](website/README.md):

```bash
cd website
npm install
npm start
```

## Data

The timing files are not part of the repository. After cloning, download the
seasons you need (see below). The tests need seasons 10 to 12.

## Install

```bash
uv venv
uv pip install -e ".[dev]"
.venv/bin/python -m pytest
```

## Download data

```bash
python scripts/download.py --list            # seasons on the site
python scripts/download.py 12 --list         # rounds of a season
python scripts/download.py 12                # a whole season
python scripts/download.py 12 3              # one round
python scripts/download.py 12 Berlin -s R    # by name, races only
```

Add `--dry-run` to preview, or `--force` to replace existing files. New events
are added to `data/events.json`. The script needs `curl`. Check the terms of the
[results site](https://results.formulae.fia.com/results) before sharing the data.

## Check the data

```bash
.venv/bin/python -m pytest tests/test_season.py          # every round
.venv/bin/python -m pytest tests/test_season.py -k r03   # one round
```

Known problems are listed in `KNOWN_ISSUES` in `tests/test_season.py` and are
reported as `xfail`.

## Examples

Step-by-step notebooks with charts are in [`examples/`](examples/README.md).

## Quick start

```python
import formulae_api as fe

fe.set_data_dir("data")                       # default: ./data or $FORMULAE_DATA

fe.get_schedule(12)                           # events that have data

race = fe.get_session(12, "Sao Paulo", "R")   # or (12, 1, "R"); also "Q", "FP"
race.results                                  # official classification
race.weather                                  # weather samples
race.laps                                     # one row per car and lap

den = race.laps.pick_driver("DEN").pick_clean()
den["lap_time"].median()
den.with_weather()[["lap_number", "lap_time", "track_temp"]]

quali = fe.get_session(12, 1, "Q")
quali.segments                                # ['Group A', 'Group B']
quali.laps.pick_segment("Group A").pick_fastest()
```

## Team colours and driver styles

```python
race = fe.get_session(12, "Sao Paulo", "R")
race.team_color("Nissan")                   # '#ff5fa2'
ax.plot(x, y, **race.driver_style("ROW"))   # team colour, solid line
ax.plot(x, y, **race.driver_style("NAT"))   # team colour, dotted line
```

Colours are set for each season in `data/teams.json`:

```json
{"12": {"Nissan Formula E Team": "#ff5fa2"}}
```

Use the team name as written in the files (case and accents are ignored). The
first driver of a team, by car number, is solid and the second dotted. A team
without a colour is drawn grey, with a warning.

## Lap filters

| Method | Keeps |
|---|---|
| `pick_driver` / `pick_drivers` | car number, driver code or last name |
| `pick_team` | team name, partial match |
| `pick_segment` | a segment such as `Group A` |
| `pick_clean` | complete laps, excluding in laps, out laps, lap 0 and deleted laps |
| `pick_quicklaps(1.07)` | laps within 107 % of the fastest in the selection |
| `pick_fastest` | the single fastest lap (not deleted), or `None` |

## Adding data

```
data/
  events.json
  <season>/<round>/
    FP01 Analysis.CSV
    Q01 Classification_Qualifying Group A.CSV
    R01 Weather_Race.CSV
```

File names are `<FP|Q|R><number> <Analysis|Classification|Weather>[_<label>].CSV`.
Anything after the session word in the label (e.g. `Group A`) becomes the segment.

Describe each new event in `data/events.json`:

```json
{"12": {"1": {"name": "São Paulo", "country": "BRA", "timezone": "America/Sao_Paulo"}}}
```

Without an entry the data still loads, but the event is named `Round N` and
`with_weather()` is unavailable, because lap times are in local time and
weather times are in UTC.

## Things to know about the data

- `deleted` is inferred: a lap faster than the driver's official best lap in
  that segment. The files have no explicit flag.
- `position` in race laps is the order in which cars completed each lap. It does
  not include penalties; use `results` for the official order.
- Most races start at lap 1, some at lap 0 (one more row than the `laps` count
  in the results).
- `results` of a split session has one ranking per segment.
- The `*_improvement` columns are the raw codes from the files.

## Another data source

Subclass `formulae_api.Source` (`seasons`, `rounds`, `files`, `read`) and pass
it to `fe.Client(...)`.
