COURT FORECAST     |     NBA MACHINE LEARNING PROJECT
 
Court Forecast NBA project milestones
 
Build a real data NBA game prediction dashboard
 
Your first version will estimate the home team’s chance of winning and predict the scoring margin before a game. You will collect real historical results through an API, create pregame features with Pandas, compare models, and explain how reliable the results are.
 
## Your first complete product
 
A user selects an upcoming scheduled matchup. The app shows estimated home win probability, predicted home scoring margin, recent team form, and the model’s evaluation period.
 
Example display only: “Home win probability 58%; predicted margin +3 points.” Actual values must come from your evaluated model. These are model estimates, not sportsbook odds.
 
Version one covers regular season games and team results. MVP prediction and roster scenarios are later projects built on this foundation.
 
## End goal: championship odds
 
The final goal of the project is to estimate each team’s chance of winning the NBA championship. A champion cannot be predicted directly: there is only one champion per season, so eight seasons give only eight labels. Instead, the game model from milestones 1–6 estimates single-game win probabilities, and milestone 8 uses it to simulate the playoffs thousands of times. The quality of the title odds depends on the quality of the game model.
 
## The learning route
 
| **Milestone** | **Outcome** | **When** |
| --- | --- | --- |
| 1 and 2 | API data collection and clean game table | Start now |
| 3 and 4 | Pregame features and exploration | Start now with new Pandas practice |
| 5 | Baseline and first model pipeline | Through random forests |
| 6 | Time based validation and probability checks | Next evaluation skills |
| 7 | Dashboard and GitHub release | After evaluation |
| 8 | Championship simulation and title odds | After milestone 6 (probabilities must be checked first) |
 
Exact initial stopping point: complete milestones 1–5. Publish the working data and model pipeline with a clear “evaluation in progress” status. Milestone 6 uses the evaluation concepts you are learning now. Do not claim trustworthy percentages before checking them.
 
# Milestone 1 Connect to the real API
 
Goal: make a small successful request before downloading seasons. Use BALLDONTLIE as the initial provider. No database is required; JSON and CSV files are enough.
 
## Tasks
 
1. Create a repository named court-forecast. Add README.md, requirements.txt, .gitignore, src/, data/raw/, data/processed/, notebooks/, and results/.
 
2. Create a free API account. Store your API key in an environment variable named BALLDONTLIE_API_KEY. Keep local secret files out of Git. Never put the key in a public notebook or frontend.
 
3. Use Python requests to fetch teams, then a small page of historical games. Supply the Authorization header, set a timeout, check the HTTP status, and inspect the JSON structure.
 
4. Extract data into Pandas. Print the returned columns, one record, and pagination metadata. Save the original response with retrieval time and query parameters so you can reproduce the input.
 
## Verified API details on 15 October 2026
 
The documented free tier includes teams, players, and games, with five requests per minute. Game records include dates, team IDs, scores, and status. Use /v1/teams and /v1/games. Games support season filters and cursor pagination; per_page is capped at 100. Player game statistics and injuries require paid access. This first version uses free game results only. [1]
 
## Done when
 
☐ One script fetches a page, saves its response, and prints a readable DataFrame.
 
☐ A missing key or failed request produces a useful error; no secret is committed.
 
## First commit
 
“Add API connection and sample game response.” Before publishing provider data, check its current usage and redistribution terms. You can publish fetching instructions and a schema if sharing the raw data is restricted.
 
# Milestone 2 Build your historical game table
 
Goal: create one trustworthy row per completed regular season game. Begin with one season as a trial, then collect several completed seasons.
 
## Tasks
 
1. Request completed seasons 2018–2025, if available. Verify the provider’s season labels against sample dates; 2025 normally identifies a season beginning in 2025. Start with one season, then expand.
 
2. Follow next_cursor until no further page is returned. Respect the free request limit. Add paced requests, bounded retries for temporary errors, and handling for HTTP 429. Cache responses so rerunning analysis does not download everything again.
 
3. Filter to the provider’s regular season category and final games. Exclude postponed, canceled, unfinished, and nonregular games. Check the season type semantics with sample records, including tournament games; document your exact inclusion rule.
 
4. Flatten team objects and keep the fields below. Deduplicate by game_id. Parse timestamps consistently and sort chronologically.
 
| **Column** | **Meaning** |
| --- | --- |
| game_id and season | Stable game identifier and provider season label |
| game_datetime and game_date | Tipoff timestamp where available and calendar date |
| home_team_id and away_team_id | Team IDs used for joins and feature construction |
| home_score and away_score | Completed game outcomes used for labels and future history |
| status and retrieved_at | Completion check and data retrieval timestamp |
 
## Done when
 
☐ games_clean.csv has unique IDs, valid teams and dates, and no unfinished games.
 
☐ Every retained final game has valid scores and a nonzero margin; suspicious records are reviewed.
 
☐ A season summary reports game counts, missing values, exclusions, and date ranges.
 
Do not assume every season has the same game count. Report what you obtained and investigate gaps instead of silently filling missing results.
 
