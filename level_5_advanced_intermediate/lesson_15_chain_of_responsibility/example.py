"""
============================================================
CHAIN OF RESPONSIBILITY PATTERN — Customer Support System
============================================================

WHAT IS THE CHAIN OF RESPONSIBILITY PATTERN?
----------------------------------------------
Imagine a customer support line. When you call, you first reach an
automated bot. If the bot can't help, your call is PASSED to a junior
agent. If the junior agent can't help, it's PASSED to a senior agent.
If even they can't help, it goes to a manager.

Each step in the chain has a CHANCE to handle your request.
If it can handle it: DONE — the request never travels further.
If it can't: PASS the request to the next handler.

This is the Chain of Responsibility pattern.

THE PROBLEM this pattern solves:
  Without the chain, you might have a giant if/elif block:
      if severity <= 2:     bot_handler(ticket)
      elif severity <= 5:   junior_handler(ticket)
      elif severity <= 8:   senior_handler(ticket)
      else:                 manager_handler(ticket)

  Problems with this:
  - All routing logic is in ONE place — hard to read, hard to change.
  - Adding a new tier (e.g. "TechSpecialist") means editing this block.
  - You can't reorder, add, or remove handlers at runtime.

THE SOLUTION — Chain of Responsibility:
  Each handler knows its OWN rules ("I handle severity 3-5").
  If a ticket doesn't match, the handler calls super().handle() to
  pass it along the chain automatically.

  Adding a new tier = create a new class + insert it in the chain.
  Zero changes to the existing handler classes!

REAL-WORLD ANALOGY — Customer Support:
  Level 1: Bot (automated FAQ, password resets)
  Level 2: Junior Agent (account issues, billing)
  Level 3: Senior Agent (complaints, complex issues)
  Level 4: Manager (legal, executive escalations)

  Each level has a RANGE of issues they can handle.
  Issues outside their range get passed UP the chain.

THE THREE ROLES in this pattern:
  1. Handler Interface  (SupportHandler)  — defines handle() and set_next()
  2. Concrete Handlers  (BotHandler, JuniorAgentHandler, etc.)
                        — each handles its severity range, passes others along
  3. Client             (the demo code)   — builds the chain, submits tickets

HOW THE CHAIN IS BUILT:
  bot.set_next(junior).set_next(senior).set_next(manager)

  This reads: "after bot, send to junior; after junior, send to senior;
  after senior, send to manager."

  set_next() returns the handler you just set, so you can chain the calls.
  The client only holds a reference to the FIRST handler (bot).
  All the "pass along" logic is automatic.

HOW REQUESTS TRAVEL:
  ticket → bot (severity > 2? pass) → junior (severity > 5? pass) →
  senior (severity > 8? pass) → manager (handles everything)

ADDING/REMOVING HANDLERS DYNAMICALLY:
  Because the chain is just linked handler objects, you can:
  - Insert a new handler anywhere: bot → specialist (new!) → junior
  - Remove a handler: rebuild the chain without it
  - Reorder handlers: connect them in a different sequence
  All without changing any existing handler code.
============================================================
"""

# 'from __future__ import annotations' allows using class names in type hints
# before they are defined. Without this, 'Optional[SupportHandler]' would
# fail because Python reads the file top-to-bottom and hasn't seen SupportHandler yet.
from __future__ import annotations

from abc import ABC, abstractmethod
# dataclass is a Python decorator that automatically creates __init__, __str__, etc.
from dataclasses import dataclass
# Optional means "this value might be None"
from typing import Optional


# ===========================================================================
# REQUEST OBJECT — represents a customer support ticket
# ===========================================================================

# NOTE FOR BEGINNERS: @dataclass is a decorator that automatically generates
# common methods like __init__ and __repr__ for the class.
# Without @dataclass, you would write:
#     def __init__(self, ticket_id, customer, issue, severity):
#         self.ticket_id = ticket_id
#         self.customer = customer
#         ... etc
# @dataclass does all of that for you automatically!

