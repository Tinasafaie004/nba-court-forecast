# prepare_games.py
# Loads every cached season page into one DataFrame and labels each game's type.
#
# What I learned: an API can label the same kind of game differently from one
# season to the next, so its labels must be checked against the data, not trusted.


from pathlib import Path
import pandas as pd
import json


# Load all cached season pages into one list of games,
# tagging each game with the time its page was retrieved.
all_games=[]

for file in sorted(Path("data/raw/games").glob("*/page_*.json")):
    page_games=[]
    with file.open(encoding="utf-8") as f:
        snapshot=json.load(f) 
        page_games.extend(snapshot["response"]["data"])
        for game in page_games:
            game["retrieved_at"]=snapshot["retrieved_at"]
        all_games.extend(page_games)

# json_normalize flattens nested objects, so "home_team" becomes columns like "home_team.full_name".
df=pd.json_normalize(all_games)

# --- Inspection (uncomment to rerun) ---

# Games per season, and unfinished, postseason and postponed games
# print(df["season"].value_counts().sort_index())
# print(df["status_state"].value_counts())
# print(df["postseason"].value_counts())
# print(df["postponed"].value_counts())

# Games per team in the 2025 regular season
# reg_2025=df[(df["season"]==2025) & (df["postseason"]==False)]
# counts = reg_2025["home_team.full_name"].value_counts() + reg_2025["visitor_team.full_name"].value_counts()
# print(counts.sort_values())


# NBA Cup stages
# print(df["ist_stage"].value_counts(dropna=False))

# Duplicate game IDs (result: none)
# print(df["id"].duplicated().sum())


# --- Known issues in the API data ---
# 1. Play-in games are not labeled consistently: some seasons mark them as
#    postseason, others as regular season.
# 2. Some teams show 83 or 84 regular-season games, because play-in games and
#    the NBA Cup Championship are mixed in with the regular season.


# --- Fix: add a game_type column ---
# Planned values: "regular", "playoff", "playin", and the "nba_cup_final".

# Step 1: default every game to "regular".
df["game_type"]="regular"


# Step 2: label every postseason game "playoff".
# This also catches the play-ins the API marks as postseason; step 3 relabels them.
playoff_mask=(df["postseason"]==True)
df.loc[playoff_mask,"game_type"]="playoff"

# Step 3: relabel play-in games by ID, using the file saved by fetch_playin.py.
# This runs after step 2, so the "playoff" label cannot overwrite them.
playin_folder=Path("data/raw/playins")
playins_2018_2025_file=playin_folder/"playin_games.json"

with playins_2018_2025_file.open(encoding="utf-8") as f:
        playins_snapshot=json.load(f) 
        playins_snapshot_data=playins_snapshot["response"]["data"]
        for playin in playins_snapshot_data :
            playin_id=playin["id"]
            playin_mask= (df["id"]==playin_id)
            df.loc[playin_mask,"game_type"]="playin"

# --- Checks ---
# Games per type (expected: 37 play-ins)
# print(df["game_type"].value_counts())

# Play-in games per team in 2025
# playins_2025=df[(df["season"]==2025) & (df["game_type"]=="playin")]
# playin_counts = playins_2025["home_team.full_name"].value_counts().add(playins_2025["visitor_team.full_name"].value_counts(), fill_value=0).astype(int)
# print(playin_counts.sort_values())

# Regular-season games per team in 2025
# reg_2025=df[(df["season"]==2025) & (df["game_type"]=="regular")]
# counts = reg_2025["home_team.full_name"].value_counts() + reg_2025["visitor_team.full_name"].value_counts()
# print(counts.sort_values())

# Teams whose regular-season count is not 82, for every season (82 = a full season)
# regs=df[(df["season"].isin(list(range(2018,2026)))) & (df["game_type"]=="regular")]
# home = regs[["season","home_team.full_name"]].value_counts() 
# away=regs[["season", "visitor_team.full_name"]].value_counts()
# home=home.rename_axis(["season","team"])
# away=away.rename_axis(["season","team"])
# counts=home.add(away,fill_value=0).astype(int)
# print(counts[counts!=82].sort_values().unstack("season").fillna("-"))

