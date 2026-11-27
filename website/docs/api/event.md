---
title: Event
---

# Event

One round of a season.

```python
event = fe.get_event(12, "Mexico")
event.sessions
race = event.get_session("R")
```

| Attribute or method | Content |
|---|---|
| `season`, `round` | numbers |
| `name` | from `events.json`, otherwise `Round N` |
| `country`, `timezone` | from `events.json`, otherwise `None` |
| `sessions` | list of [`Session`](session.md): practice, qualifying, race |
| `get_session(identifier)` | one session; see [accepted values](functions.md#the-session-argument) |
| `team_colors` | `{team name: colour}` of the season |
| `source` | the [data source](sources.md) |
