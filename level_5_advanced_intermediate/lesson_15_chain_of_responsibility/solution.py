"""
============================================================
SOLUTION: Web Framework Request Processing Pipeline
Chain of Responsibility + Strategy + Command Patterns
============================================================

WHAT THIS FILE DEMONSTRATES:
  Three design patterns working together to process HTTP web requests:

  1. CHAIN OF RESPONSIBILITY (Middleware Pipeline):
     Every incoming request passes through a chain of "middleware" layers.
     Each layer either blocks the request (returns a response early) or
     passes it along to the next layer.

     Chain: Auth → RateLimit → Logging → Handler
       - AuthenticationMiddleware: blocks if no Authorization header (401)
       - RateLimitMiddleware: blocks if user exceeds request quota (429)
       - LoggingMiddleware: records every request, always passes through
       - RequestHandlerMiddleware: dispatches to the appropriate strategy

  2. STRATEGY PATTERN (Request Dispatch):
     Once a request gets through the chain, it's dispatched based on
     the HTTP method (GET, POST, DELETE). Each method has its own
     "strategy" object that knows how to handle it.

     GET    → GetStrategy    → creates and runs a ReadCommand
     POST   → PostStrategy   → creates and runs a WriteCommand
     DELETE → DeleteStrategy → creates and runs a DeleteCommand

  3. COMMAND PATTERN (Operations):
     Each operation (read, write, delete) is wrapped in a Command object.
     Commands are logged by a CommandLogger and can be UNDONE.
     undo_last() reverses the most recent operation.

HOW THEY CONNECT:
  Request arrives → Chain handles auth/rate/logging → Strategy picks command →
  Command executes AND gets logged → Result returned back through chain →
  Response sent to client

  The Chain, Strategy, and Command patterns each handle one concern:
  "Can this request proceed?"  (Chain)
  "How should we process it?"  (Strategy)
  "What exactly should we do?" (Command)

COMPARISON TO SUPPORT CHAIN:
  Support Chain          →  Middleware Chain
  SupportTicket          →  Request object
  SupportHandler         →  Middleware base class
  BotHandler/Junior/...  →  Auth/RateLimit/Logging/Handler middleware
  severity check         →  auth check / rate limit check
  super().handle()       →  super().process() (passes to next layer)
============================================================
"""

from __future__ import annotations
from abc import ABC, abstractmethod
# dataclass: auto-generates __init__ and other methods
# field: for dataclass fields with default values (like empty dicts)
from dataclasses import dataclass, field
# Dict, List, Optional: type hints for dictionaries, lists, optional values
from typing import Dict, List, Optional
import datetime


# ===========================================================================
# DATA CLASSES — Request and Response objects
# ===========================================================================

@dataclass
class Request:
    """
    Represents an incoming HTTP request.

    method:  HTTP verb — "GET", "POST", "DELETE", etc.
    path:    URL path — "/users/alice", "/products/123", etc.
    headers: dictionary of HTTP headers — {"Authorization": "Bearer token123"}
    body:    request body content (used in POST requests)
    user:    who is making this request (from authentication context)

    'field(default_factory=dict)' means: when headers is not provided,
    create a new empty dict {} as the default.
    We can't use headers={} directly as a default because Python would
    share the SAME dict object across all instances (a common bug!).
    default_factory=dict creates a NEW dict for each instance.
    """
    method  : str
    path    : str
    headers : Dict[str, str] = field(default_factory=dict)
    body    : str              = ""
    user    : str              = "anonymous"

    def __str__(self) -> str:
        return f"{self.method} {self.path} (user={self.user})"


@dataclass
class Response:
    """
    Represents an HTTP response sent back to the client.

    status_code: standard HTTP codes:
      200 = OK (success)
      201 = Created (resource was created)
      401 = Unauthorized (no/bad authentication)
      404 = Not Found
      405 = Method Not Allowed
      429 = Too Many Requests (rate limited)
      500 = Internal Server Error
    body: the response content as a string
    headers: optional response headers
    """
    status_code : int
    body        : str
    headers     : Dict[str, str] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"HTTP {self.status_code}: {self.body}"


# ===========================================================================
# COMMAND PATTERN — wraps each operation so it can be logged and undone
# ===========================================================================

