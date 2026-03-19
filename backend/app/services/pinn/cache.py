import json
import hashlib
import os
from pathlib import Path
from datetime import datetime

CACHE_DIR = Path(__file__).parent.parent.parent.parent.parent / "data" / "pinn_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def make_cache_key(problem_type: str, params: dict) -> str:
    """Generate unique cache key from problem type + parameters."""
    key_str = f"{problem_type}_{json.dumps(params, sort_keys=True)}"
    return hashlib.md5(key_str.encode()).hexdigest()


def get_cached_result(problem_type: str, params: dict):
    """Return cached result if exists, else None."""
    key      = make_cache_key(problem_type, params)
    filepath = CACHE_DIR / f"{key}.json"

    if filepath.exists():
        with open(filepath, "r") as f:
            data = json.load(f)
        print(f"✅ Cache hit for {problem_type}")
        data["cached"] = True
        return data
    return None


def save_to_cache(problem_type: str, params: dict, result: dict):
    """Save result to cache."""
    key      = make_cache_key(problem_type, params)
    filepath = CACHE_DIR / f"{key}.json"

    result["cached"]    = False
    result["cached_at"] = datetime.utcnow().isoformat()

    with open(filepath, "w") as f:
        json.dump(result, f)
    print(f"✅ Cached result for {problem_type}")


def clear_cache():
    """Clear all cached results."""
    count = 0
    for f in CACHE_DIR.glob("*.json"):
        f.unlink()
        count += 1
    return count