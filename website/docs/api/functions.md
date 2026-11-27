---
title: Functions and Client
---

# Functions and Client

## Module functions

| Function | Returns |
|---|---|
| `set_data_dir(path)` | nothing; sets the data folder for the functions below |
| `get_seasons()` | `list[int]`: numbered folders in the data folder |
| `get_schedule(season)` | DataFrame with `round`, `name`, `country`, `sessions` |
| `get_event(season, event)` | [`Event`](event.md) |
| `get_session(season, event, session)` | [`Session`](session.md) |

If `set_data_dir` is not called, the folder is the `FORMULAE_DATA` environment
variable, or `./data`.

### The `event` argument

A round number (`2` or `"2"`), or a name (`"Mexico"`). Case and accents are
ignored, and part of a name is enough when it matches a single event. A name that
matches two rounds raises `DataNotFoundError`.

### The `session` argument

| Value | Session |
|---|---|
| `"R"`, `"Race"` | race |
| `"Q"`, `"Qualifying"` | qualifying |
| `"FP"`, `"Practice"`, `"Free Practice"` | practice, if there is only one |
| `"FP1"`, `"FP2"`, `"Free Practice 2"` | a numbered practice session |

## Client

Use a `Client` to work with several data folders, or another
[source](sources.md).

```python
client = fe.Client("data")
race = client.get_session(12, 1, "R")
```

`Client(source=None)` accepts a folder path, a `Source`, or nothing.

| Method | Returns |
|---|---|
| `seasons()` | season numbers |
| `events(season)` | list of `Event` |
| `get_event(season, event)` | `Event` |
| `get_session(season, event, session)` | `Session` |
| `get_schedule(season)` | DataFrame |
