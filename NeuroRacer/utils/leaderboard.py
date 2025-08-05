import json
import os

FILE = "leaderboard.json"

def load_leaderboard():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return []

def save_score(name, score):
    data = load_leaderboard()
    data.append({"name": name, "score": score})
    data.sort(key=lambda x: x["score"], reverse=True)
    with open(FILE, "w") as f:
        json.dump(data, f)
