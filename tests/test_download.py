"""Tests of scripts/download.py. They use a fake website: no network needed."""

import importlib.util
import json
import sys
from pathlib import Path
from urllib.parse import unquote

import pytest

spec = importlib.util.spec_from_file_location(
    "download", Path(__file__).resolve().parents[1] / "scripts" / "download.py"
)
dl = importlib.util.module_from_spec(spec)
sys.modules["download"] = dl
spec.loader.exec_module(dl)

CSV = b"NUMBER;LAP_NUMBER\n1;1\n"
SEASON = f"{dl.ROOT}/11_Season 12 - 2025-26"
ROUND = f"{SEASON}/02_R02 Mexico"
SERIES = f"{ROUND}/{dl.SERIES}"
RACE = f"{SERIES}/202601101405_Race"


def folder(path):
    return {"id": path, "extention": "catalog"}


def file(path, name, size=len(CSV)):
    return {"id": f"{path}/{name}", "fileName": name, "size": size, "extention": "csv",
            "url": f"/api/getfile/{name}"}


class FakeSite:
    def __init__(self):
        self.contents = {}
        self.folders = {
            dl.ROOT: [folder(SEASON), folder(f"{dl.ROOT}/12_Season 2027 - 2026-27"),
                      folder(f"{dl.ROOT}/06_Formula E: Accelerate - 2020-21")],
            SEASON: [folder(f"{SEASON}/00_R00 Valencia"), folder(ROUND)],
            ROUND: [folder(SERIES), folder(f"{ROUND}/EVO Sessions")],
            SERIES: [folder(RACE), folder(f"{SERIES}/202601101015_Qualifying Duel Final")],
            RACE: [
                file(RACE, "03_R02 Classification_Race.CSV"),
                file(RACE, "03_R02 Classification_Race_AMENDED.CSV", size=0),
                file(RACE, "23_R02 Analysis_Race.CSV"),
                file(RACE, "99_R02 TrackLimits_Race.CSV"),
            ],
        }

    def __call__(self, url):
        if url.startswith(dl.INDEX):
            path = unquote(url[len(dl.INDEX) + 1 : -len("/index.json")])
            return json.dumps({"items": self.folders[path]}).encode()
        return self.contents.get(url.rsplit("/", 1)[1], CSV)


def run(tmp_path, site, **options):
    rounds = dl.find_rounds(dl.find_seasons(site)[12], site)
    lines = []
    failed = dl.download(12, rounds, ["FP", "Q", "R"], tmp_path, fetch=site,
                         log=lines.append, **options)
    return failed, "\n".join(lines)


def test_seasons_and_rounds():
    site = FakeSite()
    assert list(dl.find_seasons(site)) == [12, 13]
    assert [(r.number, r.name) for r in dl.find_rounds(SEASON, site)] == [(2, "Mexico")]


@pytest.mark.parametrize(
    "session, name, expected",
    [
        ("Free Practice", "R01 Weather.CSV", ("FP", "FP01 Weather.CSV")),
        ("Free Practice 3", "23_R05 Analysis_Free Practice 3.CSV", ("FP", "FP03 Analysis.CSV")),
        ("Qualifying Group B", "03_R05 Classification_Qualifying Group B.CSV",
         ("Q", "Q05 Classification_Qualifying Group B.CSV")),
        ("Race", "26_R05 Weather_Race.CSV", ("R", "R05 Weather_Race.CSV")),
        ("Race", "26_R05 Weather_Race.PDF", None),
        ("Race", "99_R05 TrackLimits_Race.CSV", None),
        ("Qualifying Duel Final", "26_R05 Weather_Final.CSV", None),
        ("Rookie Free Practice", "26_R01 Weather_Rookie.CSV", None),
    ],
)
def test_target_name(session, name, expected):
    assert dl.target_name(session, name, 5) == expected


def test_select_rounds():
    rounds = [dl.Round(1, "São Paulo", "a"), dl.Round(4, "Jeddah", "b"), dl.Round(5, "Jeddah", "c")]
    assert dl.select_rounds(rounds, []) == rounds
    assert [r.number for r in dl.select_rounds(rounds, ["jeddah", "4"])] == [4, 5]
    assert [r.number for r in dl.select_rounds(rounds, ["sao paulo"])] == [1]
    for wrong in ("9", "Paris", ""):
        with pytest.raises(dl.DownloadError):
            dl.select_rounds(rounds, [wrong])


def test_download(tmp_path):
    failed, output = run(tmp_path, FakeSite())
    assert failed == 0
    folder_ = tmp_path / "12" / "2"
    assert sorted(p.name for p in folder_.iterdir()) == [
        "R02 Analysis_Race.CSV", "R02 Classification_Race.CSV"
    ]
    assert "not on the site: R02 Weather_Race.CSV" in output
    entry = json.loads((tmp_path / "events.json").read_text(encoding="utf-8"))["12"]["2"]
    assert entry == {"name": "Mexico", "country": "MEX",
                     "timezone": "America/Mexico_City", "date": "2026-01-10"}


def test_existing_data_is_kept_unless_forced(tmp_path):
    target = tmp_path / "12" / "2" / "R02 Analysis_Race.CSV"
    target.parent.mkdir(parents=True)
    target.write_text("mine")
    (tmp_path / "events.json").write_text('{"12": {"2": {"name": "My name"}}}')
    run(tmp_path, FakeSite())
    assert target.read_text() == "mine"
    assert "My name" in (tmp_path / "events.json").read_text()
    run(tmp_path, FakeSite(), force=True)
    assert target.read_bytes() == CSV
    assert "My name" in (tmp_path / "events.json").read_text()


def test_dry_run_writes_nothing(tmp_path):
    failed, output = run(tmp_path, FakeSite(), dry_run=True)
    assert failed == 0 and "would download" in output
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("content", [b"", b"<html>error</html>", CSV[:-3]])
def test_bad_download_is_not_saved(tmp_path, content):
    site = FakeSite()
    site.contents["23_R02 Analysis_Race.CSV"] = content
    failed, _ = run(tmp_path, site)
    assert failed == 1
    assert not (tmp_path / "12" / "2" / "R02 Analysis_Race.CSV").exists()


def test_broken_events_file_stops_before_downloading(tmp_path):
    (tmp_path / "events.json").write_text('{"12": {},}')
    with pytest.raises(dl.DownloadError, match="not valid JSON"):
        run(tmp_path, FakeSite())
    assert not (tmp_path / "12").exists()
