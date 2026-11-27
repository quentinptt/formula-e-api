#!/usr/bin/env python3
"""Turn the notebooks of ../examples into documentation pages.

    npm run examples

The pages show the outputs saved in the notebooks, so run and save a notebook
before converting it. Do not edit the generated pages by hand.
"""

import base64
import json
import shutil
from pathlib import Path

WEBSITE = Path(__file__).resolve().parents[1]
NOTEBOOKS = WEBSITE.parent / "examples"
PAGES = WEBSITE / "docs" / "examples"

# notebook -> (page name, description for the overview)
EXAMPLES = {
    "01_team_lap_comparison": ("team-lap-comparison", "Compare teams lap by lap"),
    "02_lap_time_distribution": ("lap-time-distribution", "Lap times of the top 10 as violin plots"),
    "03_position_changes": ("position-changes", "Position of every driver during a race"),
    "04_team_pace_ranking": ("team-pace-ranking", "Rank teams by median lap time"),
}


def text(value):
    return value if isinstance(value, str) else "".join(value)


def fence(language, content):
    return f"````{language}\n{content.rstrip()}\n````"


def convert(notebook: Path, page: str) -> None:
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    parts, images = [], 0
    for cell in cells:
        source = text(cell["source"])
        if cell["cell_type"] == "markdown":
            parts.append(source)
            continue
        parts.append(fence("python", source))
        for output in cell.get("outputs", []):
            data = output.get("data", {})
            if output["output_type"] == "stream" and output.get("name") == "stdout":
                parts.append(fence("text", text(output["text"])))
            elif "image/png" in data:
                images += 1
                name = f"{page}-{images}.png"
                (PAGES / "img" / name).write_bytes(base64.b64decode(text(data["image/png"])))
                parts.append(f"![Chart produced by the code above](./img/{name})")
            elif "text/plain" in data:
                parts.append(fence("text", text(data["text/plain"])))
    title = parts[0].splitlines()[0].lstrip("# ").strip()
    note = (
        f":::tip Run it yourself\n\nThis page is generated from "
        f"`examples/{notebook.name}` in the project.\n\n:::"
    )
    parts.insert(1, note)
    front = f"---\ntitle: {json.dumps(title)}\n---"
    (PAGES / f"{page}.md").write_text("\n\n".join([front, *parts]) + "\n", encoding="utf-8")
    print(f"{notebook.name} -> docs/examples/{page}.md ({images} chart(s))")
    if not images:
        print("  WARNING: no saved chart; run and save the notebook first")


def main() -> None:
    shutil.rmtree(PAGES, ignore_errors=True)
    (PAGES / "img").mkdir(parents=True)
    rows = []
    for stem, (page, description) in EXAMPLES.items():
        convert(NOTEBOOKS / f"{stem}.ipynb", page)
        rows.append(f"| [{description}]({page}.md) | `examples/{stem}.ipynb` |")
    index = [
        "---", "title: Overview", "slug: /examples", "---", "", "# Examples", "",
        "Step-by-step examples, each also available as a notebook. Install "
        "`matplotlib`, `seaborn` and `jupyter` to run them.", "",
        "| Example | Notebook |", "|---|---|", *rows, "",
        "Examples 2 to 4 are adapted from the "
        "[FastF1 examples gallery](https://docs.fastf1.dev/examples_gallery/).", "",
    ]
    (PAGES / "index.md").write_text("\n".join(index), encoding="utf-8")


if __name__ == "__main__":
    main()
