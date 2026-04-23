import hashlib
import json
from pathlib import Path

import pandas as pd
import requests

BASE_URL = "https://api.openf1.org/v1"
# Repo root, so the cache path works no matter where the code runs from
RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"


def get(endpoint: str, **params) -> pd.DataFrame:
    """GET from OpenF1 with a local JSON cache."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    key = endpoint + json.dumps(params, sort_keys=True)
    path = RAW_DIR / f"{endpoint}_{hashlib.md5(key.encode()).hexdigest()[:12]}.json"

    if path.exists():
        return pd.DataFrame(json.loads(path.read_text()))

    response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=60)
    if response.status_code != 200:
        raise RuntimeError(f"{response.status_code}: {response.text}")

    data = response.json()
    path.write_text(json.dumps(data))
    return pd.DataFrame(data)
