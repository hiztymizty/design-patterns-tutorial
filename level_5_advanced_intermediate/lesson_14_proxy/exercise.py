"""
Lesson 14: Proxy Pattern — Mini-Project Exercise
=================================================

MINI-PROJECT: Cached Web Service Proxy Chain
---------------------------------------------

You are building the networking layer for a web application. Making real HTTP
requests is slow (several seconds per call). You need to:

  1. Cache responses so repeated requests to the same URL are instant.
  2. Enforce access control so certain URLs are restricted by user role.
  3. Log every request for debugging and auditing.

You will build a CHAIN of proxies that all share the same WebService interface:

  AccessControlProxy --> CachingProxy --> RealWebService

Each proxy implements WebService so the chain is transparent to callers.

---------------------------------------------------------------------------
REQUIREMENTS
---------------------------------------------------------------------------

WebService (ABC interface):
  - fetch(url: str) -> str    : returns the "page content" for the URL

RealWebService (implements WebService):
  - fetch(url, str) -> str    : simulate a slow request with time.sleep(1)
    Returns a string like: "Content of <url> [fetched at <timestamp>]"

CachingProxy (implements WebService):
  - wraps another WebService
  - constructor takes: service, ttl_seconds (default 30)
  - On fetch(url):
      * If cached and not expired: return cached result (print a cache HIT message)
      * Otherwise: call the inner service, store result with a timestamp,
        return the result (print a cache MISS message)
  - add get_cache_stats() -> dict returning {"hits": N, "misses": N, "cached_urls": N}
  - add clear_cache() to wipe all stored entries

LoggingProxy (implements WebService):
  - wraps another WebService
  - On fetch(url): log the request with a timestamp, forward to inner service,
    log the response length, then return the response
  - Keep a self.request_log list of dicts:
    {"url": ..., "timestamp": ..., "response_length": ..., "cache_hit": bool}
    Hint: to detect cache hits, check if the response time was very short
          (under 0.05 seconds means it was cached)
  - add print_log() to display the full request history

AccessControlProxy (implements WebService):
  - wraps another WebService
  - constructor takes: service, user_role (str), permissions (dict)
  - permissions dict maps role names to lists of allowed URL prefixes:
      {
          "admin":  ["http://", "https://"],       # anything
          "user":   ["https://api.example.com"],   # only this API
          "guest":  [],                             # nothing
      }
  - On fetch(url):
      * If the user's role permits the URL prefix: forward to inner service
      * Otherwise: raise PermissionError with a descriptive message

---------------------------------------------------------------------------
PROXY CHAIN SETUP
---------------------------------------------------------------------------

Build the chain in this order:

    real    = RealWebService()
    caching = CachingProxy(real, ttl_seconds=5)
    logging = LoggingProxy(caching)
    access  = AccessControlProxy(logging, user_role="user", permissions=PERMISSIONS)

Then call: access.fetch(url)

---------------------------------------------------------------------------
TIPS
---------------------------------------------------------------------------
- Use time.time() for timestamps and TTL checking.
- Use datetime.datetime.now().strftime(...) for human-readable log entries.
- time.sleep(1) in RealWebService.fetch() simulates a slow network call.
- The chain means: access checks permission -> logging logs the call ->
  caching checks cache -> real service fetches if needed.
- The LoggingProxy sits between access control and caching, so it logs
  EVERY permitted request (whether it hits cache or not).

---------------------------------------------------------------------------
TESTS
---------------------------------------------------------------------------
Run this file directly. The test block exercises the full proxy chain.
"""

import time
import datetime
from abc import ABC, abstractmethod
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Permissions configuration (provided — do not change)
# ---------------------------------------------------------------------------

PERMISSIONS: Dict[str, List[str]] = {
    "admin": ["http://", "https://"],
    "user":  ["https://api.example.com", "https://public.example.com"],
    "guest": [],
}