class Command(ABC):
    """
    The COMMAND INTERFACE — each operation is wrapped in a Command object.

    WHY wrap operations in Command objects?
    1. They can be logged: CommandLogger stores a list of Commands.
    2. They can be UNDONE: each Command knows how to reverse itself.
    3. They are self-contained: the Command holds all the data it needs.

    Every Command must implement:
    - execute() → do the operation, return a Response
    - undo()    → reverse the operation
    - description (property) → human-readable summary for the log
    """

    @abstractmethod
    def execute(self) -> Response:
        """Perform the operation and return the result."""
        pass

    @abstractmethod
    def undo(self) -> None:
        """Reverse the operation (if possible)."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        A short string describing what this command does.
        Used in the command log display.

        NOTE FOR BEGINNERS: @property means access this like an attribute,
        not a method. Use cmd.description, not cmd.description().
        @abstractmethod means every subclass must implement it.
        Using both decorators together creates an "abstract property."
        """
        pass


class ReadCommand(Command):
    """
    COMMAND: Read data at a given path.

    Reading is non-destructive — it doesn't change any data.
    Therefore, undo() for a read is a no-op (does nothing useful).
    """

    def __init__(self, path: str) -> None:
        self.path = path

    def execute(self) -> Response:
        """Simulate reading data from storage."""
        return Response(200, f"Data at {self.path}: [sample content]")

    def undo(self) -> None:
        """Reading can't be undone — you can't 'unread' data."""
        print(f"    [ReadCommand] Read commands cannot be undone.")

    @property
    def description(self) -> str:
        return f"READ {self.path}"


class WriteCommand(Command):
    """
    COMMAND: Write data to a given path.

    The data store is a shared dictionary (passed in on creation).
    execute() stores the body at the path key.
    undo() removes that key, reversing the write.
    """

    def __init__(self, path: str, body: str, data: dict) -> None:
        self.path = path
        self.body = body
        self.data = data   # reference to the shared data store dictionary

    def execute(self) -> Response:
        """Store the body in the data dictionary under the path key."""
        self.data[self.path] = self.body   # dict[key] = value
        print(f"    [WriteCommand] Stored data at {self.path}")
        return Response(201, f"Created at {self.path}")

    def undo(self) -> None:
        """Remove the data that was written, restoring the previous state."""
        if self.path in self.data:
            del self.data[self.path]   # del dict[key] removes the key-value pair
            print(f"    [WriteCommand] Undoing write — removed data at {self.path}")
        else:
            print(f"    [WriteCommand] Nothing to undo at {self.path}")

    @property
    def description(self) -> str:
        # !r applies repr() to the value — adds quotes and escapes special chars
        # [:20] takes only the first 20 characters (to keep the log line short)
        return f"WRITE {self.path} body={self.body[:20]!r}"


class DeleteCommand(Command):
    """
    COMMAND: Delete data at a given path.

    Stores a BACKUP of the data before deleting so undo() can restore it.
    If the path doesn't exist, returns 404 (not found).
    """

    def __init__(self, path: str, data: dict) -> None:
        self.path    = path
        self.data    = data
        # _backup stores the value before deletion so undo() can restore it.
        # Optional[str] means it starts as None and gets set in execute().
        self._backup: Optional[str] = None

    def execute(self) -> Response:
        """
        Delete the data at path. First backs it up for potential undo.
        """
        # .get() returns None if the key doesn't exist (no KeyError)
        self._backup = self.data.get(self.path)
        if self.path in self.data:
            del self.data[self.path]
            print(f"    [DeleteCommand] Deleted {self.path}")
            return Response(200, f"Deleted {self.path}")
        else:
            print(f"    [DeleteCommand] {self.path} not found, nothing to delete")
            return Response(404, f"Not found: {self.path}")

    def undo(self) -> None:
        """Restore the deleted data from backup."""
        if self._backup is not None:
            self.data[self.path] = self._backup
            print(f"    [DeleteCommand] Undoing delete — restored {self.path}")
        else:
            print(f"    [DeleteCommand] No backup available for {self.path}")

    @property
    def description(self) -> str:
        return f"DELETE {self.path}"


