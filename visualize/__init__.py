import json
import os


DATA_DIR = "output/data"
CHARTS_DIR = "output/charts"


def load_json(filename: str) -> list:
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)
