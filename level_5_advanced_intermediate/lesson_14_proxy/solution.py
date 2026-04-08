"""
============================================================
SOLUTION: CachedWebService — Proxy Chain
============================================================

WHAT THIS FILE DEMONSTRATES:
  Three proxies CHAINED together, each adding a different layer of control.

  PROXY CHAIN:
    AccessControlProxy → LoggingProxy → CachingProxy → RealWebService
          ↑                   ↑               ↑               ↑
    checks role          records request   checks cache    does actual
    (Protection)         (Logging)         (Caching/Lazy)  network fetch

  When you call access.fetch(url):
    1. AccessControlProxy: "Is this user allowed to access this URL?" If yes → pass through.
    2. LoggingProxy: "Record this request." → pass through.
    3. CachingProxy: "Is this URL in our cache and still fresh?" → either return cached
       response (fast) OR pass through to the real service (slow).
    4. RealWebService: Actually perform the network request (slow, 1 second).

  From the CLIENT'S perspective: they just call access.fetch(url).
  They don't know about the chain at all. Every proxy in the chain
  implements the same WebService interface.

COMPARISON TO IMAGE GALLERY PROXIES:
  Image Proxy Example         →  Web Service Proxy Example
  Image interface             →  WebService interface (fetch() method)
  RealImage                   →  RealWebService (slow/expensive operation)
  VirtualProxyImage           →  CachingProxy (avoid repeat work)
  ProtectionProxy             →  AccessControlProxy (role-based URL access)
  (no logging in image demo)  →  LoggingProxy (audit trail for every request)

NEW CONCEPTS in this solution:
  - TTL (Time To Live): cached responses expire after N seconds
  - Proxy chaining: proxies that wrap other proxies
  - Raising exceptions: AccessControlProxy raises PermissionError on denial
  - time module: measuring real elapsed time
  - Dict with nested values: cache stores {url: {response, stored_at}}
============================================================
"""

# time gives us time.time() (current timestamp) and time.sleep() (wait)
import time
# datetime gives us human-readable timestamps like "14:32:05"
import datetime
from abc import ABC, abstractmethod
# Dict and List are type hint helpers for dictionaries and lists
# Optional means "this value might be None"
from typing import Dict, List, Optional


# ===========================================================================
# PERMISSIONS CONFIGURATION — defines what each role can access
# ===========================================================================

# This is a MODULE-LEVEL constant (defined outside any class).
# The keys are role names; the values are lists of allowed URL prefixes.
# A user with role "user" can only access URLs starting with these prefixes.
PERMISSIONS: Dict[str, List[str]] = {
    "admin": ["http://", "https://"],                      # admins access everything
    "user":  ["https://api.example.com", "https://public.example.com"],  # restricted
    "guest": [],                                            # guests access nothing
}


# ===========================================================================
# SHARED INTERFACE
# ===========================================================================

class WebService(ABC):
    """
    The SUBJECT INTERFACE — every proxy and the real service implement this.

    Just like Image in the gallery example, WebService is the contract
    that guarantees all proxies can stand in for the real service.
    The client code only uses 'WebService' references, never concrete types.
    """

    @abstractmethod
    def fetch(self, url: str) -> str:
        """
        Fetch the content at the given URL and return it as a string.
        May be a live network request (slow) or a cached response (fast).
        """
        pass


# ===========================================================================
# REAL WEB SERVICE — the expensive "real thing" behind the proxies
# ===========================================================================

class RealWebService(WebService):
    """
    The REAL SUBJECT — performs an actual (simulated) network request.

    This is expensive: 1 second of latency per call (simulated with sleep).
    In a real app, this would be an HTTP request that might take 1-10 seconds
    and consume network bandwidth.

    All three proxies exist specifically to avoid calling this unnecessarily.
    """

    def fetch(self, url: str) -> str:
        """
        Simulate a slow network fetch.

        time.sleep(1) pauses execution for 1 second — simulating network latency.
        datetime.datetime.now().strftime("%H:%M:%S") gives a formatted timestamp.
        """
        print(f"  [RealWebService] Fetching {url} ...")
        time.sleep(1)  # simulate network latency — this is why we want to cache!
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        return f"Content of {url} [fetched at {timestamp}]"


