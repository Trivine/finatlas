"""
LLM response cache to speed up repeated queries
"""
import hashlib
import json
import time
from typing import Optional, Dict, Any
from threading import Lock


class LLMCache:
    """Cache for LLM responses to avoid redundant API calls"""
    
    def __init__(self, ttl_seconds: int = 3600, max_size: int = 1000):
        """
        Initialize LLM cache
        
        Args:
            ttl_seconds: Time to live for cache entries in seconds
            max_size: Maximum number of cache entries
        """
        self.cache: Dict[str, tuple] = {}
        self.ttl = ttl_seconds
        self.max_size = max_size
        self.lock = Lock()
        self.access_times: Dict[str, float] = {}
    
    def _generate_key(self, prompt: str, system_prompt: Optional[str] = None, model: str = "") -> str:
        """Generate cache key from prompt and context"""
        key_string = f"{model}:{system_prompt or ''}:{prompt}"
        return hashlib.sha256(key_string.encode()).hexdigest()
    
    def get(self, prompt: str, system_prompt: Optional[str] = None, model: str = "") -> Optional[str]:
        """Get cached response if available and valid"""
        key = self._generate_key(prompt, system_prompt, model)
        
        with self.lock:
            if key in self.cache:
                response, timestamp = self.cache[key]
                if time.time() - timestamp < self.ttl:
                    self.access_times[key] = time.time()
                    return response
                else:
                    # Expired, remove it
                    del self.cache[key]
                    if key in self.access_times:
                        del self.access_times[key]
            return None
    
    def set(self, prompt: str, response: str, system_prompt: Optional[str] = None, model: str = ""):
        """Cache a response"""
        key = self._generate_key(prompt, system_prompt, model)
        
        with self.lock:
            # Evict oldest entry if cache is full
            if len(self.cache) >= self.max_size and key not in self.cache:
                # Remove least recently used entry
                if self.access_times:
                    lru_key = min(self.access_times.items(), key=lambda x: x[1])[0]
                    if lru_key in self.cache:
                        del self.cache[lru_key]
                    if lru_key in self.access_times:
                        del self.access_times[lru_key]
            
            self.cache[key] = (response, time.time())
            self.access_times[key] = time.time()
    
    def clear(self):
        """Clear all cache entries"""
        with self.lock:
            self.cache.clear()
            self.access_times.clear()
    
    def stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with self.lock:
            return {
                "size": len(self.cache),
                "max_size": self.max_size,
                "ttl_seconds": self.ttl
            }

