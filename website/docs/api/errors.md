---
title: Errors
---

# Errors

| Exception | Raised when |
|---|---|
| `FormulaEError` | base class of the library errors |
| `DataNotFoundError` | a season, event, session, driver or file does not exist |
| `DataFormatError` | a file exists but its content is not as expected |

```python
try:
    race = fe.get_session(12, "Jeddah", "R")
except fe.DataNotFoundError as error:
    print(error)     # two rounds match: use the round number
```
