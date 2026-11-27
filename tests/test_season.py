"""Check that every race weekend in the data folder works with the library.

    .venv/bin/python -m pytest tests/test_season.py            # all rounds
    .venv/bin/python -m pytest tests/test_season.py -k r03     # one round
    .venv/bin/python -m pytest tests/test_season.py -v         # one line per check

Rounds and sessions are found automatically, so new data is tested as soon as it
is added.
"""

from functools import lru_cache
from pathlib import Path

import pandas as pd
import pytest

import formulae_api as fe

DATA = Path(__file__).resolve().parents[1] / "data"
CLIENT = fe.Client(DATA)

# Problems we know about: (season, round, session code, check) -> reason.
# These are reported as "xfail". Once a problem is fixed the test fails with
# "XPASS", as a reminder to remove its line here.
KNOWN_ISSUES = {
    (12, 3, "Q", "test_every_driver_has_laps"): (
        "Source file: the Group A lap file contains only a header row"
    ),
    (12, 11, "R", "test_race_lap_0_is_not_deleted"): (
        "Library: the short lap 0 is wrongly flagged as deleted"
    ),
}

EVENTS = [event for season in CLIENT.seasons() for event in CLIENT.events(season)]
SESSIONS = [session for event in EVENTS for session in event.sessions]


def label(event):
    return f"s{event.season}-r{event.round:02}-{event.name.replace(' ', '_')}"


def params(request_name, sessions):
    """One test case per session, marking the known issues."""
    cases = []
    for s in sessions:
        key = (s.event.season, s.event.round, s.code, request_name)
        marks = []
        if key in KNOWN_ISSUES:
            marks.append(pytest.mark.xfail(reason=KNOWN_ISSUES[key], strict=True))
        cases.append(pytest.param(s, id=f"{label(s.event)}-{s.code}{s.number}", marks=marks))
    return cases


def pytest_generate_tests(metafunc):
    name = metafunc.function.__name__
    if "session" in metafunc.fixturenames:
        metafunc.parametrize("session", params(name, SESSIONS))
    elif "race" in metafunc.fixturenames:
        metafunc.parametrize("race", params(name, [s for s in SESSIONS if s.code == "R"]))
    elif "event" in metafunc.fixturenames:
        metafunc.parametrize("event", EVENTS, ids=label)


@lru_cache(maxsize=None)
def load(session):
    """Read a session once and reuse it. The tables must not be modified."""
    return session.laps, session.results, session.weather


def driver_laps(laps, row):
    """The laps belonging to one line of the results."""
    own = laps[laps["car_number"] == row.car_number]
    if pd.notna(row.segment):
        own = own[own["segment"] == row.segment]
    return own


# --- Each race weekend ------------------------------------------------------


def test_data_was_found():
    assert SESSIONS, f"No sessions found in {DATA}"


def test_event_has_qualifying_and_race(event):
    codes = [s.code for s in event.sessions]
    assert codes.count("R") == 1, f"sessions found: {codes}"
    assert "Q" in codes, f"sessions found: {codes}"


def test_event_is_described(event):
    entry = CLIENT.source.event_metadata().get(str(event.season), {}).get(str(event.round))
    assert entry, "no entry in events.json"
    assert event.timezone, "no timezone in events.json"
    race = event.get_session("R")
    if "date" in entry:
        assert str(race.date) == entry["date"], "events.json date differs from the weather file"


def test_event_can_be_found_by_number(event):
    found = fe.Client(DATA).get_session(event.season, event.round, "R")
    assert found.event.name == event.name


# --- Each session -----------------------------------------------------------


def test_files_are_complete(session):
    files = session.event.source.files(session.event.season, session.event.round)
    found = {(f.segment, f.kind) for f in files if (f.code, f.number) == (session.code, session.number)}
    segments = {segment for segment, _ in found}
    expected = {(s, k) for s in segments for k in ("analysis", "classification", "weather")}
    assert not expected - found, f"missing files: {expected - found}"


