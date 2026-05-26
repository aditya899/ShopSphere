"""
In-memory response cache with TTL support.
Avoids redundant LLM calls for identical queries.
"""

import hashlib
import time
from typing import Optional
from dataclasses import dataclass


@dataclass
class CacheEntry:
    value: str
    expires_at: float


class QueryCache:
    def __init__(self, default_ttl: int = 3600):
        self._store: dict[str, CacheEntry] = {}
        self._default_ttl = default_ttl

    @staticmethod
    def _key(query: str, agent_type: str) -> str:
        raw = f"{query.strip().lower()}:{agent_type}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def get(self, query: str, agent_type: str) -> Optional[str]:
        key = self._key(query, agent_type)
        entry = self._store.get(key)
        if entry is None:
            return None
        if time.time() > entry.expires_at:
            del self._store[key]
            return None
        return entry.value

    def set(self, query: str, agent_type: str, response: str, ttl: Optional[int] = None):
        key = self._key(query, agent_type)
        self._store[key] = CacheEntry(
            value=response,
            expires_at=time.time() + (ttl or self._default_ttl),
        )

    def invalidate(self, query: str, agent_type: str):
        key = self._key(query, agent_type)
        self._store.pop(key, None)

    def clear(self):
        self._store.clear()

    @property
    def size(self) -> int:
        return len(self._store)