# ===========================================================================
# PROXY 1: CachingProxy — avoids repeat expensive fetches
# ===========================================================================

class CachingProxy(WebService):
    """
    PROXY TYPE: Caching Proxy (Virtual/Lazy Proxy for web responses).

    Stores responses in memory so repeated fetches of the same URL
    return immediately from cache instead of hitting the real service.

    KEY FEATURE — TTL (Time To Live):
    Each cached entry has a timestamp. If the entry is older than
    'ttl_seconds', it is considered "expired" and the real service is
    called again for a fresh response.

    This is similar to how web browsers cache pages: they remember pages
    you visited, but expire the cache so you eventually get fresh content.

    Cache data structure:
        self._cache = {
            "https://example.com": {
                "response": "Content of ...",
                "stored_at": 1712345678.9  # Unix timestamp (seconds since 1970)
            },
            ...
        }
    """

    def __init__(self, service: WebService, ttl_seconds: int = 30) -> None:
        # The "real" service to delegate to on cache misses.
        self._service      = service
        # How long (in seconds) a cached entry stays valid.
        self._ttl          = ttl_seconds
        # The cache dictionary: URL → {response, stored_at}
        self._cache: Dict[str, Dict] = {}
        # Track hit/miss statistics for monitoring.
        self._hits   = 0
        self._misses = 0

    def _is_expired(self, stored_at: float) -> bool:
        """
        Check if a cached entry has exceeded its TTL.

        time.time() returns the current time as a float (seconds since 1970).
        Subtracting stored_at gives the age of the entry in seconds.
        If age >= TTL, the entry is expired.

        Example: TTL = 30, stored_at = 100, current time = 125
        Age = 125 - 100 = 25 seconds → NOT expired (25 < 30).
        Age = 125 - 100 = 125 - 94 = 31 → expired (31 >= 30).
        """
        return (time.time() - stored_at) >= self._ttl

    def fetch(self, url: str) -> str:
        """
        Return cached response if valid, otherwise fetch from real service.

        CACHE HIT: response is in cache AND not expired → return immediately.
        CACHE MISS: URL not in cache → fetch from real service, store result.
        CACHE EXPIRED: URL in cache but too old → fetch fresh, update cache.
        """
        entry = self._cache.get(url)  # None if url not in cache

        # Check if we have a valid (non-expired) cached entry.
        if entry and not self._is_expired(entry["stored_at"]):
            self._hits += 1
            # Calculate how old this cached entry is.
            age = time.time() - entry["stored_at"]
            print(f"  [CachingProxy] CACHE HIT  — {url} (age: {age:.1f}s)")
            return entry["response"]  # return cached response immediately (fast!)

        # Cache miss or expired — need to go to the real service.
        self._misses += 1
        reason = "EXPIRED" if entry else "MISS"
        print(f"  [CachingProxy] CACHE {reason} — {url}")
        # Delegate to the next layer (the real service or another proxy).
        response = self._service.fetch(url)
        # Store the fresh response in the cache for future calls.
        self._cache[url] = {
            "response":  response,
            "stored_at": time.time()  # record when this was cached
        }
        return response

    def get_cache_stats(self) -> dict:
        """Return a summary of cache performance."""
        return {
            "hits":        self._hits,
            "misses":      self._misses,
            "cached_urls": len(self._cache),
        }

    def clear_cache(self) -> None:
        """Clear all cached entries and reset statistics."""
        self._cache.clear()
        self._hits   = 0
        self._misses = 0
        print("  [CachingProxy] Cache cleared.")


# ===========================================================================
# PROXY 2: LoggingProxy — transparent audit logging
# ===========================================================================