def test_tables_load(session):
    laps, results, weather = load(session)
    assert len(laps) and len(results) and len(weather)
    assert not results.duplicated(["segment", "car_number"]).any(), "driver listed twice"


def test_laps_are_consistent(session):
    laps, _, _ = load(session)
    assert not laps.duplicated(["segment", "car_number", "lap_number"]).any(), "duplicate laps"
    assert laps["lap_time"].notna().all(), "missing lap time"
    assert laps["driver_code"].notna().all(), "lap from a driver who is not in the results"
    full = laps.dropna(subset=["lap_time", "s1", "s2", "s3"])
    error = (full["s1"] + full["s2"] + full["s3"] - full["lap_time"]).abs()
    assert not (error > pd.Timedelta(milliseconds=2)).any(), "sectors do not add up"


def test_every_driver_has_laps(session):
    laps, results, _ = load(session)
    missing = [
        (row.segment, row.car_number)
        for row in results[results["laps"] > 0].itertuples()
        if driver_laps(laps, row).empty
    ]
    assert not missing, f"drivers with results but no laps: {missing}"


def test_lap_counts_match_results(session):
    laps, results, _ = load(session)
    wrong = {}
    for row in results.itertuples():
        own = driver_laps(laps, row)
        if session.code == "R":
            own = own[own["lap_number"] > 0]  # race lap 0 is not counted
        # Drivers without any laps are reported by test_every_driver_has_laps.
        if len(own) and len(own) != row.laps:
            wrong[row.car_number] = (len(own), row.laps)
    assert not wrong, f"car: (laps in file, laps in results) {wrong}"


def test_fastest_laps_match_results(session):
    laps, results, _ = load(session)
    wrong = {}
    for row in results.dropna(subset=["best_lap_time"]).itertuples():
        own = driver_laps(laps, row)
        if own.empty:
            continue
        fastest = own.pick_fastest()
        if fastest is None or fastest["lap_time"] != row.best_lap_time:
            wrong[row.car_number] = None if fastest is None else str(fastest["lap_time"])
    assert not wrong, f"fastest lap differs from the official one: {wrong}"


def test_filters_work(session):
    laps, results, _ = load(session)
    first = laps.iloc[0]
    by_number = laps.pick_driver(int(first["car_number"]))
    assert len(by_number) == len(laps.pick_driver(first["driver_code"])) > 0
    clean = laps.pick_clean()
    assert len(clean), "no clean lap"
    assert len(clean.pick_quicklaps()), "no quick lap"


def test_weather_matches_laps(session):
    laps, _, _ = load(session)
    merged = laps.with_weather()
    assert len(merged) == len(laps)
    gap = (merged["time_utc"] - merged["weather_time_utc"]).abs()
    assert gap.notna().all(), "lap without a time or weather sample"
    assert gap.max() <= pd.Timedelta(minutes=5), f"nearest weather sample is {gap.max()} away"


def test_drivers_have_a_style(session):
    _, results, _ = load(session)
    colors = {name.casefold() for name in session.event.team_colors}
    missing = sorted({t for t in results["team"] if t.casefold() not in colors})
    assert not missing, f"teams without a colour in teams.json: {missing}"
    for car in results["car_number"]:
        assert set(session.driver_style(car)) == {"color", "linestyle"}


# --- Each race --------------------------------------------------------------


def test_race_classification(race):
    _, results, _ = load(race)
    positions = results["position"].dropna().tolist()
    assert positions == list(range(1, len(positions) + 1)), f"positions: {positions}"
    winner = results.iloc[0]
    assert pd.notna(winner["total_time"])
    assert winner["laps"] == results["laps"].max()


def test_race_lap_0_is_not_deleted(race):
    laps, _, _ = load(race)
    wrong = laps[(laps["lap_number"] == 0) & laps["deleted"]]
    assert wrong.empty, f"lap 0 flagged as deleted for {len(wrong)} cars"
