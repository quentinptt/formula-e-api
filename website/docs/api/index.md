---
title: Overview
slug: /api
---

# API reference

```python
import formulae_api as fe
```

```text
Client ──> Event ──> Session ──> laps (Laps), results, weather
  │
  └── Source: where the files come from
```

| Page | Content |
|---|---|
| [Functions and Client](functions.md) | `get_session`, `get_event`, `get_schedule`, `Client` |
| [Session](session.md) | tables, dates, colours and plot styles |
| [Laps](laps.md) | lap filters |
| [Table columns](tables.md) | columns of `laps`, `results` and `weather` |
| [Event](event.md) | one round of a season |
| [Data sources](sources.md) | reading data from another place |
| [Errors](errors.md) | exceptions |
| [Download script](download-script.md) | `scripts/download.py` |