class CommandLogger:
    """
    Records all executed commands in order.
    Supports undoing the most recently executed command.

    This is the "Command History" concept — often used in applications
    to implement Ctrl+Z (undo) functionality.
    """

    def __init__(self) -> None:
        # History is a list of Command objects, in execution order.
        self.history: List[Command] = []

    def log(self, command: Command) -> None:
        """Record a command in the history."""
        self.history.append(command)
        print(f"    [CommandLogger] Logged: {command.description}")

    def undo_last(self) -> None:
        """
        Undo the most recently executed command.

        .pop() removes and returns the LAST element of the list.
        This is the classic "undo stack" (LIFO — Last In, First Out).
        """
        if self.history:
            last = self.history.pop()  # remove from history (can't undo twice)
            print(f"    [CommandLogger] Undoing: {last.description}")
            last.undo()
        else:
            print(f"    [CommandLogger] Nothing to undo.")

    def print_history(self) -> None:
        """Print all logged commands in chronological order."""
        if not self.history:
            print("    (command history is empty)")
            return
        for i, cmd in enumerate(self.history, 1):
            print(f"    #{i:02d}  {cmd.description}")


# ===========================================================================
# STRATEGY PATTERN — one handler strategy per HTTP method
# ===========================================================================

class RequestHandlerStrategy(ABC):
    """
    STRATEGY INTERFACE — all HTTP method handlers must implement handle().

    Different HTTP methods (GET, POST, DELETE) need completely different logic.
    By making each method its own Strategy class, we can:
    - Add new methods (PATCH, PUT) without changing existing code.
    - Swap strategies at runtime if needed.
    - Test each strategy independently.
    """

    @abstractmethod
    def handle(
        self,
        request: Request,
        data: dict,
        command_logger: CommandLogger
    ) -> Response:
        """Handle the request, returning an HTTP response."""
        pass


class GetStrategy(RequestHandlerStrategy):
    """Strategy for GET requests: creates and executes a ReadCommand."""

    def handle(self, request: Request, data: dict, command_logger: CommandLogger) -> Response:
        cmd = ReadCommand(request.path)
        command_logger.log(cmd)   # log before executing
        return cmd.execute()


class PostStrategy(RequestHandlerStrategy):
    """Strategy for POST requests: creates and executes a WriteCommand."""

    def handle(self, request: Request, data: dict, command_logger: CommandLogger) -> Response:
        cmd = WriteCommand(request.path, request.body, data)
        command_logger.log(cmd)
        return cmd.execute()


class DeleteStrategy(RequestHandlerStrategy):
    """Strategy for DELETE requests: creates and executes a DeleteCommand."""

    def handle(self, request: Request, data: dict, command_logger: CommandLogger) -> Response:
        cmd = DeleteCommand(request.path, data)
        command_logger.log(cmd)
        return cmd.execute()


class RequestDispatcher:
    """
    Maps HTTP method names to their Strategy objects and dispatches requests.

    This is essentially a "strategy selector" — it looks up which strategy
    to use based on the HTTP method, then delegates to that strategy.

    Using a dictionary (self._strategies) is cleaner than a long if/elif block:
      if method == "GET":    → GetStrategy
      elif method == "POST": → PostStrategy
      ... etc.
    """

    def __init__(self) -> None:
        # Dictionary: HTTP method (string) → Strategy object
        self._strategies: Dict[str, RequestHandlerStrategy] = {}

    def register(self, method: str, strategy: RequestHandlerStrategy) -> None:
        """Register a strategy for an HTTP method."""
        self._strategies[method.upper()] = strategy
        # .upper() ensures "get" and "GET" both work the same way

    def dispatch(
        self,
        request: Request,
        data: dict,
        command_logger: CommandLogger
    ) -> Response:
        """Look up the strategy for this request's method and run it."""
        strategy = self._strategies.get(request.method.upper())
        if strategy:
            return strategy.handle(request, data, command_logger)
        # No strategy found for this method → 405 Method Not Allowed
        return Response(405, f"Method not allowed: {request.method}")


def build_dispatcher() -> RequestDispatcher:
    """Create and configure the request dispatcher with all supported methods."""
    dispatcher = RequestDispatcher()
    dispatcher.register("GET",    GetStrategy())
    dispatcher.register("POST",   PostStrategy())
    dispatcher.register("DELETE", DeleteStrategy())
    return dispatcher


# ===========================================================================
# CHAIN OF RESPONSIBILITY — middleware pipeline
# ===========================================================================

