import time
from collections import defaultdict
from threading import Lock
from typing import Any


class TTLCache:
    """Simple in-process TTL cache for frequently-read data."""

    def __init__(self, ttl_seconds: float = 30):
        self._ttl = ttl_seconds
        self._store: dict[str, tuple[float, Any]] = {}
        self._lock = Lock()

    def get(self, key: str) -> Any | None:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            expires, value = entry
            if time.time() > expires:
                del self._store[key]
                return None
            return value

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._store[key] = (time.time() + self._ttl, value)

    def delete(self, key: str) -> None:
        with self._lock:
            self._store.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


# Shared cache instances
dashboard_cache = TTLCache(ttl_seconds=15)
