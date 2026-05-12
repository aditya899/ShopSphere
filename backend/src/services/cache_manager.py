# backend/src/services/cache_manager.py (new file)
from functools import lru_cache
import hashlib

class QueryCache:
    @staticmethod
    def get_cache_key(query: str, agent_type: str) -> str:
        return hashlib.md5(f"{query}:{agent_type}".encode()).hexdigest()
    
    def get(self, key: str):
        # Check cache before hitting LLM
        pass
    
    def set(self, key: str, response: str, ttl: int = 3600):
        # Cache responses for 1 hour
        pass