@dataclass
class SupportTicket:
    """
    The REQUEST OBJECT — wraps all information about a customer issue.

    This object travels DOWN THE CHAIN until a handler claims it.
    Each handler inspects the 'severity' to decide whether to handle it.

    severity is a number from 1 to 10:
      1-2:  Trivial (FAQ, "where is the login page?")
      3-5:  Moderate (billing, account access)
      6-8:  Serious (complaints, broken products)
      9-10: Critical (legal threats, major outages)
    """
    ticket_id : str
    customer  : str
    issue     : str
    severity  : int   # 1 (trivial) to 10 (critical / legal)

    def __str__(self) -> str:
        """
        Python calls this when you use print(ticket) or str(ticket).
        Returns a formatted one-line summary of the ticket.
        """
        return (
            f"Ticket #{self.ticket_id} | Customer: {self.customer} | "
            f"Severity: {self.severity}/10 | Issue: '{self.issue}'"
        )


# ===========================================================================
# ABSTRACT HANDLER — the blueprint for all handlers in the chain
# ===========================================================================

class SupportHandler(ABC):
    """
    The ABSTRACT HANDLER — the blueprint that all concrete handlers follow.

    TWO KEY METHODS:
    1. set_next(handler): Link the next handler in the chain.
       Returns that handler so calls can be chained:
           bot.set_next(junior).set_next(senior).set_next(manager)

    2. handle(ticket): Process the ticket OR pass it to the next handler.
       Concrete classes OVERRIDE this to add their own logic.
       If they can't handle the ticket, they call super().handle(ticket)
       to pass it down the chain.

    DEFAULT handle() BEHAVIOR:
    If no concrete class overrides handle() (unusual), the base behavior is:
    - If there's a next handler: pass to it.
    - If there's NO next handler: print a warning (ticket fell through the chain).

    Concrete handlers call super().handle(ticket) to INVOKE this base behavior
    when they cannot handle the ticket themselves.
    """

    def __init__(self, name: str) -> None:
        self._name: str = name

        # _next holds the reference to the NEXT handler in the chain.
        # It starts as None (no next handler yet).
        # Optional[SupportHandler] means "either a SupportHandler or None."
        self._next: Optional[SupportHandler] = None

    def set_next(self, handler: SupportHandler) -> SupportHandler:
        """
        Link the next handler and return it (for chaining).

        EXAMPLE — building the chain:
            bot.set_next(junior).set_next(senior).set_next(manager)

        Step by step:
            step 1: bot.set_next(junior) → sets bot._next = junior, returns junior
            step 2: junior.set_next(senior) → called on junior (from step 1's return value)
                    sets junior._next = senior, returns senior
            step 3: senior.set_next(manager) → sets senior._next = manager, returns manager

        Result: bot → junior → senior → manager

        WHY return the handler?
        So the caller can immediately call set_next() on the returned value.
        Without this, you would write:
            bot.set_next(junior)
            junior.set_next(senior)
            senior.set_next(manager)
        Both approaches work — returning self just enables the chaining syntax.
        """
        self._next = handler
        return handler  # KEY: returning the handler enables chaining

    def handle(self, ticket: SupportTicket) -> None:
        """
        DEFAULT behavior: pass the ticket to the next handler.

        Concrete handlers call super().handle(ticket) when they
        determine they can't handle the ticket. This triggers THIS method,
        which passes it along to self._next.

        If self._next is None (no next handler exists), the ticket has
        reached the END of the chain without being handled.
        """
        if self._next:
            # Pass to the next handler in the chain.
            self._next.handle(ticket)
        else:
            # Ticket reached the end with no handler — emergency escalation.
            print(
                f"  !! Ticket #{ticket.ticket_id} reached end of chain "
                f"unhandled — escalating to emergency line !!"
            )

    @property
    def name(self) -> str:
        """
        A property that exposes the handler's name.

        NOTE FOR BEGINNERS: @property makes a method act like an attribute.
        Without @property, you would write handler.name() (with parentheses).
        With @property, you write handler.name (no parentheses needed).
        It is just a stylistic convenience for "read-only" attributes.
        """
        return self._name

    def __str__(self) -> str:
        return self._name


