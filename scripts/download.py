#!/usr/bin/env python3
"""Download Formula E timing files from https://results.formulae.fia.com/results

    python scripts/download.py --list            # seasons on the site
    python scripts/download.py 12 --list         # rounds of season 12
    python scripts/download.py 12                # the whole season 12
    python scripts/download.py 12 3              # round 3 only
    python scripts/download.py 12 Berlin         # every round held in Berlin
    python scripts/download.py 12 2 4 -s R Q     # rounds 2 and 4, race and qualifying
    python scripts/download.py 12 --dry-run      # show what would be downloaded

Files go to <data dir>/<season>/<round>/ and new events are added to
events.json. Existing files and events.json entries are kept unless --force is
given (--force replaces files only). Needs Python 3.9+ and the curl command.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

SITE = "https://results.formulae.fia.com"
INDEX = "https://d112sbqg9gqc2x.cloudfront.net"
ROOT = "formula-e/files/results"
SERIES = "ABB FIA Formula E World Championship"
SESSION_CODES = ("FP", "Q", "R")
KINDS = ("Analysis", "Classification", "Weather")

# Event name on the site -> (country, time zone)
PLACES = {
    "Berlin": ("GER", "Europe/Berlin"),
    "Jakarta": ("INA", "Asia/Jakarta"),
    "Jeddah": ("KSA", "Asia/Riyadh"),
    "London": ("GBR", "Europe/London"),
    "Madrid": ("ESP", "Europe/Madrid"),
    "Mexico": ("MEX", "America/Mexico_City"),
    "Miami": ("USA", "America/New_York"),
    "Monaco": ("MON", "Europe/Monaco"),
    "Sanya": ("CHN", "Asia/Shanghai"),
    "São Paulo": ("BRA", "America/Sao_Paulo"),
    "Shanghai": ("CHN", "Asia/Shanghai"),
    "Tokyo": ("JPN", "Asia/Tokyo"),
}
SPELLING = {"São Paolo": "São Paulo"}


class DownloadError(Exception):
    pass


@dataclass(frozen=True)
class Round:
    number: int
    name: str
    folder: str


@dataclass
class RemoteFile:
    target: str  # file name in the data folder
    url: str
    size: int
    amended: bool


# --- Network ----------------------------------------------------------------


def curl(url: str) -> bytes:
    result = subprocess.run(
        ["curl", "--silent", "--show-error", "--fail", "--location",
         "--retry", "2", "--max-time", "60", url],
        capture_output=True,
    )
    if result.returncode:
        raise DownloadError(f"{url}: {result.stderr.decode(errors='replace').strip()}")
    time.sleep(0.15)  # be gentle with the server
    return result.stdout


def list_folder(folder: str, fetch=curl) -> list:
    path = "/".join(quote(part, safe="") for part in folder.split("/"))
    try:
        return json.loads(fetch(f"{INDEX}/{path}/index.json").decode("utf-8-sig"))["items"]
    except (ValueError, KeyError) as error:
        raise DownloadError(f"Unexpected folder listing for {folder}: {error}") from error


# --- Reading the site -------------------------------------------------------


def last_part(item: dict) -> str:
    return item["id"].rstrip("/").split("/")[-1]


def find_seasons(fetch=curl) -> dict:
    """``{season number: folder}``. Folders are numbered from 00 for season 1."""
    seasons = {}
    for item in list_folder(ROOT, fetch):
        match = re.match(r"(\d+)_Season ", last_part(item))
        if match:
            seasons[int(match[1]) + 1] = item["id"]
    return dict(sorted(seasons.items()))


def find_rounds(season_folder: str, fetch=curl) -> list:
    """The rounds of a season. Round 0 (pre-season testing) is left out."""
    rounds = []
    for item in list_folder(season_folder, fetch):
        match = re.match(r"\d+_R(\d+)\s+(.+)", last_part(item))
        if match and int(match[1]) > 0:
            name = match[2].strip()
            rounds.append(Round(int(match[1]), SPELLING.get(name, name), item["id"]))
    return sorted(rounds, key=lambda r: r.number)


def normalise(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold().strip()


def select_rounds(rounds: list, wanted: list) -> list:
    """Rounds matching numbers or names; all rounds if nothing is asked for."""
    if not wanted:
        return rounds
    chosen = {}
    for value in wanted:
        if value.isdigit():
            matches = [r for r in rounds if r.number == int(value)]
        else:
            matches = [r for r in rounds if normalise(value) in normalise(r.name)]
        if not matches or not normalise(value):
            available = ", ".join(f"{r.number}: {r.name}" for r in rounds) or "none"
            raise DownloadError(f"No round matches {value!r}. Available: {available}")
        chosen.update({r.number: r for r in matches})
    return [chosen[number] for number in sorted(chosen)]


def target_name(session: str, filename: str, round_: int):
    """``(session code, local file name)`` for a wanted file, otherwise None."""
    if not filename.lower().endswith(".csv"):
        return None
    kind = next(
        (k for k in KINDS if re.search(rf"(?<![A-Za-z]){k}(?![A-Za-z])", filename)), None
    )
    if kind is None:
        return None
    practice = re.fullmatch(r"Free Practice(?: (\d+))?", session)
    if practice:
        return "FP", f"FP{int(practice[1] or 1):02} {kind}.CSV"
    group = re.fullmatch(r"Qualifying Group ([A-Z])", session)
    if group:
        return "Q", f"Q{round_:02} {kind}_{session}.CSV"
    if session == "Race":
        return "R", f"R{round_:02} {kind}_Race.CSV"
    return None


def find_files(round_: Round, sessions, fetch=curl):
    """The files to download for one round, and the date of its race.

    When a file also exists in an amended version, the amended one comes first.
    Empty files are only returned if there is nothing else.
    """
    found, race_date = {}, None
    series = [i for i in list_folder(round_.folder, fetch) if last_part(i) == SERIES]
    for folder in series:
        for session_item in list_folder(folder["id"], fetch):
            match = re.match(r"(\d{8})\d*_(.+)", last_part(session_item))
            if not match or session_item.get("extention") != "catalog":
                continue
            date, session = match[1], match[2].strip()
            if session == "Race":
                race_date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
            # Skip folders we do not need, to avoid useless requests.
            code = target_name(session, "Weather.csv", round_.number)
            if code is None or code[0] not in sessions:
                continue
            for item in list_folder(session_item["id"], fetch):
                filename = item.get("fileName") or ""
                wanted = target_name(session, filename, round_.number)
                if wanted:
                    file = RemoteFile(
                        wanted[1], SITE + item["url"], int(item.get("size", 0)),
                        "AMENDED" in filename.upper(),
                    )
                    found.setdefault(file.target, []).append(file)
    for versions in found.values():
        versions.sort(key=lambda f: (f.size > 0, f.amended), reverse=True)
    return {target: found[target][0] for target in sorted(found)}, race_date


def missing_files(files: dict) -> list:
    """Files expected next to the ones that were found, but not on the site."""
    expected = set()
    for target in files:
        expected.update(
            re.sub("|".join(KINDS), kind, target, count=1) for kind in KINDS
        )
    return sorted(expected - set(files))


# --- Writing ----------------------------------------------------------------


def save(file: RemoteFile, destination: Path, fetch=curl) -> None:
    content = fetch(file.url)
    if file.size == 0 or not content:
        raise DownloadError("the file on the site is empty")
    if len(content) != file.size:
        raise DownloadError(f"incomplete download ({len(content)} of {file.size} bytes)")
    if b";" not in content.split(b"\n", 1)[0]:
        raise DownloadError("the content is not a timing CSV file")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".part")
    temporary.write_bytes(content)
    temporary.replace(destination)


def read_events(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as error:
        raise DownloadError(f"{path} is not valid JSON, please fix it first: {error}") from error


def write_events(path: Path, events: dict) -> None:
    """Write events.json with one line per event."""
    seasons = []
    for season in sorted(events, key=int):
        rows = ",\n".join(
            f'    "{number}": {json.dumps(entry, ensure_ascii=False)}'
            for number, entry in sorted(events[season].items(), key=lambda e: int(e[0]))
        )
        seasons.append(f'  "{season}": {{\n{rows}\n  }}')
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".part")
    temporary.write_text("{\n" + ",\n".join(seasons) + "\n}\n", encoding="utf-8")
    temporary.replace(path)


def event_entry(round_: Round, race_date) -> dict:
    entry = {"name": round_.name}
    if round_.name in PLACES:
        entry["country"], entry["timezone"] = PLACES[round_.name]
    if race_date:
        entry["date"] = race_date
    return entry


def download(season, rounds, sessions, data_dir: Path, force=False, dry_run=False,
             fetch=curl, log=print) -> int:
    """Download the chosen rounds. Returns the number of files that failed."""
    events_path = data_dir / "events.json"
    events = read_events(events_path)  # fail early if it is broken
    new = kept = failed = 0
    for round_ in rounds:
        log(f"Season {season}, round {round_.number}: {round_.name}")
        try:
            files, race_date = find_files(round_, sessions, fetch)
        except DownloadError as error:
            log(f"  FAILED {error}")
            failed += 1
            continue
        if not files:
            log("  no files found on the site")
            continue
        present = 0
        for target, file in files.items():
            destination = data_dir / str(season) / str(round_.number) / target
            if destination.exists() and not force:
                kept += 1
                present += 1
            elif dry_run:
                log(f"  would download {target}")
                new += 1
            else:
                try:
                    save(file, destination, fetch)
                    log(f"  downloaded {target}")
                    new += 1
                    present += 1
                except (DownloadError, OSError) as error:
                    log(f"  FAILED {target}: {error}")
                    failed += 1
        for target in missing_files(files):
            log(f"  not on the site: {target}")

        entries = events.setdefault(str(season), {})
        if present and not dry_run and str(round_.number) not in entries:
            entries[str(round_.number)] = event_entry(round_, race_date)
            write_events(events_path, events)
            log("  added to events.json")
            if round_.name not in PLACES:
                log(f"  WARNING: add the country and timezone of {round_.name!r} to events.json")
    verb = "to download" if dry_run else "downloaded"
    log(f"\n{new} files {verb}, {kept} already present, {failed} failed")
    return failed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("season", type=int, nargs="?", help="season number, e.g. 12")
    parser.add_argument("rounds", nargs="*", help="round numbers or names (default: all)")
    parser.add_argument(
        "-s", "--sessions", nargs="+", type=str.upper, choices=SESSION_CODES,
        default=list(SESSION_CODES), help="sessions to download (default: all)",
    )
    parser.add_argument(
        "--data-dir", type=Path, default=Path(__file__).resolve().parents[1] / "data",
        help="data folder (default: the project's data folder)",
    )
    parser.add_argument("--force", action="store_true", help="replace existing files")
    parser.add_argument("--dry-run", action="store_true", help="download nothing")
    parser.add_argument("--list", action="store_true", help="list seasons or rounds")
    args = parser.parse_intermixed_args(argv)
    if args.season is None and not args.list:
        parser.error("give a season number, or use --list")

    try:
        seasons = find_seasons()
        if args.season is None:
            print("Seasons on the site:", ", ".join(map(str, seasons)))
            return 0
        if args.season not in seasons:
            raise DownloadError(
                f"Season {args.season} is not on the site. Available: {list(seasons)}"
            )
        rounds = select_rounds(find_rounds(seasons[args.season]), args.rounds)
        if not rounds:
            raise DownloadError(f"No rounds found for season {args.season}")
        if args.list:
            for r in rounds:
                print(f"{r.number:>3}  {r.name}")
            return 0
        failed = download(
            args.season, rounds, args.sessions, args.data_dir, args.force, args.dry_run
        )
        return 1 if failed else 0
    except FileNotFoundError as error:
        print(f"Error: {error}. Is curl installed?", file=sys.stderr)
    except DownloadError as error:
        print(f"Error: {error}", file=sys.stderr)
    except KeyboardInterrupt:
        print("Stopped.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