class LoggingProxy(WebService):
    """
    PROXY TYPE: Logging Proxy.

    Records every request and response for auditing, debugging, or analytics.
    This proxy is "transparent" — it passes every request through to the
    next proxy without blocking anything.

    It wraps the call in timing code to measure response time, and uses
    that timing to guess whether the response was cached or live.

    TRANSPARENCY is a key property: the logging proxy doesn't change
    WHAT happens (it always passes through), it just RECORDS what happens.
    """

    def __init__(self, service: WebService) -> None:
        # The next service in the chain (could be CachingProxy or RealWebService)
        self._service    = service
        # The access log — a list of dictionaries, one per request.
        self.request_log: List[Dict] = []

    def fetch(self, url: str) -> str:
        """
        Pass the request through, but log the details before and after.

        BEFORE: record start time, print request.
        CALL: delegate to next proxy/service.
        AFTER: measure elapsed time, determine if it was cached, log everything.
        """
        timestamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
        # [:-3] trims the last 3 chars of microseconds for cleaner display
        # "14:32:05.123456" → "14:32:05.123"
        print(f"  [LoggingProxy]  --> GET {url}")

        start    = time.time()      # record start time in seconds
        response = self._service.fetch(url)  # PASS THROUGH to next in chain
        elapsed  = time.time() - start  # how long did it take?

        # Heuristic: if response came back in under 50ms, it was cached.
        # Real fetches take ~1000ms. Cached responses take ~1ms.
        # 50ms threshold gives us a reliable way to distinguish them.
        from_cache = elapsed < 0.05

        # Store the log entry as a dictionary.
        self.request_log.append({
            "url":             url,
            "timestamp":       timestamp,
            "response_length": len(response),
            "elapsed_ms":      round(elapsed * 1000, 1),  # convert to milliseconds
            "cache_hit":       from_cache,
        })

        source = "CACHED" if from_cache else "LIVE"
        print(
            f"  [LoggingProxy]  <-- {len(response)} bytes "
            f"in {elapsed:.3f}s ({source})"
        )
        return response

    def print_log(self) -> None:
        """Print a formatted table of all logged requests."""
        if not self.request_log:
            print("  (log is empty)")
            return
        header = f"  {'#':<4} {'Timestamp':<15} {'URL':<45} {'Bytes':<8} {'Ms':<8} {'Source'}"
        print(header)
        print("  " + "-" * 95)
        for i, entry in enumerate(self.request_log, 1):
            source = "CACHED" if entry["cache_hit"] else "LIVE"
            print(
                f"  {i:<4} {entry['timestamp']:<15} {entry['url']:<45} "
                f"{entry['response_length']:<8} {entry['elapsed_ms']:<8} {source}"
            )


# ===========================================================================
# PROXY 3: AccessControlProxy — role-based URL filtering
# ===========================================================================

class AccessControlProxy(WebService):
    """
    PROXY TYPE: Protection Proxy (Access Control Proxy).

    Checks if the current user's role is permitted to access the
    requested URL BEFORE forwarding to the next proxy in the chain.

    DIFFERENCE from ProtectionProxy in the image example:
    - Image proxy: checks file EXTENSION vs allowed types
    - This proxy: checks URL PREFIX vs allowed prefixes

    If access is denied → raises PermissionError (no forwarding at all).
    If access is granted → forwards to the next proxy (logging → caching → real).

    NOTE FOR BEGINNERS: 'raise PermissionError(...)' throws an exception.
    The caller must either catch it with try/except or let it propagate up.
    """

    def __init__(
        self,
        service: WebService,
        user_role: str,
        permissions: Dict[str, List[str]]  # the permissions lookup table
    ) -> None:
        self._service     = service
        self._user_role   = user_role
        self._permissions = permissions

    def _is_allowed(self, url: str) -> bool:
        """
        Check if the user's role has access to this URL.

        .get(self._user_role, []) looks up allowed prefixes for this role.
        If the role doesn't exist in permissions, returns [] (no access).

        any(url.startswith(prefix) for prefix in allowed_prefixes):
        - Loops through each allowed prefix.
        - Returns True if the URL starts with ANY of them.
        - any() short-circuits — stops as soon as it finds a match.

        Example: role="user", url="https://api.example.com/data"
        allowed_prefixes = ["https://api.example.com", "https://public.example.com"]
        url.startswith("https://api.example.com") → True → any() returns True
        """
        allowed_prefixes = self._permissions.get(self._user_role, [])
        return any(url.startswith(prefix) for prefix in allowed_prefixes)

    def fetch(self, url: str) -> str:
        """
        Check permission. If allowed, pass through. If denied, raise an error.

        KEY: If access is denied, the LoggingProxy and CachingProxy are
        NEVER called. The request is blocked here at the outer layer.
        """
        if self._is_allowed(url):
            print(f"  [AccessControlProxy] Permitted  ({self._user_role}): {url}")
            return self._service.fetch(url)  # forward through the chain
        else:
            # Raise an exception — the caller must handle this.
            raise PermissionError(
                f"Role '{self._user_role}' cannot access '{url}'. "
                f"Allowed prefixes: {self._permissions.get(self._user_role, [])}"
            )


