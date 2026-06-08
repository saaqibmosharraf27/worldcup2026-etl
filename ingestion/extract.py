import os
import json
import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FOOTBALL_API_KEY")
BASE_URL = "https://api.football-data.org/v4"
RAW_DIR = "data/raw"
COMPETITION = "WC"


def fetch(endpoint):
    """Call the API for one endpoint and return the data as a Python dictionary."""
    headers = {"X-Auth-Token": API_KEY}
    response = requests.get(f"{BASE_URL}/{endpoint}", headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def land_raw(name, payload):
    """Save the data to a dated folder so re-runs are safe and organized."""
    today = datetime.date.today().isoformat()
    folder = os.path.join(RAW_DIR, name, f"ingest_date={today}")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{name}.json")
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"Saved {name} -> {path}")


def run_extract():
    land_raw("matches", fetch(f"competitions/{COMPETITION}/matches"))
    land_raw("standings", fetch(f"competitions/{COMPETITION}/standings"))
    land_raw("teams", fetch(f"competitions/{COMPETITION}/teams"))


if __name__ == "__main__":
    run_extract()