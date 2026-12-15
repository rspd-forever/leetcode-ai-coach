import json
from pathlib import Path

DATA = Path(__file__).parent / "data"
CATALOG = {p["id"]: p for p in json.loads((DATA / "catalog.json").read_text("utf-8"))}
TOPICS = tuple(dict.fromkeys(p["topic"] for p in CATALOG.values()))


def url(problem):
    return f"https://leetcode.com/problems/{problem['slug']}/description/"