# ===========================================================================
# CONCRETE HANDLERS — each handles a specific severity range
# ===========================================================================

class BotHandler(SupportHandler):
    """
    HANDLER: Automated bot — handles trivial tickets (severity 1-2).

    For severity 1-2: Resolved automatically with an FAQ link.
    For severity 3+: Cannot handle → call super().handle() to pass along the chain.

    The Bot never sees tickets escalated past it — they are handled at
    higher levels without the Bot needing to know about those levels.
    """

    # Class-level constant — shared by all BotHandler instances.
    # Using a named constant (MAX_SEVERITY = 2) instead of a "magic number"
    # (writing 2 directly in the code) makes the code more readable and
    # easier to change: update MAX_SEVERITY in ONE place, not everywhere.
    MAX_SEVERITY = 2

    def __init__(self) -> None:
        # Call the PARENT class's __init__ with the bot's name.
        # NOTE FOR BEGINNERS: super().__init__(...) calls the parent class's
        # constructor. Without it, self._name and self._next would not be set up.
        # Always call super().__init__() in a subclass constructor!
        super().__init__("SupportBot")

    def handle(self, ticket: SupportTicket) -> None:
        """
        Handle if severity is within our range, otherwise escalate.

        KEY PATTERN:
        - 'if ticket.severity <= self.MAX_SEVERITY' → handle it ourselves (stop here!)
        - 'else' → call super().handle(ticket) to pass it along the chain
        """
        if ticket.severity <= self.MAX_SEVERITY:
            # We CAN handle this! Resolve it and stop — do NOT call super().handle().
            print(
                f"  [{self.name}] Resolved ticket #{ticket.ticket_id} automatically. "
                f"Sent FAQ link to {ticket.customer}."
            )
            # Note: no call to super().handle() here — the chain stops at the bot.
        else:
            # We CANNOT handle this severity — pass it up the chain.
            print(
                f"  [{self.name}] Severity {ticket.severity} exceeds my limit "
                f"({self.MAX_SEVERITY}). Escalating..."
            )
            super().handle(ticket)  # calls SupportHandler.handle() which sends to self._next


class JuniorAgentHandler(SupportHandler):
    """
    HANDLER: Junior agent — handles moderate tickets (severity 3-5).

    Typical issues: billing questions, account problems, subscription changes.
    Expected resolution time: 2-4 hours.

    For severity 3-5: handles it.
    For severity < 3 or > 5: passes to next handler.
    (In practice, severity < 3 would have been handled by the Bot already,
    so this mainly handles the "severity > 5" escalation case.)
    """

    MIN_SEVERITY = 3
    MAX_SEVERITY = 5

    def __init__(self, agent_name: str = "Alex") -> None:
        # 'agent_name: str = "Alex"' is a default parameter.
        # If you call JuniorAgentHandler() with no argument, agent_name defaults to "Alex".
        # If you call JuniorAgentHandler("Sam"), agent_name is "Sam".
        super().__init__(f"JuniorAgent({agent_name})")
        self.agent_name = agent_name

    def handle(self, ticket: SupportTicket) -> None:
        if self.MIN_SEVERITY <= ticket.severity <= self.MAX_SEVERITY:
            # Severity is in our range — handle it.
            print(
                f"  [{self.name}] {self.agent_name} is handling ticket "
                f"#{ticket.ticket_id} for {ticket.customer}. "
                f"Expected resolution: 2-4 hours."
            )
        else:
            # Severity is outside our range — escalate.
            print(
                f"  [{self.name}] Severity {ticket.severity} is outside my range "
                f"({self.MIN_SEVERITY}-{self.MAX_SEVERITY}). Escalating..."
            )
            super().handle(ticket)  # pass to the next handler


