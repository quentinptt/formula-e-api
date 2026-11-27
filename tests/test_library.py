import datetime
from pathlib import Path

import pandas as pd
import pytest

import formulae_api as fe
from formulae_api import parsers
from formulae_api.sources import parse_filename

DATA = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture(scope="module")
def client():
    return fe.Client(DATA)


def session(client, code):
    return client.get_session(12, "Sao Paulo", code)


def td(text):
    return parsers.parse_duration(text)


@pytest.mark.parametrize(
    "text, seconds",
    [("25.217", 25.217), ("1:23.494", 83.494), ("1:00:14.674", 3614.674),
     ("0:00:21.913", 21.913), ("+1.349", 1.349)],
)
def test_parse_duration(text, seconds):
    assert td(text) == pd.Timedelta(seconds=seconds)


def test_parse_gap():
    assert parsers.parse_gap("-") == (pd.Timedelta(0), 0)
    assert parsers.parse_gap("+1.349") == (pd.Timedelta(seconds=1.349), 0)
    assert parsers.parse_gap("1 Lap")[1] == 1
    assert parsers.parse_gap("2 Laps")[1] == 2
    assert parsers.parse_gap("")[1] is pd.NA


def test_bad_values_raise():
    with pytest.raises(fe.DataFormatError):
        td("abc")
    with pytest.raises(fe.DataFormatError, match="missing columns"):
        parsers.parse_analysis("A;B\n1;2\n")


def test_filenames():
    file = parse_filename("Q01 Analysis_Qualifying Group A.CSV", "x")
    assert (file.code, file.number, file.kind, file.segment) == ("Q", 1, "analysis", "Group A")
    assert parse_filename("R01 Weather_Race.CSV", "x").segment is None
    assert parse_filename("FP02 Classification.csv", "x").number == 2
    assert parse_filename("notes.txt", "x") is None


def test_discovery(client):
    assert client.seasons() == [12]
    assert client.get_schedule(12).loc[0, "sessions"] == ["FP1", "Q1", "R1"]
    for name in (1, "1", "sao", "SÃO PAULO"):
        assert client.get_event(12, name).round == 1
    for identifier in ("R", "r1", "Race"):
        assert session(client, identifier).code == "R"
    assert session(client, "Free Practice 1").code == "FP"


@pytest.mark.parametrize("args", [(99, 1, "R"), (12, 99, "R"), (12, "Mars", "R"),
                                  (12, 1, "FP2"), (12, 1, "X")])
def test_not_found(client, args):
    with pytest.raises(fe.DataNotFoundError):
        client.get_session(*args)


@pytest.mark.parametrize("code, laps, results, weather",
                         [("FP", 480, 20, 59), ("Q", 129, 20, 25), ("R", 566, 20, 59)])
def test_every_row_is_loaded(client, code, laps, results, weather):
    s = session(client, code)
    assert (len(s.laps), len(s.results), len(s.weather)) == (laps, results, weather)
    assert s.laps["driver_code"].notna().all()
    assert s.laps["lap_time"].notna().all()
    assert s.weather["rain"].isna().all()
    assert s.date == datetime.date(2025, 12, 6)


@pytest.mark.parametrize("code", ["FP", "Q", "R"])
def test_fastest_laps_match_official_results(client, code):
    s = session(client, code)
    for row in s.results.itertuples():
        laps = s.laps.pick_driver(row.car_number)
        if pd.notna(row.segment):
            laps = laps.pick_segment(row.segment)
        assert laps.pick_fastest()["lap_time"] == row.best_lap_time


def test_race_results(client):
    results = session(client, "R").results
    winner = results.iloc[0]
    assert (winner.driver_code, winner.position, winner.laps) == ("DEN", 1, 30)
    assert winner.total_time == td("59:23.013")
    assert results["position"].isna().sum() == 7
    assert results.set_index("car_number").loc[77, "laps_behind_leader"] == 1


def test_race_positions(client):
    laps = session(client, "R").laps
    final = laps[laps["lap_number"] == 30].sort_values("position")
    assert final.iloc[0]["driver_code"] == "DEN"


