---
title: Table columns
---

# Table columns

Durations are pandas `Timedelta` values. Use `.dt.total_seconds()` to get
seconds.

## laps

| Column | Meaning |
|---|---|
| `segment` | part of the session, such as `Group A` |
| `car_number` | car number |
| `driver_code`, `driver_name`, `first_name`, `last_name` | driver |
| `team`, `manufacturer` | team and manufacturer |
| `group` | group written in the lap file |
| `lap_number` | lap number |
| `lap_time`, `s1`, `s2`, `s3` | lap and sector times |
| `avg_speed_kph`, `top_speed_kph` | speeds |
| `elapsed` | time since the start of the session |
| `time_of_day` | local time at the end of the lap |
| `time_utc` | UTC time at the end of the lap; needs a time zone and weather |
| `pit_in` | the lap ends in the pits |
| `pit_out` | the lap starts in the pits (derived) |
| `pit_time` | pit time written in the file |
| `deleted` | inferred, see [data notes](../getting-started/data-notes.md#deleted-laps) |
| `position` | race only: order of completion of each lap |
| `attack_mode` | Attack Mode flag, may be empty |
| `lap_improvement`, `s1_improvement`, `s2_improvement`, `s3_improvement` | raw codes from the file |

## results

| Column | Meaning |
|---|---|
| `segment`, `group` | part of the session |
| `position` | official position; empty if not classified |
| `car_number` | car number |
| `driver_code`, `first_name`, `last_name`, `full_name`, `country` | driver |
| `team`, `vehicle`, `tyres` | car |
| `status` | race status, e.g. `Classified` |
| `laps` | laps counted |
| `total_time` | race time |
| `gap_to_leader`, `laps_behind_leader` | gap to the first |
| `gap_to_previous`, `laps_behind_previous` | gap to the car ahead |
| `best_lap_time`, `best_lap_number`, `best_lap_kph` | best lap |

## weather

| Column | Meaning |
|---|---|
| `segment` | part of the session |
| `time_utc` | time of the sample |
| `air_temp`, `track_temp` | temperatures |
| `humidity`, `pressure` | humidity and pressure |
| `wind_speed`, `wind_direction` | wind |
| `rain` | rain; `-999` in the file is read as missing |