class SeniorAgentHandler(SupportHandler):
    """
    HANDLER: Senior agent — handles serious tickets (severity 6-8).

    Typical issues: broken products, threats of negative reviews, complex complaints.
    These need personal attention from an experienced agent.

    For severity 6-8: handles it.
    For severity 9-10: escalates to manager.
    """

    MIN_SEVERITY = 6
    MAX_SEVERITY = 8

    def __init__(self, agent_name: str = "Jordan") -> None:
        super().__init__(f"SeniorAgent({agent_name})")
        self.agent_name = agent_name

    def handle(self, ticket: SupportTicket) -> None:
        if self.MIN_SEVERITY <= ticket.severity <= self.MAX_SEVERITY:
            # Handle the serious complaint personally.
            print(
                f"  [{self.name}] {self.agent_name} is personally handling "
                f"ticket #{ticket.ticket_id}. Priority case for {ticket.customer}."
            )
        else:
            # Severity 9-10 — too critical, escalate to management.
            print(
                f"  [{self.name}] This ticket requires management. Escalating..."
            )
            super().handle(ticket)


class ManagerHandler(SupportHandler):
    """
    HANDLER: Manager — handles critical tickets (severity 9-10) AND anything
    that somehow falls through all other handlers.

    This is the LAST HANDLER in the chain. It should handle EVERYTHING
    that reaches it, unconditionally.

    KEY DIFFERENCE from other handlers:
    Other handlers check severity and may pass along.
    The Manager NEVER calls super().handle() — they always handle the ticket.
    The chain STOPS HERE.

    WHY? Because the Manager is the "backstop." If a ticket reaches them,
    it means no previous handler claimed it. The Manager must take responsibility
    for everything at this point, no matter what it is.
    """

    def __init__(self, manager_name: str = "Sam") -> None:
        super().__init__(f"Manager({manager_name})")
        self.manager_name = manager_name

    def handle(self, ticket: SupportTicket) -> None:
        """
        Handle the ticket unconditionally. NO escalation.

        Note: We deliberately do NOT call super().handle() here.
        This handler always handles whatever arrives — it is the final stop.
        """
        print(
            f"  [{self.name}] ESCALATED TO MANAGEMENT. "
            f"{self.manager_name} is personally reviewing ticket "
            f"#{ticket.ticket_id} for {ticket.customer}. "
            f"Response within 1 hour guaranteed."
        )
        # No super().handle() — the chain stops here intentionally.


# ===========================================================================
# CHAIN FACTORY — a helper function that builds the standard support chain
# ===========================================================================

def build_support_chain() -> SupportHandler:
    """
    Build the standard 4-tier support chain and return the FIRST handler.

    Chain: Bot → Junior → Senior → Manager

    IMPORTANT: We only return the FIRST handler (bot).
    The client code ONLY needs a reference to the entry point.
    The rest of the chain is connected internally via set_next().
    The client doesn't need to know about Junior, Senior, or Manager —
    it just hands every ticket to 'bot' and the chain takes care of the rest.
    """
    bot    = BotHandler()
    junior = JuniorAgentHandler("Alex")
    senior = SeniorAgentHandler("Jordan")
    manager = ManagerHandler("Sam")

    # Build the chain using fluent method chaining:
    # bot.set_next(junior) → returns junior
    # .set_next(senior)    → called on junior, returns senior
    # .set_next(manager)   → called on senior, returns manager
    bot.set_next(junior).set_next(senior).set_next(manager)

    # Return only the ENTRY POINT — the client sends all tickets to 'bot'.
    return bot


# ===========================================================================
# DEMO — route tickets through the chain and show dynamic modification
# ===========================================================================