def test_qualifying_segments(client):
    q = session(client, "Q")
    assert q.segments == ["Group A", "Group B"]
    assert len(q.laps.pick_segment("group a")) == 65
    assert (q.results["position"] == 1).sum() == 2


def test_deleted_lap_is_flagged(client):
    deleted = session(client, "Q").laps.query("deleted")
    assert list(deleted["car_number"]) == [28]
    assert deleted.iloc[0]["lap_time"] == td("1:20.380")


def test_filters(client):
    laps = session(client, "R").laps
    assert len(laps.pick_driver("DEN")) == len(laps.pick_driver(27)) == 31
    assert len(laps.pick_driver("dennis")) == len(laps.pick_driver("27")) == 31
    assert len(laps.pick_drivers("DEN", "ROW")) == 62
    assert set(laps.pick_team("porsche formula")["car_number"]) == {94, 51}
    assert laps.pick_driver("XXX").pick_fastest() is None
    clean = laps.pick_clean()
    assert isinstance(clean, fe.Laps)
    assert not clean["pit_in"].any() and not clean["pit_out"].any()
    assert clean["lap_number"].min() > 0
    quick = clean.pick_quicklaps()
    assert quick["lap_time"].max() <= quick["lap_time"].min() * 1.07


def test_with_weather(client):
    laps = session(client, "R").laps.pick_driver("DEN").pick_clean()
    merged = laps.with_weather()
    assert isinstance(merged, fe.Laps)
    assert list(merged.index) == list(laps.index)
    assert merged["air_temp"].notna().all()
    gap = (merged["time_utc"] - merged["weather_time_utc"]).abs()
    assert gap.max() <= pd.Timedelta(seconds=61)


def test_returned_data_is_a_copy(client):
    s = session(client, "R")
    results = s.results
    results["team"] = "changed"
    assert (s.results["team"] != "changed").all()


def test_works_without_metadata_or_optional_files(tmp_path):
    folder = tmp_path / "13" / "2"
    folder.mkdir(parents=True)
    (folder / "R02 Analysis_Race.CSV").write_text(
        "NUMBER;LAP_NUMBER;LAP_TIME;ELAPSED\n5;1;1:20.000;1:20.000\n", encoding="utf-8-sig"
    )
    s = fe.Client(tmp_path).get_session(13, 2, "R")
    assert s.event.name == "Round 2"
    assert len(s.laps) == 1
    with pytest.raises(fe.DataNotFoundError):
        s.results
    with pytest.raises(fe.FormulaEError, match="timezone"):
        s.laps.with_weather()


def test_module_functions(monkeypatch):
    monkeypatch.setenv("FORMULAE_DATA", str(DATA))
    assert fe.get_seasons() == [12]
    assert fe.get_session(12, 1, "R").event.name == "São Paulo"


def test_driver_style(client):
    race = session(client, "R")
    first = race.driver_style("ROW")  # car 1
    second = race.driver_style(23)    # car 23, same team
    color = race.event.team_colors["Nissan Formula E Team"]
    assert first == {"color": color, "linestyle": "-"}
    assert second == {"color": color, "linestyle": ":"}
    assert race.driver_style("Rowland") == race.driver_style("1") == first
    assert race.team_color("nissan") == race.team_color("NISSAN FORMULA E TEAM") == color
    assert session(client, "Q").driver_style("NAT") == second
    with pytest.raises(fe.DataNotFoundError):
        race.driver_style("XXX")


def test_missing_team_color_is_grey(tmp_path):
    folder = tmp_path / "13" / "1"
    folder.mkdir(parents=True)
    (folder / "R01 Classification_Race.CSV").write_text(
        "POSITION;NUMBER;TEAM;DRIVER_SHORTNAME\n1;5;New Team;AAA\n", encoding="utf-8"
    )
    race = fe.Client(tmp_path).get_session(13, 1, "R")
    with pytest.warns(UserWarning, match="teams.json"):
        assert race.driver_style("AAA") == {"color": "#808080", "linestyle": "-"}
