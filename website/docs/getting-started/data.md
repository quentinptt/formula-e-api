---
title: Data
---

# Data

The library reads CSV files from a local folder.

## Download

```bash
python scripts/download.py --list            # seasons on the site
python scripts/download.py 12 --list         # rounds of season 12
python scripts/download.py 12                # the whole season
python scripts/download.py 12 3              # one round
```

All options are described in [Download script](../api/download-script.md).
The files come from the
[FIA Formula E results site](https://results.formulae.fia.com/results). Check
its terms before you share or publish the data.

## Folder layout

```text
data/
  events.json
  teams.json
  <season>/
    <round>/
      FP01 Analysis.CSV
      FP01 Classification.CSV
      FP01 Weather.CSV
      Q01 Analysis_Qualifying Group A.CSV
      R01 Weather_Race.CSV
```

File names follow
`<FP|Q|R><number> <Analysis|Classification|Weather>[_<label>].CSV`. Text after
the session word in the label, such as `Group A`, becomes the **segment**.

| File | One row per |
|---|---|
| `Analysis` | driver and lap |
| `Classification` | driver |
| `Weather` | weather sample, about one per minute |

## events.json

Name, country and time zone of each event, by season and round:

```json
{
  "12": {
    "1": {"name": "São Paulo", "country": "BRA", "timezone": "America/Sao_Paulo"}
  }
}
```

Without an entry the data still loads, but the event is called `Round N` and
`with_weather()` is not available: lap times are in local time and weather times
are in UTC.

## teams.json

Colour of each team, for each season:

```json
{
  "12": {
    "Nissan Formula E Team": "#ff5fa2",
    "Porsche Formula E Team": "#d5001c"
  }
}
```

Write the team name as in the CSV files. Case and accents are ignored. The
colours provided are chosen for readability and are not official. A team without
a colour is drawn grey, with a warning.