class Middleware(ABC):
    """
    The ABSTRACT MIDDLEWARE — base class for all middleware in the chain.

    This is the Chain of Responsibility "handler" for HTTP requests.

    SAME PATTERN as SupportHandler, but for web requests:
    - set_next(): links the next middleware in the chain
    - process(): handle the request OR pass to next middleware

    KEY DIFFERENCE from support chain:
    - Support handlers either resolve or PASS ALONG (no blocking, just escalation)
    - Middleware can BLOCK (return a Response immediately without passing to next)
      OR PASS THROUGH (call super().process() to continue the chain)

    This gives us the ability to "short-circuit" the chain on auth failure,
    returning 401 immediately without involving later middleware.
    """

    def __init__(self) -> None:
        self._next: Optional[Middleware] = None

    def set_next(self, middleware: Middleware) -> Middleware:
        """Link the next middleware. Returns it to enable chaining."""
        self._next = middleware
        return middleware

    def process(self, request: Request) -> Response:
        """
        Default behavior: pass to the next middleware.

        Concrete middleware calls super().process(request) to continue the chain.
        If there is no next middleware and we somehow reach this point,
        return a 500 error (there should always be a terminal handler).
        """
        if self._next:
            return self._next.process(request)
        return Response(500, "No handler at end of chain")


class AuthenticationMiddleware(Middleware):
    """
    MIDDLEWARE: Authentication Check.

    BLOCKS the request if no Authorization header is present.
    PASSES THROUGH if authentication is valid.

    This is the FIRST layer — unauthenticated requests never see
    the rate limiter, logger, or handler. They are stopped immediately.
    """

    def process(self, request: Request) -> Response:
        if request.headers.get("Authorization"):
            # .get() returns None if the key doesn't exist (no KeyError).
            # If it returns a non-None, non-empty value, the 'if' is True.
            print(f"  [Auth] Authenticated user '{request.user}' — passing through")
            return super().process(request)  # continue to next middleware
        else:
            # No auth header — BLOCK immediately, don't call super().process()
            print(f"  [Auth] BLOCKED — no Authorization header for user '{request.user}'")
            return Response(401, "Unauthorized: missing Authorization header")
            # The chain STOPS here. LoggingMiddleware and beyond never see this request.


class RateLimitMiddleware(Middleware):
    """
    MIDDLEWARE: Rate Limiting.

    Tracks how many requests each user has made. If a user exceeds
    max_requests in this session, their requests are blocked (429).

    This runs AFTER authentication (so we know WHO is making requests)
    but BEFORE logging (no point logging blocked requests to the main log).
    """

    def __init__(self, max_requests: int = 3) -> None:
        super().__init__()  # always call parent's __init__!
        self._max_requests   = max_requests
        # Dictionary: user name → number of requests made so far
        self._request_counts: Dict[str, int] = {}

    def process(self, request: Request) -> Response:
        # Get this user's current count (default 0 if they haven't been seen before)
        count = self._request_counts.get(request.user, 0)

        if count >= self._max_requests:
            # Rate limit exceeded — BLOCK
            print(
                f"  [RateLimit] BLOCKED user '{request.user}' "
                f"({count}/{self._max_requests} requests used)"
            )
            return Response(429, f"Rate limit exceeded for user {request.user}")
            # Chain stops here — no further processing.

        # Under the limit — increment counter and continue
        self._request_counts[request.user] = count + 1
        remaining = self._max_requests - (count + 1)
        print(
            f"  [RateLimit] User '{request.user}' — "
            f"request {count+1}/{self._max_requests} ({remaining} remaining)"
        )
        return super().process(request)  # pass to next middleware


class LoggingMiddleware(Middleware):
    """
    MIDDLEWARE: Request/Response Logging.

    Records every request that makes it this far (past auth and rate limit).
    Always passes through — never blocks. It just records and forwards.

    This is a "transparent" middleware — it observes but doesn't interfere.
    Same concept as LoggingProxy in the proxy lesson.
    """

    def __init__(self) -> None:
        super().__init__()
        # Access log: list of dictionaries, one entry per request
        self.access_log: List[Dict] = []

    def process(self, request: Request) -> Response:
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"  [Logger] --> {request}")

        # PASS THROUGH to next middleware — record both the request AND response.
        # We call super().process() FIRST to let the rest of the chain run,
        # THEN log the result after we get the response back.
        response = super().process(request)

        # Record the details of this request+response pair.
        entry = {
            "timestamp":   timestamp,
            "method":      request.method,
            "path":        request.path,
            "user":        request.user,
            "status_code": response.status_code,
        }
        self.access_log.append(entry)
        print(f"  [Logger] <-- HTTP {response.status_code}")
        return response  # return the response unchanged

    def print_log(self) -> None:
        """Print a formatted access log table."""
        if not self.access_log:
            print("    (access log is empty)")
            return
        header = f"  {'#':<4} {'Time':<12} {'User':<12} {'Method':<8} {'Path':<30} {'Status'}"
        print(header)
        print("  " + "-" * 80)
        for i, entry in enumerate(self.access_log, 1):
            print(
                f"  {i:<4} {entry['timestamp']:<12} {entry['user']:<12} "
                f"{entry['method']:<8} {entry['path']:<30} {entry['status_code']}"
            )


