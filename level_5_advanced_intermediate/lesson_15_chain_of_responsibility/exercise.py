"""
Lesson 15: Chain of Responsibility — Mini-Project Exercise
===========================================================

MINI-PROJECT: Web Framework Request Processing Pipeline
-------------------------------------------------------

You are building the core request-handling engine for a mini web framework.
A request flows through a middleware chain before reaching the actual handler.

This project combines THREE design patterns:

  1. CHAIN OF RESPONSIBILITY — the middleware pipeline
  2. STRATEGY               — pluggable request-handling strategies per HTTP method
  3. COMMAND                — each operation is logged as an undoable command

---------------------------------------------------------------------------
PART 1 — Data Classes (provided, do not change)
---------------------------------------------------------------------------

  Request  — holds method (GET/POST/DELETE), path, headers dict, body str, user str
  Response — holds status_code (int), body (str), headers dict

---------------------------------------------------------------------------
PART 2 — Command Pattern
---------------------------------------------------------------------------

  Command (ABC):
    - execute() -> Response   : perform the operation
    - undo()                  : reverse the operation
    - description (property)  : human-readable summary

  ReadCommand(Command):
    - execute(): return Response(200, f"Data at {path}: [sample content]")
    - undo():    print "Read commands cannot be undone"

  WriteCommand(Command):
    - execute(): stores data[path] = body; return Response(201, f"Created at {path}")
    - undo():    deletes data[path]; print "Undoing write at {path}"
    - Both execute and undo operate on a shared 'data' dict (pass it in __init__)

  DeleteCommand(Command):
    - execute(): removes data[path]; return Response(200, f"Deleted {path}")
    - undo():    restores data[path] = backup; print "Undoing delete of {path}"

  CommandLogger:
    - log(command): stores command in self.history list, prints a log line
    - undo_last():  calls undo() on the most recent command
    - print_history(): prints all logged commands

---------------------------------------------------------------------------
PART 3 — Strategy Pattern (request handlers)
---------------------------------------------------------------------------

  RequestHandlerStrategy (ABC):
    - handle(request, data, command_logger) -> Response

  GetStrategy:
    - Creates a ReadCommand, logs it, executes it, returns response

  PostStrategy:
    - Creates a WriteCommand, logs it, executes it, returns response

  DeleteStrategy:
    - Creates a DeleteCommand, logs it, executes it, returns response

  RequestDispatcher:
    - Holds a dict of method -> strategy
    - dispatch(request, data, command_logger) -> Response:
        looks up the strategy for request.method, calls it;
        if no strategy found, return Response(405, "Method not allowed")

---------------------------------------------------------------------------
PART 4 — Chain of Responsibility (Middleware)
---------------------------------------------------------------------------

  Middleware (ABC):
    - set_next(middleware) -> Middleware
    - process(request) -> Response   [main entry point]
    - _next is the next middleware in chain

  AuthenticationMiddleware:
    - If request.headers.get("Authorization") is not None:
        print authenticated message, pass to next
    - Else:
        return Response(401, "Unauthorized: missing Authorization header")

  RateLimitMiddleware:
    - Tracks request count per user (request.user)
    - constructor takes max_requests (default 3)
    - If user has not exceeded max_requests: increment count, pass to next
    - Else: return Response(429, f"Rate limit exceeded for user {request.user}")

  LoggingMiddleware:
    - Logs every request: method, path, user
    - Passes to next
    - After getting response from next, logs the response status code
    - Returns the response
    - Keep a self.access_log list

  RequestHandlerMiddleware (end of chain):
    - Holds a RequestDispatcher, a shared data dict, and a CommandLogger
    - process(request): calls dispatcher.dispatch(request, data, command_logger)
    - This is the FINAL middleware — does NOT call set_next or pass to next

---------------------------------------------------------------------------
PART 5 — Build the Pipeline
---------------------------------------------------------------------------

  build_pipeline(max_requests=3) -> tuple:
    Returns (auth, rate, logging_mw, handler_mw, data_store, command_logger)

    Chain: AuthenticationMiddleware
               -> RateLimitMiddleware
                   -> LoggingMiddleware
                       -> RequestHandlerMiddleware

---------------------------------------------------------------------------
TIPS
---------------------------------------------------------------------------
- The Middleware.process() base implementation should just call self._next.process(request)
  if self._next exists, else return Response(500, "No handler at end of chain")
- Middleware classes that short-circuit (Auth, RateLimit) should RETURN a Response
  directly WITHOUT calling super().process() — the chain stops.
- Middleware classes that pass through (Logging) should call super().process() or
  self._next.process(), capture the response, then return it.
- Command pattern: pass the shared data dict by reference — commands mutate it directly.

---------------------------------------------------------------------------
TESTS
---------------------------------------------------------------------------
Run this file directly. All tests use print/assert statements.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ---------------------------------------------------------------------------
# Data Classes (provided — do not modify)
# ---------------------------------------------------------------------------

@dataclass
class Request:
    method  : str              # "GET", "POST", "DELETE"
    path    : str              # e.g. "/users/alice"
    headers : Dict[str, str] = field(default_factory=dict)
    body    : str              = ""
    user    : str              = "anonymous"

    def __str__(self) -> str:
        return f"{self.method} {self.path} (user={self.user})"


@dataclass
class Response:
    status_code : int
    body        : str
    headers     : Dict[str, str] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"HTTP {self.status_code}: {self.body}"


# ---------------------------------------------------------------------------
# PART 2 — Command Pattern
# ---------------------------------------------------------------------------

class Command(ABC):

    @abstractmethod
    def execute(self) -> Response:
        pass

    @abstractmethod
    def undo(self) -> None:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass


class ReadCommand(Command):

    def __init__(self, path: str) -> None:
        self.path = path

    def execute(self) -> Response:
        pass  # TODO: return Response(200, f"Data at {self.path}: [sample content]")

    def undo(self) -> None:
        pass  # TODO: print "Read commands cannot be undone"

    @property
    def description(self) -> str:
        return f"READ {self.path}"


class WriteCommand(Command):

    def __init__(self, path: str, body: str, data: dict) -> None:
        self.path = path
        self.body = body
        self.data = data   # shared data store (mutate in-place)

    def execute(self) -> Response:
        pass  # TODO: store data[path] = body; return Response(201, ...)

    def undo(self) -> None:
        pass  # TODO: del data[path]; print undo message

    @property
    def description(self) -> str:
        return f"WRITE {self.path} body={self.body[:20]}"


class DeleteCommand(Command):

    def __init__(self, path: str, data: dict) -> None:
        self.path   = path
        self.data   = data
        self._backup: Optional[str] = None   # store deleted value for undo

    def execute(self) -> Response:
        pass  # TODO: backup data.get(path), delete it, return Response(200, ...)

    def undo(self) -> None:
        pass  # TODO: restore backup; print undo message

    @property
    def description(self) -> str:
        return f"DELETE {self.path}"


class CommandLogger:

    def __init__(self) -> None:
        self.history: List[Command] = []

    def log(self, command: Command) -> None:
        pass  # TODO: append to history, print "[CommandLogger] Logged: <description>"

    def undo_last(self) -> None:
        pass  # TODO: pop last command, call undo()

    def print_history(self) -> None:
        pass  # TODO: print all commands in history


# ---------------------------------------------------------------------------
# PART 3 — Strategy Pattern
# ---------------------------------------------------------------------------

class RequestHandlerStrategy(ABC):

    @abstractmethod
    def handle(
        self,
        request: Request,
        data: dict,
        command_logger: CommandLogger
    ) -> Response:
        pass


class GetStrategy(RequestHandlerStrategy):

    def handle(self, request: Request, data: dict, command_logger: CommandLogger) -> Response:
        pass  # TODO: create ReadCommand, log, execute, return response


class PostStrategy(RequestHandlerStrategy):

    def handle(self, request: Request, data: dict, command_logger: CommandLogger) -> Response:
        pass  # TODO: create WriteCommand, log, execute, return response


class DeleteStrategy(RequestHandlerStrategy):

    def handle(self, request: Request, data: dict, command_logger: CommandLogger) -> Response:
        pass  # TODO: create DeleteCommand, log, execute, return response


class RequestDispatcher:

    def __init__(self) -> None:
        self._strategies: Dict[str, RequestHandlerStrategy] = {}

    def register(self, method: str, strategy: RequestHandlerStrategy) -> None:
        self._strategies[method.upper()] = strategy

    def dispatch(
        self,
        request: Request,
        data: dict,
        command_logger: CommandLogger
    ) -> Response:
        pass  # TODO: look up strategy by request.method, call handle(); 405 if not found


# ---------------------------------------------------------------------------
# PART 4 — Chain of Responsibility (Middleware)
# ---------------------------------------------------------------------------

class Middleware(ABC):

    def __init__(self) -> None:
        self._next: Optional[Middleware] = None

    def set_next(self, middleware: Middleware) -> Middleware:
        self._next = middleware
        return middleware

    def process(self, request: Request) -> Response:
        """Default: pass to next middleware, or 500 if end of chain."""
        if self._next:
            return self._next.process(request)
        return Response(500, "No handler at end of chain")


class AuthenticationMiddleware(Middleware):

    def process(self, request: Request) -> Response:
        # TODO:
        #   Check request.headers.get("Authorization")
        #   If present: print auth message, call super().process(request)
        #   If absent:  return Response(401, "Unauthorized: missing Authorization header")
        pass


class RateLimitMiddleware(Middleware):

    def __init__(self, max_requests: int = 3) -> None:
        super().__init__()
        self._max_requests = max_requests
        self._request_counts: Dict[str, int] = {}

    def process(self, request: Request) -> Response:
        # TODO:
        #   Track counts per request.user
        #   If under limit: increment, pass to next
        #   If over limit:  return Response(429, f"Rate limit exceeded for {request.user}")
        pass


class LoggingMiddleware(Middleware):

    def __init__(self) -> None:
        super().__init__()
        self.access_log: List[Dict] = []

    def process(self, request: Request) -> Response:
        # TODO:
        #   1. Print "  [Logger] --> request"
        #   2. Call super().process(request) to get response
        #   3. Append log entry dict to self.access_log
        #   4. Print "  [Logger] <-- HTTP status_code"
        #   5. Return response
        pass

    def print_log(self) -> None:
        pass  # TODO: print all access log entries


class RequestHandlerMiddleware(Middleware):

    def __init__(
        self,
        dispatcher: RequestDispatcher,
        data: dict,
        command_logger: CommandLogger
    ) -> None:
        super().__init__()
        self._dispatcher      = dispatcher
        self._data            = data
        self._command_logger  = command_logger

    def process(self, request: Request) -> Response:
        pass  # TODO: call self._dispatcher.dispatch(request, self._data, self._command_logger)


# ---------------------------------------------------------------------------
# PART 5 — Build the pipeline
# ---------------------------------------------------------------------------

def build_pipeline(max_requests: int = 3) -> tuple:
    """
    Returns (auth_mw, rate_mw, logging_mw, handler_mw, data_store, cmd_logger)
    Chain: auth -> rate -> logging -> handler
    """
    # TODO: wire up the full pipeline and return all components
    pass


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    print("=" * 65)
    print("  WEB FRAMEWORK PIPELINE — Mini-Project Tests")
    print("=" * 65)

    # --- Test 1: Successful GET request ---
    print("\n[Test 1] Authenticated GET request")
    auth, rate, log_mw, handler, data, cmd_log = build_pipeline(max_requests=3)
    req = Request("GET", "/users/alice", headers={"Authorization": "Bearer token123"},
                  user="alice")
    resp = auth.process(req)
    print(f"  Response: {resp}")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"

    # --- Test 2: Unauthenticated request blocked ---
    print("\n[Test 2] No Authorization header — should get 401")
    req2 = Request("GET", "/users/alice", user="eve")
    resp2 = auth.process(req2)
    print(f"  Response: {resp2}")
    assert resp2.status_code == 401, f"Expected 401, got {resp2.status_code}"

    # --- Test 3: POST creates data ---
    print("\n[Test 3] POST request creates data")
    req3 = Request("POST", "/users/bob",
                   headers={"Authorization": "Bearer token123"},
                   body="name=Bob,email=bob@example.com",
                   user="alice")
    resp3 = auth.process(req3)
    print(f"  Response: {resp3}")
    assert resp3.status_code == 201, f"Expected 201, got {resp3.status_code}"
    assert "/users/bob" in data, "Data should be stored"

    # --- Test 4: DELETE removes data ---
    print("\n[Test 4] DELETE request removes data")
    req4 = Request("DELETE", "/users/bob",
                   headers={"Authorization": "Bearer token123"},
                   user="alice")
    resp4 = auth.process(req4)
    print(f"  Response: {resp4}")
    assert resp4.status_code == 200, f"Expected 200, got {resp4.status_code}"

    # --- Test 5: Undo the DELETE ---
    print("\n[Test 5] Undo the last command (the DELETE)")
    print(f"  Data before undo: {data}")
    cmd_log.undo_last()
    print(f"  Data after undo:  {data}")
    assert "/users/bob" in data, "Undo should restore the deleted data"

    # --- Test 6: Rate limiting ---
    print("\n[Test 6] Rate limiting — user 'charlie' makes 4 requests (limit=3)")
    auth2, rate2, log_mw2, handler2, data2, cmd_log2 = build_pipeline(max_requests=3)
    responses = []
    for i in range(4):
        r = Request("GET", f"/items/{i}",
                    headers={"Authorization": "Bearer token"},
                    user="charlie")
        responses.append(auth2.process(r))
    status_codes = [r.status_code for r in responses]
    print(f"  Status codes for 4 requests: {status_codes}")
    assert status_codes[:3] == [200, 200, 200], "First 3 should succeed"
    assert status_codes[3] == 429, "4th should be rate-limited"

    # --- Test 7: Unsupported HTTP method ---
    print("\n[Test 7] PATCH method — not registered, should return 405")
    req7 = Request("PATCH", "/data",
                   headers={"Authorization": "Bearer token"},
                   user="alice")
    resp7 = auth.process(req7)
    print(f"  Response: {resp7}")
    assert resp7.status_code == 405, f"Expected 405, got {resp7.status_code}"

    # --- Test 8: Command history ---
    print("\n[Test 8] Command history log")
    cmd_log.print_history()

    # --- Test 9: Access log ---
    print("\n[Test 9] Access log from LoggingMiddleware")
    log_mw.print_log()

    # --- Test 10: Multiple users, independent rate limits ---
    print("\n[Test 10] Two users each make 3 requests (limit=3) — both succeed")
    auth3, _, _, _, _, _ = build_pipeline(max_requests=3)
    all_ok = True
    for user in ["user_x", "user_y"]:
        for i in range(3):
            r = Request("GET", f"/items/{i}",
                        headers={"Authorization": "Bearer token"},
                        user=user)
            resp = auth3.process(r)
            if resp.status_code != 200:
                all_ok = False
                print(f"  FAIL: {user} request {i+1} got {resp.status_code}")
    if all_ok:
        print("  All 6 requests succeeded (3 per user, independent limits)")

    print("\n" + "=" * 65)
    print("  All tests complete. Review the output above.")
    print("=" * 65)