# Result:
# - 2018, 2021, 2022: every team has 82.
# - 2019: fewer games, because COVID cut the season short.
# - 2020: every team has 72, the length the league scheduled.
# - 2023, 2024, 2025: two teams each season have 83, because the NBA Cup Final
#   is still labeled as a regular-season game.


# --- Fix: label the NBA Cup Final ---
# ist_stage == "Championship" only marks the 2025 final:
# print(df.loc[df["ist_stage"]=="Championship",["season","id","ist_stage"]])
# So the 2023 and 2024 finals are found by hand (the two teams with 83 games),
# and 2025 onward is found through ist_stage.

# Step 1: find the 2023 and 2024 finals by their teams and month.
# 2023: Lakers vs Pacers. 2024: Bucks vs Thunder.
# nba_cup_final_2023_teams=["Los Angeles Lakers","Indiana Pacers"]
# nba_cup_final_2023=df.loc[(df["season"]==2023) & (df["date"].str[5:7] == "12") & df["home_team.full_name"].isin(nba_cup_final_2023_teams) & df["visitor_team.full_name"].isin(nba_cup_final_2023_teams), ["id", "date"]]
# print(nba_cup_final_2023)
# Result: id 8258317, 2023-12-09

# nba_cup_final_2024_teams=["Milwaukee Bucks","Oklahoma City Thunder"]
# nba_cup_final_2024=df.loc[(df["season"]==2024) & (df["date"].str[5:7] == "12") & df["home_team.full_name"].isin(nba_cup_final_2024_teams) & df["visitor_team.full_name"].isin(nba_cup_final_2024_teams), ["id", "date"]]
# print(nba_cup_final_2024)
# Result: id 17195500, 2024-12-17

# Step 2: find the 2025 final through ist_stage.
# nba_cup_final_2025=df.loc[(df["season"]==2025) & (df["ist_stage"]=="Championship"),["id","date"]]
# print(nba_cup_final_2025)
# Result: id 20377171, 2025-12-16

# Step 3: label the three finals "nba_cup_final" by ID.
# Note: the Cup Final IDs could later be saved to a file, like the play-in IDs.
nba_cup_finals_2023_to_2025=[8258317,17195500,20377171]
nba_cup_finals_mask=(df["id"].isin(nba_cup_finals_2023_to_2025))
df.loc[nba_cup_finals_mask,"game_type"]="nba_cup_final"
# TODO: future seasons. The ID list above only covers 2023-2025, so a 2026+ Cup Final
# would stay "regular" unless its ID is added by hand. Also label games where
# ist_stage == "Championship", so later finals are caught automatically
# (as long as the API keeps filling ist_stage).

# --- Checks after labeling ---
# Games per type
print(df["game_type"].value_counts())

# Teams whose regular-season count is not 82 (the 83s should now be gone)
regs=df[(df["season"].isin(list(range(2018,2026)))) & (df["game_type"]=="regular")]
home = regs[["season","home_team.full_name"]].value_counts() 
away=regs[["season", "visitor_team.full_name"]].value_counts()
home=home.rename_axis(["season","team"])
away=away.rename_axis(["season","team"])
counts=home.add(away,fill_value=0).astype(int)
print(counts[counts!=82].sort_values().unstack("season").fillna("-"))
# Result: only 2019 and 2020 remain, both explained by their shortened seasons.


# =====================================================================
# TODO: remaining Milestone 2 work (see docs/NBA_forecast.md)
# =====================================================================
#
# --- Remaining checks ---
# [A] Suspicious record: game id 48851 (2019-03-01, Hawks vs Bulls) is a 155-155 tie,
#     period 8. NBA games can't end tied; this was the 4OT game the Hawks won 168-161.


#    solution for A: hardcoding the total scores of the game as an exception:

