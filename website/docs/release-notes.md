---
title: Release notes
slug: /release-notes
---

# Release notes

## 0.1.0 (in development)

First version. It is not published on PyPI.

### Library

- Load practice, qualifying and race sessions as pandas tables: laps, results
  and weather.
- Find events by round number or name.
- Lap filters: driver, team, segment, clean laps, quick laps and fastest lap.
- Match laps with the weather.
- Team colours for each season and driver plot styles.
- Custom data sources.

### Tools

- Download script for a season or selected rounds.
- Tests that check every round in the data folder.

### Examples

- Team lap comparison, lap time distribution, position changes and team pace
  ranking.

### Data support

Seasons 10, 11 and 12 have been tried. Earlier seasons have not.

### Known issues

| Where | Issue |
|---|---|
| Season 10: Diriyah, Misano, Portland | no time zone in `events.json`, so laps cannot be matched with the weather |
| Season 10: Diriyah races | a test reports lap 0 as flagged `deleted` |
| Season 11, round 8 | no qualifying files |
| Season 11, round 10, FP2 | no weather file |
| Season 12, round 3, qualifying Group A | the lap file is empty |
| Season 12, round 11, race | lap 0 is wrongly flagged `deleted` |
| Data folder | empty numbered folders directly under `data/` appear as seasons and make two tests fail |
