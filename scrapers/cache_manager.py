"""
IDX-Ray — Cache Manager
File-based caching to avoid overloading data sources.
"""
import os
import pickle
import time
import hashlib
from pathlib import Path

CACHE_DIR = Path(__file__).parent.parent / "data" / "cache"


def _ensure_dir():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _cache_path(key: str) -> Path:
    safe_key = hashlib.md5(key.encode()).hexdigest()
    return CACHE_DIR / f"{safe_key}.pkl"


def get_cache(key: str, ttl_hours: float = 24):
    """Get cached data if it exists and is not expired."""
    _ensure_dir()
    path = _cache_path(key)
    if not path.exists():
        return None
    try:
        with open(path, "rb") as f:
            data = pickle.load(f)
        if time.time() - data.get("timestamp", 0) > ttl_hours * 3600:
            return None  # expired
        return data.get("value")
    except Exception:
        return None


def set_cache(key: str, value):
    """Store value in cache."""
    _ensure_dir()
    path = _cache_path(key)
    try:
        with open(path, "wb") as f:
            pickle.dump({"timestamp": time.time(), "value": value}, f)
    except Exception:
        pass


def clear_cache():
    """Clear all cache files."""
    _ensure_dir()
    count = 0
    for f in CACHE_DIR.glob("*.pkl"):
        try:
            f.unlink()
            count += 1
        except Exception:
            pass
    return count


def cache_stats():
    """Return cache statistics."""
    _ensure_dir()
    files = list(CACHE_DIR.glob("*.pkl"))
    total_size = sum(f.stat().st_size for f in files)
    return {
        "files": len(files),
        "size_mb": round(total_size / 1024 / 1024, 2),
    }