# ---------------------------------------------------------------------------
# Shared Interface
# ---------------------------------------------------------------------------

class WebService(ABC):

    @abstractmethod
    def fetch(self, url: str) -> str:
        pass


# ---------------------------------------------------------------------------
# RealWebService — fill this in
# ---------------------------------------------------------------------------

class RealWebService(WebService):

    def fetch(self, url: str) -> str:
        # TODO:
        #   1. print "  [RealWebService] Fetching <url>..."
        #   2. time.sleep(1) to simulate network latency
        #   3. return f"Content of {url} [fetched at {timestamp}]"
        pass


# ---------------------------------------------------------------------------
# CachingProxy — fill this in
# ---------------------------------------------------------------------------

class CachingProxy(WebService):

    def __init__(self, service: WebService, ttl_seconds: int = 30) -> None:
        self._service      = service
        self._ttl          = ttl_seconds
        self._cache: Dict[str, Dict] = {}   # url -> {"response": str, "stored_at": float}
        self._hits   = 0
        self._misses = 0

    def fetch(self, url: str) -> str:
        # TODO:
        #   1. Check if url is in self._cache AND not expired
        #      (time.time() - stored_at < self._ttl)
        #   2. If hit: increment self._hits, print hit message, return cached response
        #   3. If miss: increment self._misses, call self._service.fetch(url),
        #      store result in cache with current timestamp, return response
        pass

    def get_cache_stats(self) -> dict:
        # TODO: return dict with hits, misses, cached_urls count
        pass

    def clear_cache(self) -> None:
        # TODO: clear self._cache, reset counters
        pass


# ---------------------------------------------------------------------------
# LoggingProxy — fill this in
# ---------------------------------------------------------------------------

class LoggingProxy(WebService):

    def __init__(self, service: WebService) -> None:
        self._service = service
        self.request_log: List[Dict] = []

    def fetch(self, url: str) -> str:
        # TODO:
        #   1. Record start time with time.time()
        #   2. Print "[LoggingProxy] --> GET <url>"
        #   3. Call self._service.fetch(url) and capture the response
        #   4. Record elapsed time
        #   5. Determine if it was a cache hit (elapsed < 0.05 seconds)
        #   6. Append a log entry dict to self.request_log
        #   7. Print "[LoggingProxy] <-- <len(response)> bytes in <elapsed:.3f>s
        #      (CACHED)" or "(LIVE)"
        #   8. Return the response
        pass

    def print_log(self) -> None:
        # TODO: print all entries in self.request_log in a formatted table
        pass


# ---------------------------------------------------------------------------
# AccessControlProxy — fill this in
# ---------------------------------------------------------------------------

class AccessControlProxy(WebService):

    def __init__(
        self,
        service: WebService,
        user_role: str,
        permissions: Dict[str, List[str]]
    ) -> None:
        self._service     = service
        self._user_role   = user_role
        self._permissions = permissions

    def _is_allowed(self, url: str) -> bool:
        # TODO: check if any of the allowed prefixes for self._user_role
        # is a prefix of url. Return True if allowed, False otherwise.
        pass

    def fetch(self, url: str) -> str:
        # TODO:
        #   1. Check permission with self._is_allowed(url)
        #   2. If allowed: print "[AccessControlProxy] Permitted: <url>" and forward
        #   3. If denied: raise PermissionError(f"Role '<role>' cannot access '<url>'")
        pass


# ---------------------------------------------------------------------------
# Helper to build the full proxy chain
# ---------------------------------------------------------------------------