class RequestHandlerMiddleware(Middleware):
    """
    MIDDLEWARE: Terminal Handler — the LAST link in the chain.

    This middleware doesn't pass further — it terminates the chain by
    dispatching the request to the appropriate Strategy.

    Just like ManagerHandler in the support chain — it always handles
    whatever arrives, and never calls super().process().
    """

    def __init__(
        self,
        dispatcher: RequestDispatcher,
        data: dict,
        command_logger: CommandLogger
    ) -> None:
        super().__init__()
        self._dispatcher     = dispatcher
        self._data           = data
        self._command_logger = command_logger

    def process(self, request: Request) -> Response:
        """Dispatch to the appropriate strategy. No super().process() needed."""
        print(f"  [Handler] Dispatching {request.method} {request.path}")
        return self._dispatcher.dispatch(request, self._data, self._command_logger)


# ===========================================================================
# PIPELINE FACTORY — builds the complete wired-up system
# ===========================================================================

def build_pipeline(max_requests: int = 3) -> tuple:
    """
    Builds and wires the full middleware pipeline.

    Returns all components so the demo can inspect internal state
    (logs, cache stats, command history, etc.).

    Chain built:  auth_mw → rate_mw → logging_mw → handler_mw

    The caller only USES auth_mw.process(request) — everything else
    is handled automatically by the chain.
    """
    data_store  = {}       # shared in-memory "database"
    cmd_logger  = CommandLogger()
    dispatcher  = build_dispatcher()

    auth_mw     = AuthenticationMiddleware()
    rate_mw     = RateLimitMiddleware(max_requests=max_requests)
    logging_mw  = LoggingMiddleware()
    handler_mw  = RequestHandlerMiddleware(dispatcher, data_store, cmd_logger)

    # Wire the chain — same set_next() chaining as the support chain
    auth_mw.set_next(rate_mw).set_next(logging_mw).set_next(handler_mw)

    return auth_mw, rate_mw, logging_mw, handler_mw, data_store, cmd_logger


# ===========================================================================
# DEMO — test all middleware behaviors
# ===========================================================================

def section(title: str) -> None:
    """Print a visual section separator."""
    print(f"\n{'='*65}")
    print(f"  {title}")
    print(f"{'='*65}")


