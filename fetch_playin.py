# fetch_playin.py
# Downloads every play-in game for seasons 2018–2025 in one request and saves
# it as a snapshot. prepare_games.py uses these game IDs to label play-ins.

import os
import requests
import json
from dotenv import load_dotenv
import time
import pandas as pd
from datetime import datetime,timezone
from pathlib import Path

load_dotenv(override=True)

api_key=os.getenv("BALLDONTLIE_API_KEY")

if not api_key:
    raise ValueError("Missing BALLDONTLIE_API_KEY in .env")


end_point="https://api.balldontlie.io/v1/games"
query_params={"seasons[]": list(range(2018, 2026)), "season_type":"playin", "per_page":100,"cursor":None}
    
output_folder=Path("data/raw/playins")
output_folder.mkdir(parents=True, exist_ok=True) 
output_file=output_folder/"playin_games.json"

# Caching: reuse the saved snapshot if it exists; otherwise download it.
if output_file.exists():
    with output_file.open(encoding="utf-8") as file:
        snapshot=json.load(file)   # json.load parses the file into a Python dict

    print(f"Play-ins loaded from cache")


else:
    max_tries=3
    for attempt in range(1, max_tries+1): 
        try:
            response=requests.get(
                end_point,
                params=query_params,   # requests encodes the dict into the URL and skips None values (e.g. ...games?seasons%5B%5D=2024&per_page=5)
                headers={"Authorization":api_key},
                timeout=30
            )
            status=response.status_code

            


        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as error:
            print(f"Network problem: {error}")
            time.sleep(30)
            continue
        
        if status == 200:
            break     
        elif status in (429,500,502,503,504):
            print(f"Got {status}, retry {attempt} of {max_tries} in {attempt*20} seconds")
            time.sleep(attempt * 20)   
            
        else:
            response.raise_for_status()
    else:
        raise RuntimeError("Never got response")   

    payload=response.json()  # parse the JSON response into a Python object

    # A next_cursor means the results did not fit on one page.
    next_cursor= payload["meta"].get("next_cursor")
    if next_cursor: print("WARNING: There are more games left than is being shown on this page!!")
    snapshot={
        "retrieved_at":datetime.now(timezone.utc).isoformat(),
        "endpoint":end_point,
        "query_params":query_params,
        "response":payload
    }

    with output_file.open("w",encoding="utf-8") as file:
        json.dump(snapshot,file,indent=2)  # json.dump writes the Python object to the file as JSON


        print(f"Play-ins downloaded")

# Findings after inspection:
# - Result: 37 play-in games (2019: 1; 2020–2025: 6 per season).
# - The API's postseason flag for play-ins changes partway through the data,
#   and is even mixed within the 2020 season.
# - So neither a date range nor the postseason flag can identify play-ins.
#   The play-in game IDs are the only reliable label.
