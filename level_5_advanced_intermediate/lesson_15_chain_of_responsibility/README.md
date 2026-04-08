# Lesson 15: The Chain of Responsibility Pattern

## 1. The Problem

You are building a customer support ticketing system. A new support ticket comes in. It might be a simple FAQ question that a chatbot can answer instantly. Or it might be a billing dispute that needs a human junior agent. Or a legal complaint that only a senior manager can resolve.

Without a pattern, you might write:

```python
def route_ticket(ticket):
    if ticket.severity <= 1:
        bot.handle(ticket)
    elif ticket.severity <= 3:
        junior_agent.handle(ticket)
    elif ticket.severity <= 7:
        senior_agent.handle(ticket)
    else:
        manager.handle(ticket)
```

This routing logic is centralized in one function that knows about every handler. When you add a new tier — say, a "specialist" between junior and senior — you edit this function. When you want to temporarily bypass the bot for maintenance, you edit this function. It grows into a sprawling conditional that is hard to test, hard to reorder, and breaks the open/closed principle.

Worse, each handler now depends on the routing function knowing about it. The handlers are not reusable — they cannot be plugged together in a different order for a different product.

---

## 2. The Analogy

Think about calling customer support. You call a number and get a voice-response bot. "Press 1 for billing, press 2 for technical support..." If the bot can resolve your issue, it does. If not, it says "Let me transfer you to an agent."

The agent picks up, listens to your issue. If they can handle it, they do. If it is too complex, they say "I'm going to escalate this to our specialist team."

The specialist tries. Still too complex? "I'm escalating this to management."

Each level tries to handle the request. If it cannot, it passes the request to the next level. The caller does not know in advance how many levels exist or which level will ultimately respond. The chain is transparent.

---

## 3. The Pattern

The Chain of Responsibility pattern passes a request along a chain of handlers. Each handler decides either to process the request or to pass it to the next handler in the chain.

```
  Request
    |
    v
+----------+    can't handle    +----------+    can't handle    +----------+
| BotHandler|-----------------> |JuniorAgent|-----------------> |SeniorAgent|
|           |                   |           |                   |           |
| handles   |                   | handles   |                   | handles   |
| severity  |                   | severity  |                   | severity  |
| 1-2       |                   | 3-5       |                   | 6-8       |
+----------+                    +----------+                    +----------+
                                                                      |
                                                              can't handle
                                                                      |
                                                                      v
                                                               +-----------+
                                                               |  Manager  |
                                                               |           |
                                                               | handles   |
                                                               | anything  |
                                                               +-----------+
```

**Participants:**
- **Handler (abstract)** — defines `set_next()` and `handle()`. Optionally implements default pass-through behavior.
- **Concrete Handlers** — each checks if it can handle the request. If yes, handles it. If no, calls `super().handle()` which passes to the next handler.
- **Client** — builds the chain by chaining handlers. Submits the request to the first handler in the chain.

**Key insight:** The client only talks to the first handler. The chain topology is an implementation detail. You can reorder, add, or remove handlers without changing the client code.

---

## 4. The Code

Open `example.py` to follow along.

**Step 1 — The abstract Handler** has two responsibilities: storing a reference to the `_next_handler`, and providing a default `handle()` that passes to the next handler if one exists. Concrete handlers call `super().handle(request)` when they cannot process a request, which automatically passes it along.

**Step 2 — BotHandler** checks if the ticket severity is 1 or 2. If so, it prints a canned response and returns. If not, it calls `super().handle(ticket)` to pass it forward.

**Step 3 — JuniorAgentHandler, SeniorAgentHandler, ManagerHandler** each handle progressively more severe tickets. The Manager is the last in the chain — it handles anything that reaches it.

**Step 4 — The chain is assembled in the demo** using the fluent `set_next()` interface: `bot.set_next(junior).set_next(senior).set_next(manager)`. This returns the next handler, enabling the chaining syntax.

**Step 5 — The client** submits tickets of varying severity to the front of the chain (`bot.handle(ticket)`) without knowing which handler will ultimately respond.

---

## 5. Common Mistakes

**Mistake 1 — Not calling `super().handle()` when skipping.**
If your handler cannot process a request and you simply `return` instead of calling `super().handle(request)`, the request is silently dropped. It never reaches the next handler. Always either handle the request *or* pass it along.

**Mistake 2 — Building the chain in the wrong order.**
`bot.set_next(manager).set_next(junior)` would route everything the bot cannot handle directly to the manager, skipping the junior agent entirely. Draw the chain on paper before coding it. The order matters.

**Mistake 3 — Making handlers too fine-grained.**
Beginners sometimes create a handler for every single condition. If you have ten handlers each handling one specific severity level, consider whether a single handler with a configurable range is clearer. The pattern is meant to give you flexibility, not to force you to write twenty tiny classes.

---

## 6. When NOT to Use It

**When every request must be handled by exactly one known handler.** If your routing logic is a simple table lookup (`severity 1 -> bot, severity 2 -> agent`), a dictionary mapping is simpler and more explicit than building a chain.

**When order of processing must be guaranteed.** Chain of Responsibility can be reordered by whoever assembles the chain. If the processing order is a hard business rule that must never change, make it explicit in a coordinator rather than relying on chain assembly order.

**When you need to know which handler responded.** The pattern typically does not return which level handled the request (though you can add this). If you need audit trails showing exactly who resolved every ticket, a more explicit dispatcher might be cleaner.

---

## 7. The Exercise

Open `exercise.py` for your mini-project challenge.

You will build a complete **Request Processing Pipeline** for a mini web framework combining **three patterns**: Chain of Responsibility (the middleware chain), Strategy (different request handlers for GET/POST/DELETE), and Command (each operation is logged as a reversible command). The pipeline includes `AuthenticationMiddleware`, `RateLimitMiddleware`, `LoggingMiddleware`, and a `RequestHandler` that uses Strategy to dispatch to the right operation. Every operation creates a `Command` object that can be logged and undone.

---

## 8. Interview Corner

**Q1: What is the difference between Chain of Responsibility and a simple list of handlers iterated in a loop?**

A: A loop calls every handler unconditionally. Chain of Responsibility gives each handler the *choice* to handle the request and stop propagation, or pass it along. This is the critical difference: with a chain, a handler can short-circuit the rest of the chain (e.g., an auth handler that returns a 401 immediately, never reaching the business logic). With a loop, you need explicit flags like `handled = True; break`, which is essentially reimplementing the pattern manually.

**Q2: How do middleware systems in web frameworks (Django, Express.js) relate to this pattern?**

A: They are a direct application of Chain of Responsibility. In Django, the `MIDDLEWARE` setting in settings.py defines the chain. Each middleware can process the request, modify it, or short-circuit (return a response immediately without calling the next middleware). Authentication middleware, CSRF middleware, and session middleware all sit in this chain. The request object flows through each one in order on the way in, and in reverse order on the way out — a "double-pass" variant of the pattern.

**Q3: Can a handler appear multiple times in a chain? What about cycles?**

A: Technically nothing prevents it in most implementations. A handler appearing twice means a request might be processed twice if it reaches that handler again. Cycles (A -> B -> A) cause infinite loops and stack overflows. In practice, you guard against this by assembling the chain carefully and documenting that the same instance should not be added twice. Some frameworks use middleware registration systems that detect duplicates. In security-sensitive pipelines (like authentication middleware), accidentally allowing a handler to be skipped or called twice is a critical bug — always test chain assembly separately from handler logic.
