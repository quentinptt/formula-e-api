---
title: Download script
---

# Download script

`scripts/download.py` downloads timing files from the
[FIA Formula E results site](https://results.formulae.fia.com/results). It needs
Python 3.9 or later and the `curl` command.

```bash
python scripts/download.py [season] [rounds ...] [options]
```

| Example | Effect |
|---|---|
| `--list` | lists the seasons on the site |
| `12 --list` | lists the rounds of season 12 |
| `12` | downloads the whole season |
| `12 3` | downloads round 3 |
| `12 Berlin` | downloads every round whose name contains "Berlin" |
| `12 2 4 -s R Q` | rounds 2 and 4, race and qualifying only |
| `12 --dry-run` | shows what would be downloaded |

| Option | Meaning |
|---|---|
| `-s`, `--sessions` | `FP`, `Q`, `R` (default: all) |
| `--data-dir` | destination (default: the project's `data` folder) |
| `--force` | replaces existing files |
| `--dry-run` | downloads nothing |
| `--list` | lists seasons or rounds |

## What it does

- Downloads the `Analysis`, `Classification` and `Weather` files of practice,
  qualifying groups and race.
- Skips existing files unless `--force` is given.
- Adds new events to `events.json`, without replacing existing entries.
- For a city it does not know, it prints a warning: add `country` and `timezone`
  yourself.
- Does not add team colours: edit `teams.json` for a new season.

It does not download qualifying duels, track limits, championship standings or
testing sessions. Older seasons are organised differently on the site and may
return no files. The script depends on the current structure of the site.