Note for milestone 8: keep the raw play-in and playoff records (do not delete the raw pages). The game model trains on regular season games, but the championship simulation needs to know how the provider labels play-in and playoff games, and it uses past playoff brackets for backtesting.
 
# Milestone 3 Create features available before tipoff
 
Goal: make one modeling row per game, containing information that would have been known before it began. This is the main reasoning challenge in your project.
 
## Targets
 
home_win is 1 when home_score is greater than away_score, otherwise 0. home_margin is home_score minus away_score. Scores from the game being predicted belong in y, never X.
 
## Tasks
 
1. Turn each completed game into two team-history rows: one for the home team and one for the away team. Include team_id, opponent_id, date, points_for, points_against, and win.
 
2. Within each team and season, sort the history. Calculate rolling statistics from earlier games only. Shift the history by one game before calculating a rolling mean so the current result cannot enter its own features.
 
3. Join each team’s pregame features back to the game table by team_id and game_id. Produce the home and away versions, then create home-minus-away differences.
 
| **Initial feature** | **Definition** |
| --- | --- |
| win_rate_last_10_diff | Difference in win proportion across each team’s previous 10 games |
| margin_last_10_diff | Difference in average points_for minus points_against over prior 10 games |
| points_for_last_10_diff | Difference in average points scored over prior 10 games |
| rest_days_diff | Difference in elapsed calendar days since previous game; define timezone consistently |
 
## Start of season rule
 
Reset rolling history each season. For the first version, require 10 prior games for both teams and exclude rows without that history. Record how many rows this removes. A more flexible imputation strategy can come later.
 
## Done when
 
☐ You manually verify one game’s features using its preceding game records.
 
☐ Changing that game’s final score leaves its own X unchanged, but may change later games’ X.
 
☐ The final feature table has one row per game and no duplicated matchup rows.
 
# Milestones 4 and 5 Explore and build models
 
## Milestone 4 Analyze the data
 
Create an exploratory notebook with four plots: home win rate by season; pregame form difference versus outcome; rest difference versus outcome; scoring margin distribution. Report sample sizes and describe associations without claiming causes.
 
Write three observations and two questions. Example: “Does a recent scoring margin difference predict outcomes better than recent win percentage?” Save a short data dictionary with each feature’s window and timing rule.
 
## Milestone 5 Set up honest model comparisons
 
1. Assign earlier seasons to development and the latest complete season to the final test. For example, use 2018–2024 for development and 2025 for test only after verifying coverage. Freeze the split dates and do not shuffle.
 
2. Make two baselines: classification always predicts a home win; regression always predicts the development training mean margin. Add a simple “better recent win rate wins” rule if desired. Fit or derive all baselines from training data only.
 
3. Build DecisionTreeClassifier and RandomForestClassifier for home_win. Build LinearRegression for home_margin. Use the same initial numeric feature list and record all settings and random seeds.
 
4. For a first development smoke check, train on earlier development seasons and predict the next development season. Report accuracy, precision, recall, F1, a confusion matrix, and regression MAE. This next season is validation, not your final test.
 
## Done when
 
☐ One script prepares X and y, trains the baselines and models, and saves validation predictions.
 
☐ Your comparison table includes model settings, date ranges, game counts, and results.
 
☐ You explain one false positive, one false negative, and the meaning of MAE in points.
 
## Your current stopping point
 
Stop here for an initial GitHub checkpoint. You can complete this with your regression, classification, decision tree, and random forest knowledge, plus guided practice with requests and rolling Pandas features. API integration and pregame feature construction are new engineering tasks, so expect them to take practice.
 
# Milestone 6 Evaluate future game predictions
 
Goal: decide whether the model helps and whether its probabilities deserve to be shown. Extend your evaluation lesson with chronological validation.
 
## Tasks
 
1. Use expanding time folds inside development: train on older seasons, validate on the next season, then expand. Keep all games on the same date in the same fold. Do not use shuffled StratifiedKFold for this forecasting problem.
 
2. Compare a small set of tree depths and min_samples_leaf values using those same folds. Record mean performance and variation. Keep the final test season untouched while choosing models.
 
3. Evaluate probability baselines too: use the training home-win proportion as a constant probability, rather than only an always-home hard label. Compare Brier score or log loss, which assess probability quality.
 
4. Use predict_proba for estimated home-win probability. Check calibration: group predictions into probability ranges and compare average prediction with observed win frequency. Show group counts; a group with few games is weak evidence.
 
5. If you learn calibration methods, fit them using separate chronological development data. Never fit a calibrator on final test outcomes. Otherwise label probabilities as uncalibrated estimates and report the limitation.
 
6. Freeze your model and settings. Refit using development data and evaluate once on the held-out season. Report the same metrics, baseline comparisons, and error patterns.
 
## Be explicit about your test procedure
 
Use a rolling pregame test: the model stays fixed, but after each test game finishes its outcome can enter the history for later test games. That reflects predicting games as a season unfolds. It does not claim to forecast an entire season before it starts. For same-day features, use only games known to have finished before the prediction cutoff.
 
## Done when
 
☐ Your report shows time folds, final test dates, baselines, probability metrics, and calibration counts.
 
