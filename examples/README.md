# Examples

Step-by-step notebooks. Each one is independent: open it and run the cells from
top to bottom.

| Notebook | What you learn |
|---|---|
| [01_team_lap_comparison](01_team_lap_comparison.ipynb) | Load a race, filter laps and compare teams lap by lap |
| [02_lap_time_distribution](02_lap_time_distribution.ipynb) | Violin plot of the lap times of the top 10 |
| [03_position_changes](03_position_changes.ipynb) | Position of every driver during the race |
| [04_team_pace_ranking](04_team_pace_ranking.ipynb) | Rank the teams by median lap time |

## Requirements

From the project folder, with the Python used by your notebooks:

```bash
pip install pandas matplotlib seaborn jupyter
```

The notebooks use the files in `data/`. To download more:

```bash
python scripts/download.py 11 Mexico
```

Examples 2 to 4 are adapted from the
[FastF1 examples gallery](https://docs.fastf1.dev/examples_gallery/).