# ===========================================================================
# FACTORY HELPER — builds the full proxy chain
# ===========================================================================

def build_proxy_chain(user_role: str, ttl_seconds: int = 5):
    """
    Builds and returns the complete proxy chain for a given user role.

    CHAIN ORDER (outer → inner):
    AccessControlProxy → LoggingProxy → CachingProxy → RealWebService

    Reading the chain: each proxy wraps the next one.
    - real: the actual slow network service (innermost)
    - caching_proxy: wraps real (adds caching)
    - logging_proxy: wraps caching_proxy (adds logging)
    - access_proxy: wraps logging_proxy (adds access control, outermost)

    The client only receives access_proxy and calls access_proxy.fetch(url).
    That call travels down the chain, collecting behaviors at each layer.

    We also return references to inner proxies so the demo can inspect
    their internal state (cache stats, request logs, etc.).
    """
    real           = RealWebService()
    caching_proxy  = CachingProxy(real, ttl_seconds=ttl_seconds)
    logging_proxy  = LoggingProxy(caching_proxy)
    access_proxy   = AccessControlProxy(logging_proxy, user_role, PERMISSIONS)
    return access_proxy, caching_proxy, logging_proxy


# ===========================================================================
# DEMO — demonstrate the proxy chain through multiple test scenarios
# ===========================================================================

def section(title: str) -> None:
    """Print a visual section separator."""
    print(f"\n{'='*65}")
    print(f"  {title}")
    print(f"{'='*65}")