def build_proxy_chain(user_role: str, ttl_seconds: int = 5) -> tuple:
    """
    Returns (access_proxy, caching_proxy, logging_proxy) for inspection.
    Chain: access -> logging -> caching -> real
    """
    # TODO: build and return the chain
    pass


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    print("=" * 65)
    print("  CACHED WEB SERVICE PROXY CHAIN — Mini-Project Tests")
    print("=" * 65)

    # --- Test 1: Basic fetch through the chain ---
    print("\n[Test 1] First fetch — should be a LIVE (slow) request")
    access, caching, logging_proxy = build_proxy_chain(user_role="user", ttl_seconds=5)
    url1 = "https://api.example.com/data"
    result1 = access.fetch(url1)
    print(f"  Result: {result1[:60]}...")

    # --- Test 2: Cached fetch ---
    print("\n[Test 2] Second fetch of same URL — should be CACHED (instant)")
    result2 = access.fetch(url1)
    print(f"  Result: {result2[:60]}...")
    assert "fetched at" in result2, "Should return the cached response"

    # --- Test 3: Cache stats ---
    print("\n[Test 3] Cache statistics")
    stats = caching.get_cache_stats()
    print(f"  Stats: {stats}")
    assert stats["hits"] >= 1,   "Should have at least 1 cache hit"
    assert stats["misses"] >= 1, "Should have at least 1 cache miss"

    # --- Test 4: TTL expiry ---
    print("\n[Test 4] Wait for TTL expiry (6 seconds), then re-fetch")
    print("  Waiting 6 seconds for TTL to expire...")
    time.sleep(6)
    result3 = access.fetch(url1)
    print(f"  Result after expiry: {result3[:60]}...")
    # The miss count should have increased (cache expired, re-fetched)
    stats2 = caching.get_cache_stats()
    print(f"  Updated stats: {stats2}")
    assert stats2["misses"] >= 2, "Should have a new miss after TTL expired"

    # --- Test 5: Access control — denied URL ---
    print("\n[Test 5] User role 'user' tries to access a restricted URL")
    restricted_url = "https://admin.example.com/secret"
    try:
        access.fetch(restricted_url)
        print("  ERROR: Should have raised PermissionError!")
    except PermissionError as e:
        print(f"  Correctly denied: {e}")

    # --- Test 6: Admin role has full access ---
    print("\n[Test 6] Admin role fetches a restricted URL (should succeed)")
    admin_access, _, _ = build_proxy_chain(user_role="admin", ttl_seconds=5)
    result4 = admin_access.fetch("https://admin.example.com/secret")
    print(f"  Admin result: {result4[:60]}...")

    # --- Test 7: Guest role has no access ---
    print("\n[Test 7] Guest role is denied everything")
    guest_access, _, _ = build_proxy_chain(user_role="guest", ttl_seconds=5)
    try:
        guest_access.fetch("https://public.example.com/news")
        print("  ERROR: Should have raised PermissionError!")
    except PermissionError as e:
        print(f"  Correctly denied: {e}")

    # --- Test 8: Multiple URLs, log review ---
    print("\n[Test 8] Fetch multiple URLs and review the full log")
    multi_access, multi_caching, multi_logging = build_proxy_chain(
        user_role="user", ttl_seconds=10
    )
    urls = [
        "https://api.example.com/users",
        "https://api.example.com/products",
        "https://public.example.com/news",
        "https://api.example.com/users",   # repeat — should be cached
        "https://api.example.com/products",  # repeat — should be cached
    ]
    for url in urls:
        multi_access.fetch(url)

    print("\n  --- Request Log ---")
    multi_logging.print_log()

    print("\n  --- Final Cache Stats ---")
    print(f"  {multi_caching.get_cache_stats()}")

    # --- Test 9: Clear cache ---
    print("\n[Test 9] Clear cache and verify next fetch is a miss")
    multi_caching.clear_cache()
    stats_after_clear = multi_caching.get_cache_stats()
    print(f"  Stats after clear: {stats_after_clear}")
    assert stats_after_clear["cached_urls"] == 0, "Cache should be empty"
    multi_access.fetch("https://api.example.com/users")  # should miss again
    print(f"  Stats after re-fetch: {multi_caching.get_cache_stats()}")

    print("\n" + "=" * 65)
    print("  All tests complete. Review the output above.")
    print("=" * 65)
