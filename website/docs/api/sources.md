---
title: Data sources
---

# Data sources

## LocalSource

The default source. It reads `<root>/<season>/<round>/<file>.CSV`, plus
`events.json` and `teams.json` in `<root>`.

```python
client = fe.Client(fe.LocalSource("data"))
```

## Your own source

Subclass `Source` to read the files from another place.

| Method | Required | Returns |
|---|---|---|
| `seasons()` | yes | season numbers |
| `rounds(season)` | yes | round numbers |
| `files(season, round_)` | yes | list of `DataFile` |
| `read(ref)` | yes | text of a file |
| `event_metadata()` | no | content of `events.json` |
| `team_metadata()` | no | content of `teams.json` |

`DataFile` has the fields `code` (`"FP"`, `"Q"`, `"R"`), `number`, `kind`
(`"analysis"`, `"classification"`, `"weather"`), `segment` (text or `None`) and
`ref`, the identifier passed to `read`.

```python
from formulae_api.sources import parse_filename

class MemorySource(fe.Source):
    def __init__(self, files):          # {(season, round): {file name: text}}
        self.data = files

    def seasons(self):
        return sorted({season for season, _ in self.data})

    def rounds(self, season):
        return sorted(r for s, r in self.data if s == season)

    def files(self, season, round_):
        found = (parse_filename(name, (season, round_, name))
                 for name in self.data[season, round_])
        return [f for f in found if f]

    def read(self, ref):
        season, round_, name = ref
        return self.data[season, round_][name]

client = fe.Client(MemorySource(files))
```
