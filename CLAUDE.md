# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

NBA Court Forecast: an in-progress ML project to predict, before tipoff, each team's win probability and scoring margin from BALLDONTLIE API game data. It is a set of standalone Python scripts (no package, no tests, no linter config). Current work is **Milestone 2** (collect historical games, build a clean game table).

The full project plan, with each milestone's tasks, required columns and features, "Done when" criteria, and the planned file layout (`src/`, `data/processed/`, `games_clean.csv`, etc.), is in @docs/NBA_forecast.md. Follow it when deciding what to build next. It has 8 milestones, ending with a championship simulation.
## Setup and commands

```bash
pip install requests python-dotenv pandas
# .env (git-ignored) must contain: BALLDONTLIE_API_KEY=...

python fetch-season.py    # download/cache all games for seasons 2018–2025
python prepare_games.py   # load cached pages into a DataFrame and print sanity checks
python fetch-teams.py     # snapshot /v1/teams
python fetch-games.py     # Milestone 1 demo: 5 games from 2024
```

Run scripts from the repo root: `fetch-season.py` and `prepare_games.py` use paths relative to the current directory (`data/raw/games`), unlike `fetch-teams.py`/`fetch-games.py`, which resolve from `__file__`.

## Data pipeline

- **Raw snapshots** (committed to git): every API response is wrapped as `{"retrieved_at", "endpoint", "query_params", "response"}` and saved as JSON. Games live at `data/raw/games/<season>/page_NNN.json` (100 games per page); teams at `data/raw/teams/teams_response.json`.
- **`fetch-season.py`** paginates `/v1/games` with the `meta.next_cursor` cursor. One file per page means an interrupted run keeps finished pages. A page file that already exists is treated as a cache hit: no request is made, and the next cursor is read from the saved file. So re-running only downloads missing pages, and deleting a page file forces a re-fetch. It sleeps 13s between real requests (free-tier limit of ~5 req/min) and retries 429/5xx and network errors.
- **`prepare_games.py`** globs `data/raw/games/*/page_*.json`, flattens games with `pd.json_normalize` (nested `home_team`/`visitor_team` become `home_team.*` columns), adds `retrieved_at`, and prints value counts for season, status, postseason, postponed, `ist_stage`, and duplicate ids. It is the start of the clean game table.
- `fetch-games.py` writes `data/raw/games/2024/2024-games_response.json` (its snapshot key is `"retrieved at"` with a space). The `page_*.json` glob excludes that file.

## Modeling rules (from README)

- **No leakage:** features for a game may only use information available before that game tips off. That game's final score or stats can't be used.
- **Time-based evaluation:** train on earlier games and test on later games. Don't use a random split.

## Conventions

Commit tags feed the portfolio roadmap ("Progress so far"):
- Major commits (a new capability, dataset, model or result): `Roadmap: <summary> Milestone: <n>`.
- Small commits (fixes, cleanup, docs, refactors): no `Roadmap:` line; add only `Milestone: <n>` if it is milestone work.
- Never write `Milestone: <n> finished` unless Tina says the milestone is finished.
