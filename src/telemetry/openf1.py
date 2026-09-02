import gzip
import hashlib
import json
from pathlib import Path

import pandas as pd
import requests

BASE_URL = "https://api.openf1.org/v1"
ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
# small gzipped sample (monza 2024 quali) that lives in git, so the app works offline
DEMO_DIR = ROOT / "data" / "demo"


def cache_name(endpoint: str, **params) -> str:
    key = endpoint + json.dumps(params, sort_keys=True)
    return f"{endpoint}_{hashlib.md5(key.encode()).hexdigest()[:12]}"


def get(endpoint: str, use_cache: bool = True, **params) -> pd.DataFrame:
    """Call an OpenF1 endpoint, keep the raw json on disk so we only hit the api once."""
    name = cache_name(endpoint, **params)
    path = RAW_DIR / f"{name}.json"
    demo_path = DEMO_DIR / f"{name}.json.gz"

    if use_cache and path.exists():
        return pd.DataFrame(json.loads(path.read_text()))
    if use_cache and demo_path.exists():
        return pd.DataFrame(json.loads(gzip.decompress(demo_path.read_bytes())))

    response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=60)
    if response.status_code != 200:
        raise RuntimeError(f"{response.status_code}: {response.text}")

    data = response.json()
    if use_cache:
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
    return pd.DataFrame(data)
