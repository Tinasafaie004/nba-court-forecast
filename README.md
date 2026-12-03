# NBA Court Forecast

An in-progress machine learning project that will estimate, before tipoff, each NBA team's chance of winning and the likely scoring margin. It uses real game data from the [BALLDONTLIE API](https://www.balldontlie.io/).

**Status: 1 of 8 milestones complete, Milestone 2 in progress.** There is no prediction model yet. The project can download every game from the 2018–2025 seasons and load them into a single table.

## What works today

- `fetch-season.py` downloads every game from the 2018–2025 seasons, 100 games per page, and saves each page to `data/raw/games/<season>/page_NNN.json`.
  - Pages that are already saved are skipped, so if a run stops partway, running it again downloads only the missing pages.
  - It waits 13 seconds between requests to stay under the API's rate limit, and retries when the network fails or the server returns a 429 or 5xx error.
- `prepare_games.py` loads all saved pages into one pandas table and prints checks: games per season, game status, postseason and postponed counts, In-Season Tournament stage, and duplicate game IDs.
- `fetch-teams.py` downloads team data and saves it to `data/raw/teams/teams_response.json`.
- `fetch-games.py` downloads five games from the 2024 season and saves them to `data/raw/games/2024/2024-games_response.json`.
- Each snapshot records when the data was retrieved, the endpoint, and the query used, so later work can start from a known copy of the data.

## Roadmap

- [x] **Milestone 1:** Connect to the API, inspect five games, and save a snapshot
- [ ] **Milestone 2:** Collect historical games and create a clean game table *(next)*
- [ ] **Milestone 3:** Create features using information available before tipoff
- [ ] **Milestone 4:** Explore team performance and explain patterns
- [ ] **Milestone 5:** Compare baseline predictions with initial ML models
- [ ] **Milestone 6:** Evaluate on later games and check probability quality
- [ ] **Milestone 7:** Build a dashboard and document the findings
- [ ] **Milestone 8:** Simulate the playoffs to estimate each team's championship odds

## Two rules for the model

- **Only use what was known before the game.** A pregame prediction can't use that game's final score or stats, because that information wouldn't exist yet.
- **Test on later games.** Training on earlier games and testing on later ones matches how the model would really be used.

## Tech stack

Python, Pandas, Requests, and the BALLDONTLIE API. scikit-learn is planned for the modeling milestones.

## Run it

You'll need Python and a BALLDONTLIE API key.

1. Install the dependencies:

   ```bash
   pip install requests python-dotenv pandas
   ```

2. Create a file named `.env` in the project folder. Git ignores this file, so your key stays private:

   ```text
   BALLDONTLIE_API_KEY=your_key_here
   ```

3. From the project folder, download the seasons and then build the game table:

   ```bash
   python fetch-season.py
   python prepare_games.py
   ```

   A full download (about 110 pages) takes roughly 25 minutes because of the rate limit. If all the pages are already saved, it finishes in seconds.

4. Optionally, refresh the team snapshot or rerun the Milestone 1 sample:

   ```bash
   python fetch-teams.py
   python fetch-games.py
   ```

`fetch-season.py` never overwrites a saved page. To download a page again, delete its file first. `fetch-teams.py` and `fetch-games.py` replace their saved snapshot each time they run.

## Project files

```text
nba-court-forecast/
├── data/raw/
│   ├── games/
│   │   ├── 2018/page_001.json … page_014.json
│   │   ├── …
│   │   └── 2025/
│   └── teams/teams_response.json
├── fetch-season.py
├── prepare_games.py
├── fetch-games.py
├── fetch-teams.py
└── README.md
```