if __name__ == "__main__":

    # ------------------------------------------------------------------
    # TEST 1: First fetch — must go to real service (slow, ~1 second)
    # ------------------------------------------------------------------
    section("Test 1: First fetch — LIVE (slow) request")
    access, caching, log_proxy = build_proxy_chain(user_role="user", ttl_seconds=5)
    url1 = "https://api.example.com/data"
    result1 = access.fetch(url1)
    print(f"  Result: {result1}")
    # Flow: access → log → caching (MISS) → real (waits 1 second) → returns

    # ------------------------------------------------------------------
    # TEST 2: Second fetch of same URL — comes from cache (instant)
    # ------------------------------------------------------------------
    section("Test 2: Second fetch — CACHED (instant)")
    result2 = access.fetch(url1)
    print(f"  Result: {result2}")
    # Flow: access → log → caching (HIT) → returns immediately (no real service!)

    # ------------------------------------------------------------------
    # TEST 3: Check cache statistics
    # ------------------------------------------------------------------
    section("Test 3: Cache statistics")
    stats = caching.get_cache_stats()
    print(f"  {stats}")
    assert stats["hits"]   >= 1   # at least one cache hit (Test 2)
    assert stats["misses"] >= 1   # at least one cache miss (Test 1)

    # ------------------------------------------------------------------
    # TEST 4: Wait for TTL to expire, then re-fetch (fresh from real service)
    # ------------------------------------------------------------------
    section("Test 4: Wait for TTL expiry (6 seconds) then re-fetch")
    print("  Sleeping 6 seconds...")
    time.sleep(6)   # wait longer than the 5-second TTL
    result3 = access.fetch(url1)
    print(f"  Result after expiry: {result3}")
    stats2 = caching.get_cache_stats()
    print(f"  Updated stats: {stats2}")
    assert stats2["misses"] >= 2  # this fetch was another miss (cache was expired)

    # ------------------------------------------------------------------
    # TEST 5: Access denied — user tries to reach an admin-only URL
    # ------------------------------------------------------------------
    section("Test 5: Access denied — user tries admin URL")
    try:
        access.fetch("https://admin.example.com/secret")
        print("  ERROR: Should have raised PermissionError")
    except PermissionError as e:
        # The try/except block catches the PermissionError we expected.
        # Without try/except, the program would crash here.
        print(f"  Correctly denied: {e}")
    # Note: neither LoggingProxy nor CachingProxy saw this request.
    # The block happened before the request even entered the chain.

    # ------------------------------------------------------------------
    # TEST 6: Admin user CAN access a restricted URL
    # ------------------------------------------------------------------
    section("Test 6: Admin fetches a restricted URL (should succeed)")
    admin_access, _, _ = build_proxy_chain(user_role="admin", ttl_seconds=5)
    result4 = admin_access.fetch("https://admin.example.com/secret")
    print(f"  Admin result: {result4}")

    # ------------------------------------------------------------------
    # TEST 7: Guest is denied EVERYTHING (empty allowed list)
    # ------------------------------------------------------------------
    section("Test 7: Guest is denied everything")
    guest_access, _, _ = build_proxy_chain(user_role="guest", ttl_seconds=5)
    try:
        guest_access.fetch("https://public.example.com/news")
        print("  ERROR: Should have raised PermissionError")
    except PermissionError as e:
        print(f"  Correctly denied: {e}")

    # ------------------------------------------------------------------
    # TEST 8: Multiple URLs — caching works across different endpoints
    # ------------------------------------------------------------------
    section("Test 8: Multiple URLs — caching across different endpoints")
    multi_access, multi_caching, multi_log = build_proxy_chain(
        user_role="user", ttl_seconds=10
    )
    urls = [
        "https://api.example.com/users",
        "https://api.example.com/products",
        "https://public.example.com/news",
        "https://api.example.com/users",     # repeat — should be CACHED
        "https://api.example.com/products",  # repeat — should be CACHED
    ]
    for url in urls:
        multi_access.fetch(url)

    print("\n  --- Request Log ---")
    multi_log.print_log()   # shows which requests were LIVE and which were CACHED
    print(f"\n  Cache stats: {multi_caching.get_cache_stats()}")
    # Expect: 3 misses (first fetch of each unique URL), 2 hits (the repeated ones)

    # ------------------------------------------------------------------
    # TEST 9: Clear cache and verify next fetch is a miss again
    # ------------------------------------------------------------------
    section("Test 9: Clear cache and verify next fetch is a miss")
    multi_caching.clear_cache()
    stats_cleared = multi_caching.get_cache_stats()
    print(f"  After clear: {stats_cleared}")
    assert stats_cleared["cached_urls"] == 0  # cache is completely empty

    multi_access.fetch("https://api.example.com/users")
    print(f"  After re-fetch: {multi_caching.get_cache_stats()}")
    # Expect: misses incremented (was a real fetch), cached_urls = 1

    # ------------------------------------------------------------------
    # SUMMARY — explain what each layer in the chain does
    # ------------------------------------------------------------------
    section("Summary")
    print("  The proxy chain demonstrates:")
    print("  1. AccessControlProxy  — role-based URL filtering")
    print("  2. LoggingProxy        — transparent request auditing")
    print("  3. CachingProxy        — TTL-based response caching")
    print("  4. RealWebService      — the actual (slow) data source")
    print()
    print("  All proxies share the same WebService interface.")
    print("  Client code calls access.fetch(url) without knowing about the chain.")
    # The KEY POINT: the client just calls one method on one object.
    # They get access control, logging, AND caching for free,
    # without any of that logic being mixed into their own code.
