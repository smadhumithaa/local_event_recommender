import time
from typing import Dict, Tuple, Any

class RequestCache:
    """
    Simple in-memory cache with TTL and user-session invalidation support.
    """
    def __init__(self, ttl_seconds=300):
        self._cache: Dict[str, Tuple[Any, float]] = {}
        self._ttl = ttl_seconds
    
    def get(self, key: str) -> Any:
        if key in self._cache:
            data, timestamp = self._cache[key]
            if time.time() - timestamp < self._ttl:
                print(f"[CACHE] Hit for key: {key}")
                return data
            else:
                del self._cache[key]
        return None
    
    def set(self, key: str, value: Any):
        self._cache[key] = (value, time.time())
        # Cleanup old keys if cache gets too big (simple guard)
        if len(self._cache) > 2000:
            self._cleanup()
            
    def invalidate_city(self, city: str):
        """Invalidate all keys containing this city (user agnostic or specific)"""
        # Matches keys like "{user_id}_events_{city}..."
        keys_to_del = [k for k in self._cache if f"_{city}_" in k]
        for k in keys_to_del:
            del self._cache[k]
        print(f"[CACHE] Invalidated {len(keys_to_del)} keys for city: {city}")

    def invalidate_user(self, user_id: str):
        """Invalidate all keys for a specific user"""
        prefix = f"{user_id}_"
        keys_to_del = [k for k in self._cache if k.startswith(prefix)]
        for k in keys_to_del:
            del self._cache[k]
        print(f"[CACHE] Invalidated {len(keys_to_del)} keys for user: {user_id}")
            
    def _cleanup(self):
        now = time.time()
        keys_to_del = [k for k, v in self._cache.items() if now - v[1] > self._ttl]
        for k in keys_to_del:
            del self._cache[k]

# Global cache instance
request_cache = RequestCache(ttl_seconds=300)

class SessionCache:
    """
    Tracks session state, specifically which cities have been fetched fresh 
    for a given user in the current session.
    """
    def __init__(self):
        # Maps user_id -> set of "city:scope" strings
        self._fetched_scopes: Dict[str, set] = {}
        
    def has_fetched_scope(self, user_id: str, city: str, scope: str = "base") -> bool:
        if not user_id or not city:
            return False
        user_scopes = self._fetched_scopes.get(user_id, set())
        key = f"{city.lower()}:{scope}"
        return key in user_scopes
        
    def mark_scope_fetched(self, user_id: str, city: str, scope: str = "base"):
        if not user_id or not city:
            return
        if user_id not in self._fetched_scopes:
            self._fetched_scopes[user_id] = set()
        key = f"{city.lower()}:{scope}"
        self._fetched_scopes[user_id].add(key)
        print(f"[SESSION] Marked '{key}' as fetched for user {user_id}")
        
    def clear_session(self, user_id: str):
        if user_id in self._fetched_scopes:
            del self._fetched_scopes[user_id]
            print(f"[SESSION] Cleared session cache for user {user_id}")

session_cache = SessionCache()
