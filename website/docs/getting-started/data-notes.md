---
title: Things to know about the data
---

# Things to know about the data

## Lap numbers

Most races start at lap `1`. Some start at lap `0`, which gives one row more than
the official lap count (for example season 12, rounds 1 and 11). `pick_clean()`
excludes lap `0`. Check `race.laps["lap_number"].min()` before comparing races.

## Deleted laps

The files have no "deleted" flag. The library **infers** it: a lap faster than
the driver's official best lap in the same segment is marked `deleted`. In some
races a short lap `0` is wrongly marked this way.

## Positions

In race laps, `position` is the order in which cars completed each lap. It does
**not** include time penalties. Use `results` for the official order.

## Slow laps

`pick_clean()` keeps slow laps behind a safety car. `pick_quicklaps()` removes
laps slower than 107 % of the fastest lap **of the selection**. When one lap is
much faster than the others, this can remove many laps, so check how many remain.

## Attack Mode

`attack_mode` tells whether a lap was run in Attack Mode. It is empty in some
files, for example season 11, Mexico race.

## Empty values

Some source fields are always or sometimes empty, such as `top_speed_kph`. A
rain value of `-999` is read as missing.

## Qualifying

`results` of a split session has one ranking per segment. Qualifying duels are
not downloaded by the script.