hawksVsbulls2018_ot4_id=48851
df.loc[df["id"]==hawksVsbulls2018_ot4_id,"home_team_score"]=168
df.loc[df["id"]==hawksVsbulls2018_ot4_id,"visitor_team_score"]=161

#checkin aagin
#print(df.loc[df["id"]==48851, ["id", "season", "home_team_score", "visitor_team_score", "period", "status"]])

######################################################################################

# [B] Missing datetime: 11 games on 2022-12-02 have no datetime, but date is always
#     present. Use date as the main date column; accept datetime as sometimes missing.

print(df.loc[(df["season"]==2022) & df["datetime"].isna(), "id"].value_counts().sum())
df=df.drop(columns=["datetime"])
print("datetime" in df.columns)   # should print False

# [x] Checks that already pass (raw data, all 10,231 games, seasons 2018-2025):
#     - status: every game is "Final" (status_state "final").
#     - postponed: none.
#     - scores: no missing and no zero home/visitor scores.
#     - teams: 30 distinct team ids.
#     - ids: no duplicate game ids.
#     - date: never missing.
#     - ties: 2 games (both 4OT, period 8; the API has no ot4 field):
#         48851 (2019-03-01, regular season) -> fixed in [A].
#         61851 (2019-05-03, playoffs, Blazers vs Nuggets) -> left as is; playoff
#         games are excluded from the clean table. Recheck if raw playoff scores
#         are used later (milestone 8 backtests).
#
# --- Major tasks ---
# [ ] Build the clean table: keep only game_type == "regular"

clean_df=df[df["game_type"]=="regular"].copy() #--> have to create a copy because later changes might gte confused with the original

# [ ] Keep and rename columns to the plan's names:
#     id -> game_id, home_team.id -> home_team_id, visitor_team.id -> away_team_id,
#     home_team_score -> home_score, visitor_team_score -> away_score,
#     datetime -> game_datetime, date -> game_date, plus season, status, retrieved_at.

#     Note: datetime was dropped in [B], so there is no game_datetime column.

# Select with the current (flattened) names, then rename.
keep=["id", "season", "date", "home_team.id", "visitor_team.id",
      "home_team_score", "visitor_team_score", "status", "retrieved_at"]
clean_df=clean_df[keep]

clean_df=clean_df.rename(columns={
    "id": "game_id",
    "date": "game_date",
    "home_team.id": "home_team_id",
    "visitor_team.id": "away_team_id",
    "home_team_score": "home_score",
    "visitor_team_score": "away_score",
})

# [ ] Parse game_date with pd.to_datetime and sort chronologically.
# game_id is the second sort key, so games on the same date always come out in the same order.
clean_df["game_date"]=pd.to_datetime(clean_df["game_date"])
clean_df=clean_df.sort_values(["game_date", "game_id"]).reset_index(drop=True)

# Checks from the plan's "Done when": unique ids, valid teams and dates,
# no unfinished games, valid scores and a nonzero margin.
assert clean_df["game_id"].is_unique
assert clean_df.isna().sum().sum()==0
assert (clean_df["status"]=="Final").all()
assert (clean_df["home_team_id"]!=clean_df["away_team_id"]).all()
assert (clean_df["home_score"]>0).all() and (clean_df["away_score"]>0).all()
assert (clean_df["home_score"]!=clean_df["away_score"]).all()   # no ties
print(clean_df.shape)
print(clean_df.head())

# [ ] Save to data/processed/games_clean.csv.
clean_file=Path("data/processed/games_clean.csv")
clean_file.parent.mkdir(parents=True, exist_ok=True)
clean_df.to_csv(clean_file, index=False)
# [ ] Season summary: per season, game count, first/last date, missing values,
#     and exclusions (playoffs, play-ins, Cup Finals, the tie). Explain 2019 (1,059
#     games, COVID) and 2020 (1,080, 72-game season) instead of "fixing" them.
# [ ] Document the inclusion rule in the README: what counts as a regular-season
#     game, and how play-ins and Cup Finals are identified.