def separator(title: str) -> None:
    """Print a visual separator."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


if __name__ == "__main__":

    # Build the chain — returns the first handler (bot).
    chain = build_support_chain()

    separator("Routing support tickets through the chain")

    # Create a variety of tickets at every severity level.
    tickets = [
        SupportTicket("001", "Alice",  "Can't find the FAQ page",                severity=1),
        SupportTicket("002", "Bob",    "How do I reset my password?",             severity=2),
        SupportTicket("003", "Carol",  "Charged twice for my subscription",       severity=4),
        SupportTicket("004", "Dave",   "Cannot access my account for 3 days",     severity=5),
        SupportTicket("005", "Eve",    "Product completely broken, demand refund", severity=7),
        SupportTicket("006", "Frank",  "Threatening to post negative reviews",     severity=8),
        SupportTicket("007", "Grace",  "Filing a formal legal complaint",          severity=9),
        SupportTicket("008", "Heidi",  "Contacting consumer protection agency",    severity=10),
    ]

    for ticket in tickets:
        print(f"\n  Incoming: {ticket}")
        chain.handle(ticket)
        # chain is the bot (first handler).
        # Internally, it decides: "can I handle this? if not, pass to junior."
        # The client (this loop) doesn't care about that logic — it just calls handle().

    # ------------------------------------------------------------------
    # DYNAMIC CHAIN MODIFICATION — add a new handler tier at runtime.
    # KEY: No existing classes are modified. A new class is ADDED.
    # This is the Open/Closed Principle in action.
    # ------------------------------------------------------------------
    separator("Dynamic chain modification — adding a Specialist tier")

    # Define a brand new handler class INLINE (inside the if __name__ block).
    # This shows you can create new handlers without changing any existing code.
    class SpecialistHandler(SupportHandler):
        """
        A NEW handler added AFTER all original code was written.
        Handles severity 6-7 (technical issues).
        Severity 8 is still passed to senior (not this specialist's domain).

        Adding this requires:
        1. This new class (below) — no changes to existing classes.
        2. Inserting it in the chain (below) — just re-linking.
        """
        def __init__(self) -> None:
            super().__init__("TechSpecialist")

        def handle(self, ticket: SupportTicket) -> None:
            # Handles severity 6-7 (technical issues)
            # Severity 8 still goes to senior (different type of problem)
            if 6 <= ticket.severity <= 7:
                print(
                    f"  [{self.name}] Technical specialist assigned to "
                    f"ticket #{ticket.ticket_id}."
                )
            else:
                # Pass to next handler (senior, who handles 8+, then manager)
                super().handle(ticket)

    # Rebuild the chain with the SpecialistHandler inserted between Junior and Senior.
    # OLD chain: Bot → Junior → Senior → Manager
    # NEW chain: Bot → Junior → Specialist → Senior → Manager
    bot2    = BotHandler()
    junior2 = JuniorAgentHandler("Alex")
    spec    = SpecialistHandler()
    senior2 = SeniorAgentHandler("Jordan")
    manager2 = ManagerHandler("Sam")

    bot2.set_next(junior2).set_next(spec).set_next(senior2).set_next(manager2)
    # bot2  → junior2 → spec → senior2 → manager2

    test_tickets = [
        SupportTicket("T01", "Ivy", "Complex technical bug in API", severity=6),
        # Expected: Junior can't handle (6 > 5) → passes to Specialist → Specialist handles (6 is 6-7)
        SupportTicket("T02", "Jan", "Service outage complaint",     severity=8),
        # Expected: Junior can't handle → Specialist can't handle (8 > 7) → Senior handles (8 is 6-8)
    ]

    for ticket in test_tickets:
        print(f"\n  Incoming: {ticket}")
        bot2.handle(ticket)

    # ------------------------------------------------------------------
    # EDGE CASE: What happens when a handler has no next in the chain?
    # The base class's handle() prints an "unhandled" warning.
    # ------------------------------------------------------------------
    separator("Empty chain — what happens when no next handler is set")

    # Create a lone junior handler with NO next handler set.
    lone_handler = JuniorAgentHandler("Solo")
    # lone_handler._next is None (default) — no set_next() was called.

    orphan_ticket = SupportTicket("X01", "Test", "Severity beyond lone handler", severity=9)
    # severity=9 is outside JuniorAgent range (3-5), so it will try to pass along.
    # But there is no next handler — super().handle() will reach the base class's
    # fallthrough behavior and print the "unhandled" warning.

    print(f"\n  Sending: {orphan_ticket}")
    lone_handler.handle(orphan_ticket)
    # Expected output: Junior escalates... then base class warns "reached end of chain"