if __name__ == "__main__":

    # ------------------------------------------------------------------
    # TEST 1: Authenticated GET — all middleware layers pass through
    # ------------------------------------------------------------------
    section("Test 1: Authenticated GET request")
    auth, rate, log_mw, handler, data, cmd_log = build_pipeline(max_requests=3)
    req1 = Request("GET", "/users/alice",
                   headers={"Authorization": "Bearer token123"},
                   user="alice")
    resp1 = auth.process(req1)
    print(f"  Response: {resp1}")
    assert resp1.status_code == 200

    # ------------------------------------------------------------------
    # TEST 2: Unauthenticated — Auth blocks immediately (401)
    # ------------------------------------------------------------------
    section("Test 2: Unauthenticated request — 401")
    req2 = Request("GET", "/users/alice", user="eve")
    # No "Authorization" header → Auth blocks it
    resp2 = auth.process(req2)
    print(f"  Response: {resp2}")
    assert resp2.status_code == 401

    # ------------------------------------------------------------------
    # TEST 3: POST creates data
    # ------------------------------------------------------------------
    section("Test 3: POST creates data")
    req3 = Request("POST", "/users/bob",
                   headers={"Authorization": "Bearer token123"},
                   body="name=Bob,email=bob@example.com",
                   user="alice")
    resp3 = auth.process(req3)
    print(f"  Response: {resp3}")
    print(f"  Data store: {data}")
    assert resp3.status_code == 201
    assert "/users/bob" in data

    # ------------------------------------------------------------------
    # TEST 4: DELETE removes data
    # ------------------------------------------------------------------
    section("Test 4: DELETE removes data")
    req4 = Request("DELETE", "/users/bob",
                   headers={"Authorization": "Bearer token123"},
                   user="alice")
    resp4 = auth.process(req4)
    print(f"  Response: {resp4}")
    assert resp4.status_code == 200
    assert "/users/bob" not in data
    print(f"  Data store after delete: {data}")

    # ------------------------------------------------------------------
    # TEST 5: Undo the DELETE using Command pattern
    # ------------------------------------------------------------------
    section("Test 5: Undo the DELETE (Command pattern)")
    print(f"  Before undo: {data}")
    cmd_log.undo_last()    # reverses the DeleteCommand from Test 4
    print(f"  After undo:  {data}")
    assert "/users/bob" in data, "Undo should restore deleted data"

    # ------------------------------------------------------------------
    # TEST 6: Rate limiting — 4 requests with limit=3 (4th is blocked)
    # ------------------------------------------------------------------
    section("Test 6: Rate limiting — 4 requests with limit=3")
    auth2, rate2, log_mw2, _, _, _ = build_pipeline(max_requests=3)
    statuses = []
    for i in range(4):
        r = Request("GET", f"/items/{i}",
                    headers={"Authorization": "Bearer tok"},
                    user="charlie")
        statuses.append(auth2.process(r).status_code)
    print(f"  Status codes: {statuses}")
    assert statuses[:3] == [200, 200, 200]  # first 3 succeed
    assert statuses[3] == 429               # 4th is rate-limited

    # ------------------------------------------------------------------
    # TEST 7: PATCH — unsupported method returns 405
    # ------------------------------------------------------------------
    section("Test 7: PATCH — unsupported method, returns 405")
    auth7, _, _, _, _, _ = build_pipeline(max_requests=10)
    req7 = Request("PATCH", "/data",
                   headers={"Authorization": "Bearer token"},
                   user="alice")
    resp7 = auth7.process(req7)
    print(f"  Response: {resp7}")
    assert resp7.status_code == 405

    # ------------------------------------------------------------------
    # TEST 8: Command history — shows everything that was executed
    # ------------------------------------------------------------------
    section("Test 8: Command history")
    print("  Full command log:")
    cmd_log.print_history()

    # ------------------------------------------------------------------
    # TEST 9: Access log from LoggingMiddleware
    # ------------------------------------------------------------------
    section("Test 9: Access log from LoggingMiddleware")
    log_mw.print_log()

    # ------------------------------------------------------------------
    # TEST 10: Two users have INDEPENDENT rate limit counters
    # ------------------------------------------------------------------
    section("Test 10: Two users, independent rate limits")
    auth3, _, _, _, _, _ = build_pipeline(max_requests=3)
    all_ok = True
    for user in ["user_x", "user_y"]:
        for i in range(3):
            r = Request("GET", f"/items/{i}",
                        headers={"Authorization": "Bearer tok"},
                        user=user)
            resp = auth3.process(r)
            if resp.status_code != 200:
                print(f"  FAIL: {user} request {i+1} returned {resp.status_code}")
                all_ok = False
    if all_ok:
        print("  All 6 requests succeeded (3 per user, independent rate limits)")
    # KEY: user_x using up their 3 requests does NOT affect user_y's limit.
    # The rate limiter tracks counts per user separately.

    # ------------------------------------------------------------------
    # SUMMARY
    # ------------------------------------------------------------------
    section("Summary")
    print()
    print("  Three patterns working together:")
    print()
    print("  CHAIN OF RESPONSIBILITY (middleware pipeline):")
    print("    AuthenticationMiddleware  -> blocks if no token (401)")
    print("    RateLimitMiddleware       -> blocks after N requests (429)")
    print("    LoggingMiddleware         -> logs every request transparently")
    print("    RequestHandlerMiddleware  -> dispatches to strategy")
    print()
    print("  STRATEGY (request dispatch):")
    print("    GET    -> GetStrategy    -> ReadCommand")
    print("    POST   -> PostStrategy   -> WriteCommand")
    print("    DELETE -> DeleteStrategy -> DeleteCommand")
    print("    other  -> 405 Method Not Allowed")
    print()
    print("  COMMAND (operations):")
    print("    Every operation is logged and can be undone.")
    print("    undo_last() reverses the most recent state change.")
