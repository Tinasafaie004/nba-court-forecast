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
# Planned values: "regular", "playoff", "playin", and the NBA Cup final.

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
print(df["game_type"].value_counts())

# TODO: games per team per season



