# Lesson 13: The State Pattern

## 1. The Problem

You are building a vending machine. The machine behaves differently depending on what situation it is in right now. When it has no coin inserted, pressing the "dispense" button should do nothing. When a coin has been inserted, pressing the button should give you a product. When it is out of stock, it should refuse coins entirely.

Here is the naive approach most beginners take:

```python
def press_button(self):
    if self.state == "no_coin":
        print("Insert a coin first!")
    elif self.state == "has_coin":
        self.state = "sold"
        self.dispense()
    elif self.state == "sold_out":
        print("Sorry, sold out!")
```

This works for three states. But what happens when you need to add a "maintenance mode" state? Or a "low stock warning" state? You must hunt through every single method — `insert_coin`, `eject_coin`, `press_button`, `dispense` — and add a new `elif` branch to each one. Miss one branch and you have a subtle bug. The methods grow enormous. New team members are afraid to touch them.

This is the problem the State pattern solves.

---

## 2. The Analogy

Think about a physical vending machine. The machine is always in exactly one mode at a time:

- **Waiting for money:** The dispense button is physically locked. Pressing it does nothing.
- **Money inserted:** The dispense button is now active. Pressing it releases a product.
- **Dispensing:** The machine is busy. No input is accepted until it finishes.
- **Sold out:** The coin slot is blocked. The machine cannot accept coins at all.

The *machine itself* does not change — it still has the same buttons and slots. What changes is the *current mode*, and each mode has its own rules. The State pattern captures this idea in code.

---

## 3. The Pattern

The State pattern lets an object change its behavior when its internal state changes. The object appears to change its class because it delegates all behavior to a state object.

**Participants:**
- **Context** — the main object (the vending machine). Holds a reference to a state object and delegates work to it.
- **State (abstract)** — defines the interface all concrete states must implement.
- **Concrete States** — each class represents one specific state and implements the full behavior for that state.

```
          +---------------------+
          |     VendingMachine  |  <--- Context
          |---------------------|
          | - state: State      |
          | + insert_coin()     |----> delegates to self.state.insert_coin()
          | + eject_coin()      |----> delegates to self.state.eject_coin()
          | + press_button()    |----> delegates to self.state.press_button()
          +---------------------+
                   |
                   | holds reference to
                   v
          +-------------------+
          |   State (ABC)     |  <--- Abstract base
          |-------------------|
          | + insert_coin()   |
          | + eject_coin()    |
          | + press_button()  |
          | + dispense()      |
          +-------------------+
                 / | \ \
                /  |  \ \
               v   v   v  v
         NoCoin HasCoin Sold SoldOut
          State  State  State  State
```

**Key insight:** When the machine needs to transition from one state to another, the state object itself calls `machine.set_state(new_state)`. The state controls the transitions.

---

## 4. The Code

Open `example.py` to follow along.

**Step 1 — The abstract State base class** defines four methods every state must implement: `insert_coin`, `eject_coin`, `press_button`, and `dispense`. Using `ABC` and `@abstractmethod` ensures no concrete state can forget one of these.

**Step 2 — NoCoinState** is the resting state. It accepts a coin (and transitions to `HasCoinState`), rejects eject (nothing to eject), and rejects button presses.

**Step 3 — HasCoinState** has a coin. It rejects extra coins, allows ejecting (back to `NoCoinState`), and allows the button press. When the button is pressed, it checks if stock remains — if so, transitions to `SoldState`; if not, to `SoldOutState`.

**Step 4 — SoldState** represents the brief dispensing moment. It transitions immediately back to `NoCoinState` (or `SoldOutState` if the last item was just taken).

**Step 5 — SoldOutState** blocks everything. It does not accept coins and explains why.

**Step 6 — VendingMachine (the Context)** simply holds a `current_state` attribute and routes every public method call to `self.current_state.some_method(self)`. Adding a new state never requires changing this class.

Notice how each state class is short, focused, and easy to understand on its own. Adding a "MaintenanceState" later means writing one new class — nothing else changes.

---

## 5. Common Mistakes

**Mistake 1 — Storing state as a string instead of an object.**
Beginners often write `self.state = "no_coin"` and use `if self.state == "no_coin":` everywhere. This recreates the original problem. The whole point is that each state is an *object* with its own methods, not a label you check against.

**Mistake 2 — Putting transition logic in the Context.**
If your `VendingMachine` class has lines like `if self.state == HasCoinState and items > 0: self.state = SoldState`, you have broken the pattern. State objects own the transition logic. The context just delegates.

**Mistake 3 — Creating new state objects on every transition.**
Some beginners write `self.machine.set_state(NoCoinState())` inside state methods, creating a fresh object every time. This wastes memory and loses any state-specific data. Create your state objects once (in the machine's `__init__`) and reuse them by reference.

---

## 6. When NOT to Use It

**When you only have two states.** A boolean flag `is_logged_in` is simpler than two state classes. Reach for State when you have three or more states with meaningfully different behavior.

**When states are data, not behavior.** If "red", "green", and "blue" are just display choices with no behavioral differences, use an enum or a dictionary — not the State pattern.

**When transitions are trivial.** If every state does the same thing except one small difference, a strategy or a simple lookup table is cleaner. State shines when behaviors are *substantially* different across states.

---

## 7. The Exercise

Open `exercise.py` for your mini-project challenge.

You will build a **TrafficLight** system that combines the State pattern with the Observer pattern. The traffic light cycles through `GreenState`, `YellowState`, and `RedState`, each with a `display()` method, a `next()` transition, and a `handle_emergency()` that forces a jump to red. You will also implement a `PedestrianCrossingState` that can be triggered from Green. Registered observers (displays) are notified on every state change.

This is a real scenario: city traffic systems use exactly this architecture — state machines combined with notification systems — to manage lights at intersections.

---

## 8. Interview Corner

**Q1: What is the difference between the State pattern and a simple flag or enum?**

A: An enum or flag tells you *what* state you are in, but you still need `if/elif` logic scattered across your methods to act on it. The State pattern encapsulates *behavior* — each state knows what to do, so no conditionals are needed in the context. The context just delegates. Adding a new state means adding a new class, not editing existing code (open/closed principle).

**Q2: How does State differ from Strategy?**

A: They look structurally similar (both use composition with an interchangeable object), but the intent differs. Strategy swaps algorithms at the caller's discretion — the context usually does not care which strategy it has. State changes behavior based on internal condition, and state objects themselves drive the transitions. With Strategy, you rarely have strategy objects calling `context.set_strategy(other_strategy)`. With State, that is normal.

**Q3: Can states share transitions? What if ten states all go to an "Error" state on exception?**

A: Yes. Two approaches work well. First, define a base concrete class (not the abstract one) that implements common transitions with default behavior, and let most states inherit from it — only overriding what differs. Second, keep a mapping of `(current_state, event) -> next_state` in the context itself, which works well when the transition table is regular and data-driven. Many production state machines use the table approach for clarity.