☐ You analyze at least five wrong predictions and performance early versus late in the season.
 
☐ You explain that injuries, roster changes, opponent strength, and unusual seasons are not fully captured.
 
A useful portfolio result does not require a spectacular accuracy claim. Reproducible analysis of modest gains or failure to beat a baseline is valuable evidence of sound judgment.
 
# Milestone 7 Build the demo and publish the story
 
## The minimum dashboard
 
Select a scheduled matchup or enter a clearly labeled hypothetical matchup with home and away teams.
 
Show estimated home-win probability, predicted margin, feature comparisons, model version, and data updated time. Use the latest completed game history, not a live game score.
 
Handle no upcoming game, insufficient early-season history, missing data, and failed API refreshes. Show when cached data is being used.
 
## Publish a reviewable project
 
Keep src/fetch_games.py, prepare_games.py, build_features.py, train.py, evaluate.py, and predict.py separate enough to follow. Add notebooks/01_explore.ipynb, results/metrics.csv, a data dictionary, dependency versions, and an optional app.py. A small Streamlit app is enough for the first release.
 
The README should explain the question, source, included seasons, pregame features, time split, baseline comparison, strongest findings, mistakes, limitations, and exact commands to reproduce the work. Add a screenshot and a short demo.
 
## Tests worth including
 
Check unique game IDs, score and label consistency, feature timing, fold ordering, and the current-score leakage test from milestone 3. Test that unavailable history produces a clear response rather than a confident prediction.
 
# Milestone 8 Simulate the championship
 
Goal: turn the game model into each team’s estimated chance of winning the NBA championship, by playing out the play-in and playoffs on the computer thousands of times.
 
## Why simulate instead of predicting the champion directly
 
Each season has exactly one champion. With eight seasons you would have eight labels, far too few to train or evaluate a classifier, and 29 of 30 teams are always “no”. A championship is a sequence of games, so you reuse the game model, which learned from thousands of games, and combine its single-game probabilities through simulation. A team that wins each game 60% of the time wins a best-of-seven series about 71% of the time; the simulation captures effects like this automatically.
 
## Tasks
 
1. Build the bracket from games_clean.csv. Compute final regular season standings per conference and seed teams 1–10. Model the play-in (7 vs 8, 9 vs 10, then the loser of 7–8 against the winner of 9–10) and four best-of-seven playoff rounds. The higher seed has home court; use the 2-2-1-1-1 home pattern. Check the bracket against the real seeds for at least one past season.
 
2. Get a probability for any game. Write one function: given home team, away team, and a cutoff date, build that matchup’s features from games before the cutoff and return the model’s home-win probability. Freeze features at the end of the regular season; the first version does not update form during the playoffs.
 
3. Run a Monte Carlo simulation. For each game, draw a random number and compare it with the home-win probability. Play each series to four wins, advance the winners, and record the champion. Repeat the whole postseason 10,000 times. Title odds = championships won ÷ number of runs. Fix the random seed so results are reproducible, and check that odds across all teams sum to 100%.
 
4. Backtest on past seasons. For each development season, run the simulation using only data available before that season’s play-in began, and compare it with what happened. Report the actual champion’s predicted odds and rank among all teams. Compare against simple baselines: best regular season record wins, and odds proportional to regular season win percentage. Keep the final test season for one last check, as in milestone 6.
 
5. Report the limitations. Title odds are only as trustworthy as the game probabilities, so milestone 6 calibration comes first; uncalibrated probabilities can make favourites look too safe or too weak. Injuries, playoff rotations, and trade deadline changes are not captured. The 2019 season ended in the bubble without true home court, so treat it carefully. Eight seasons are few: a team given 25% that does not win is not by itself a model failure.
 
## Done when
 
☐ The simulation outputs title odds for every playoff and play-in team, summing to 100%, reproducible with a fixed seed.
 
☐ A backtest table shows, for each development season, the actual champion, its predicted odds and rank, and the baseline comparison.
 
☐ The README explains how the simulation works and why the results are estimates, not certainties.
 
## Optional variant: the NBA Cup
 
The same game model can estimate NBA Cup odds with a different bracket: group stage records, then a single-elimination knockout round. Single games make upsets more likely than best-of-seven series.
 
## Later extensions
 
MVP watch requires player-level history and historical award labels, with one winner per season; evaluate it as a separate ranking problem. Roster scenarios require player-level data and explicit playing-time assumptions. Describe them as scenario estimates, not proof of what a transfer causes. Preseason championship odds, before any games are played, would also require simulating the full regular season and a way to rate teams before their first game.
 
## Your first session
 
Create the repo, make one API request, inspect one game, and save the response. Your first commit can be “Connect NBA API and inspect game schema.” Finish milestone 1 before collecting multiple seasons.
 
## Source and access notes
 
[1] BALLDONTLIE NBA API documentation, checked 15 October 2026: https://docs.balldontlie.io/ — authentication, account tiers, pagination, teams, and games. Verify current terms and access before downloading. No authenticated request was made while preparing this guide, so test your key and historical coverage in milestone 1.
 
Tina’s project milestones     •     October 2026 (milestone 8 added November 2026)                                      1