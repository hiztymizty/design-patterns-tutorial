"""
============================================================
STATE PATTERN — Vending Machine
============================================================

WHAT IS THE STATE PATTERN?
----------------------------
Imagine a vending machine. Its behavior depends entirely on its current SITUATION:
  - If no coin is inserted: pressing the button does nothing.
  - If a coin IS inserted: pressing the button dispenses an item.
  - If it's sold out: it rejects coins.

The machine's actions change based on its STATE (current situation).

THE PROBLEM this pattern solves:
  Without State pattern, you would write the vending machine like this:
      def press_button(self):
          if self.state == "no_coin":
              print("Insert a coin first")
          elif self.state == "has_coin":
              self.dispense()
          elif self.state == "sold_out":
              print("Machine is empty")
          elif self.state == "dispensing":
              print("Please wait")

  This gets unwieldy fast. With 4 states and 4 actions, you have
  16 if/elif combinations. With 6 states and 5 actions = 30 combinations!
  Adding a new state means finding every single if/elif block and adding a new branch.

THE SOLUTION — State pattern:
  Give each STATE its own class. Each state class implements ALL actions.
  The machine simply delegates every action to the current state object:
      def press_button(self):
          self.current_state.press_button(self)
  No if/elif needed! Adding a new state just means adding a new class.

REAL-WORLD ANALOGY — Vending Machine:
  Think of the machine having a "mode indicator" light:
    - Red light (NoCoinState): "Insert coin."
    - Yellow light (HasCoinState): "Press button to select."
    - Green light (SoldState): "Dispensing..."
    - Dark/off (SoldOutState): "Out of stock."

  Each "mode" has completely different behavior for every button press.
  The State pattern models this by making each mode its own class.

THE THREE ROLES in this pattern:
  1. State Interface    (VendingMachineState) — defines what all states can do
  2. Concrete States    (NoCoinState, HasCoinState, SoldState, SoldOutState)
                        — each state's specific behavior
  3. Context            (VendingMachine) — holds the current state, delegates to it

HOW STATE TRANSITIONS WORK:
  When an action causes a state change (e.g. coin inserted → switch to HasCoinState),
  the state object calls machine.set_state(machine.has_coin_state).
  The machine then holds a reference to the new state, and all future actions
  are handled by the new state object.

  State objects don't create each other — they reference states that already
  exist as attributes of the machine. This avoids creating new objects constantly.
============================================================
"""

# ABC and abstractmethod create our "blueprint" for all state classes.
from abc import ABC, abstractmethod


# ===========================================================================
# ABSTRACT STATE — defines what ALL states must be able to handle
# ===========================================================================

class VendingMachineState(ABC):
    """
    The STATE INTERFACE — a blueprint that every concrete state must follow.

    Every state must implement these four actions:
      - insert_coin()  : what happens when a coin is inserted?
      - eject_coin()   : what happens when the coin return is pressed?
      - press_button() : what happens when the product button is pressed?
      - dispense()     : what happens during the dispensing process?

    The VendingMachine (Context) calls these methods on whatever state it
    currently holds, without knowing WHICH state it is. Each state's
    implementation handles the action appropriately for that situation.

    NOTE FOR BEGINNERS: The parameter 'machine: "VendingMachine"' is a
    FORWARD REFERENCE — we write VendingMachine in quotes because the
    VendingMachine class hasn't been defined yet when Python reads this line.
    The quotes tell Python: "look for this name later when you need it."
    """

    @abstractmethod
    def insert_coin(self, machine: "VendingMachine") -> None:
        """Handle a coin being inserted."""
        pass

    @abstractmethod
    def eject_coin(self, machine: "VendingMachine") -> None:
        """Handle the coin-return button being pressed."""
        pass

    @abstractmethod
    def press_button(self, machine: "VendingMachine") -> None:
        """Handle the product-select button being pressed."""
        pass

    @abstractmethod
    def dispense(self, machine: "VendingMachine") -> None:
        """Handle the actual dispensing of an item."""
        pass

    def __str__(self) -> str:
        """
        Return the name of this state class as a string.
        Used in status messages like "State change: NoCoinState --> HasCoinState".

        NOTE FOR BEGINNERS: __class__.__name__ is a built-in Python attribute
        that returns the name of the class as a string.
        NoCoinState().__class__.__name__ → "NoCoinState"
        This works automatically for ALL subclasses — no need to override it.
        """
        return self.__class__.__name__


# ===========================================================================
# CONCRETE STATES — each one represents a specific "mode" of the machine
# ===========================================================================

class NoCoinState(VendingMachineState):
    """
    STATE: No coin inserted. The machine is idle, waiting for a coin.

    This is the DEFAULT resting state of the machine.
    In this state:
    - insert_coin() → valid action → transition to HasCoinState
    - eject_coin()  → nothing to return, politely explain
    - press_button()→ not allowed yet, prompt for coin
    - dispense()    → can't dispense, nothing paid for
    """

    def insert_coin(self, machine: "VendingMachine") -> None:
        """
        A coin was inserted! Thank the customer and switch to HasCoinState.

        KEY INSIGHT — STATE TRANSITION:
        'machine.set_state(machine.has_coin_state)' changes the machine's
        current state. After this line, ALL future actions will be handled
        by HasCoinState instead of NoCoinState.

        Notice: we reference 'machine.has_coin_state' — a pre-created state
        object that lives on the machine. We don't create a new HasCoinState()
        here; we reuse the one that was created when the machine was initialized.
        This is more efficient.
        """
        print("  Coin inserted. Thank you!")
        machine.set_state(machine.has_coin_state)  # transition to next state

    def eject_coin(self, machine: "VendingMachine") -> None:
        """Can't return what was never inserted."""
        print("  No coin to return — you haven't inserted one.")
        # No state change — we stay in NoCoinState.

    def press_button(self, machine: "VendingMachine") -> None:
        """Button pressed without a coin — can't proceed."""
        print("  Please insert a coin first.")
        # No state change — we stay in NoCoinState.

    def dispense(self, machine: "VendingMachine") -> None:
        """Can't dispense without payment."""
        print("  Nothing to dispense — no coin inserted.")


class HasCoinState(VendingMachineState):
    """
    STATE: A coin has been inserted. Waiting for the customer to press the button.

    In this state:
    - insert_coin()  → rejected (one coin at a time)
    - eject_coin()   → return the coin → transition back to NoCoinState
    - press_button() → start dispensing → transition to SoldState
    - dispense()     → tell user to press the button first
    """

    def insert_coin(self, machine: "VendingMachine") -> None:
        """Machine only accepts one coin at a time — reject the second."""
        print("  A coin is already inserted. Only one coin accepted.")
        # No state change — stay in HasCoinState.
        # The new coin is implicitly rejected (not stored).

    def eject_coin(self, machine: "VendingMachine") -> None:
        """Customer changed their mind — return their coin."""
        print("  Coin returned.")
        machine.set_state(machine.no_coin_state)  # go back to waiting for a coin

    def press_button(self, machine: "VendingMachine") -> None:
        """
        Button pressed with a valid coin! Start dispensing.

        This action triggers TWO things:
        1. Transition to SoldState (we are now in the process of dispensing)
        2. Call machine.dispense() to actually give out the item.

        KEY: We transition to SoldState BEFORE calling dispense().
        That way, if anything happens during dispense(), the machine is
        already in the correct state (SoldState) to handle it.
        """
        print("  Button pressed!")
        machine.set_state(machine.sold_state)  # transition first...
        machine.dispense()                     # ...then trigger the dispensing
        # machine.dispense() will call self.current_state.dispense(machine)
        # which is now SoldState.dispense() because we just changed the state.

    def dispense(self, machine: "VendingMachine") -> None:
        """Dispense was called in the wrong order — guide the user."""
        print("  Press the button to dispense an item.")


class SoldState(VendingMachineState):
    """
    STATE: An item is being dispensed. The machine is busy.

    In this state, the machine is in the middle of delivering an item.
    Most actions are blocked because the machine is occupied.

    In this state:
    - insert_coin()  → wait, machine is busy
    - eject_coin()   → too late, already dispensing
    - press_button() → already dispensing, wait
    - dispense()     → do the actual work, then transition to next state
    """

    def insert_coin(self, machine: "VendingMachine") -> None:
        print("  Please wait — dispensing in progress.")

    def eject_coin(self, machine: "VendingMachine") -> None:
        print("  Too late — already dispensing!")

    def press_button(self, machine: "VendingMachine") -> None:
        print("  Already dispensing — please wait.")

    def dispense(self, machine: "VendingMachine") -> None:
        """
        THE CORE ACTION: actually release the item and decide the next state.

        This is the only state where dispense() does real work.

        After dispensing:
        - If items remain → go back to NoCoinState (ready for next customer)
        - If no items remain → go to SoldOutState (machine is empty)

        KEY: The SoldState class is responsible for this branching logic.
        The VendingMachine itself doesn't need any if/elif here —
        it just calls dispense() on the current state, and SoldState handles it.
        """
        # Ask the machine to physically release one item.
        # machine.release_item() decrements item_count and prints a message.
        machine.release_item()

        # After releasing, check if we have more stock.
        if machine.item_count > 0:
            # Still have items — return to idle, ready for next customer
            machine.set_state(machine.no_coin_state)
        else:
            # Last item just dispensed — mark the machine as sold out
            print("  ** Last item dispensed. Machine is now sold out. **")
            machine.set_state(machine.sold_out_state)


class SoldOutState(VendingMachineState):
    """
    STATE: The machine has no items left. It cannot accept any transactions.

    In this state, ALL actions are gracefully declined.
    The machine stays in SoldOutState until someone refills it
    (see VendingMachine.refill()).
    """

    def insert_coin(self, machine: "VendingMachine") -> None:
        """Politely reject coins — nothing to sell."""
        print("  Sorry, the machine is sold out. Coin not accepted.")
        # KEY: No state change. The coin is rejected (not stored).
        # The customer gets their money back implicitly.

    def eject_coin(self, machine: "VendingMachine") -> None:
        print("  No coin inserted and machine is sold out.")

    def press_button(self, machine: "VendingMachine") -> None:
        print("  Machine is sold out.")

    def dispense(self, machine: "VendingMachine") -> None:
        print("  Machine is sold out — nothing to dispense.")


# ===========================================================================
# CONTEXT — the VendingMachine itself
# ===========================================================================

class VendingMachine:
    """
    The CONTEXT — holds the current state and delegates ALL actions to it.

    KEY DESIGN PRINCIPLE:
    This class has ZERO if/elif blocks checking the current state.
    It simply passes every action to 'self.current_state' and lets
    the state object decide what to do.

    When you want to add new behavior (e.g. a "waiting for payment" state),
    you CREATE A NEW STATE CLASS — you do NOT change this class.

    WHY are all states created in __init__?
    All state objects are created ONCE when the machine starts up and stored
    as attributes (self.no_coin_state, self.has_coin_state, etc.).
    State transitions just update self.current_state to point to one of these
    pre-existing objects. This is more efficient than creating new state objects
    every time a transition happens.
    """

    def __init__(self, item_count: int) -> None:
        # --- Create all state objects ONCE ---
        # These are stored as attributes so state classes can reference them:
        #   machine.set_state(machine.has_coin_state)
        self.no_coin_state  = NoCoinState()
        self.has_coin_state = HasCoinState()
        self.sold_state     = SoldState()
        self.sold_out_state = SoldOutState()

        # --- Store the current stock level ---
        self.item_count = item_count

        # --- Set the STARTING state based on stock ---
        # If items are available → start ready to accept coins.
        # If empty from the start → start in sold out mode.
        # This is a conditional expression (ternary operator):
        #   value_if_true if condition else value_if_false
        self.current_state: VendingMachineState = (
            self.no_coin_state if item_count > 0 else self.sold_out_state
        )

    # -----------------------------------------------------------------------
    # State management
    # -----------------------------------------------------------------------

    def set_state(self, state: VendingMachineState) -> None:
        """
        Transition to a new state and announce the change.

        Called by state objects when they determine a transition should happen.
        For example, NoCoinState calls machine.set_state(machine.has_coin_state)
        when a coin is inserted.

        NOTE: The machine doesn't "know" anything about what triggered
        the transition — the state object handled that logic. The machine
        just updates its pointer to the new state.
        """
        print(f"  [State change: {self.current_state} --> {state}]")
        self.current_state = state

    # -----------------------------------------------------------------------
    # Public interface — ALL delegated to the current state object
    # -----------------------------------------------------------------------
    # These methods are what the "outside world" calls on the machine.
    # Each one just forwards the call to the current state.
    # The machine doesn't decide behavior — the current state does.

    def insert_coin(self) -> None:
        """Delegate 'insert coin' to the current state."""
        self.current_state.insert_coin(self)
        # 'self' passes the machine to the state so the state can:
        # 1. Read machine attributes (item_count)
        # 2. Call machine.set_state() to trigger a transition

    def eject_coin(self) -> None:
        """Delegate 'eject coin' to the current state."""
        self.current_state.eject_coin(self)

    def press_button(self) -> None:
        """Delegate 'press button' to the current state."""
        self.current_state.press_button(self)

    def dispense(self) -> None:
        """Delegate 'dispense' to the current state."""
        self.current_state.dispense(self)

    # -----------------------------------------------------------------------
    # Internal helpers called BY state objects
    # -----------------------------------------------------------------------

    def release_item(self) -> None:
        """
        Physically release one item from inventory.

        Called by SoldState.dispense() to do the actual work.
        This method lives on the machine (not the state) because it
        modifies machine data (item_count).
        """
        if self.item_count > 0:
            self.item_count -= 1  # decrement the item count by 1
            print(f"  *** Item dispensed! Items remaining: {self.item_count} ***")
        else:
            print("  No items to release!")

    # -----------------------------------------------------------------------
    # Utility methods
    # -----------------------------------------------------------------------

    def refill(self, count: int) -> None:
        """
        Restock the machine with 'count' more items.

        If the machine was sold out, refilling should transition it back
        to NoCoinState (ready to accept coins again).

        NOTE FOR BEGINNERS: isinstance(obj, ClassName) returns True if
        'obj' is an instance of 'ClassName' (or a subclass of it).
        We use it here to check: "are we currently in SoldOutState?"
        This is a rare case where checking the type is appropriate —
        we need different behavior when restocking from an empty machine.
        """
        self.item_count += count
        print(f"\n  [Refilled with {count} items. Total: {self.item_count}]")

        # Only switch state if we were sold out.
        # If we're in HasCoinState (unlikely but possible during maintenance),
        # we don't want to disrupt the ongoing transaction.
        if isinstance(self.current_state, SoldOutState):
            self.set_state(self.no_coin_state)

    def status(self) -> None:
        """Print a human-readable summary of the machine's current status."""
        print(f"\n  --- Machine Status ---")
        print(f"  Current state : {self.current_state}")
        # self.current_state calls __str__() on the state object,
        # which returns the class name (e.g. "NoCoinState").
        print(f"  Items in stock: {self.item_count}")
        print(f"  ----------------------")


# ===========================================================================
# DEMO — run the vending machine through several scenarios
# ===========================================================================

def separator(title: str) -> None:
    """Print a visual separator with a title. Just a helper for readable output."""
    print(f"\n{'='*55}")
    print(f"  {title}")
    print(f"{'='*55}")


if __name__ == "__main__":

    # Create the machine with 2 items in stock.
    # It will start in NoCoinState because item_count > 0.
    separator("Creating machine with 2 items")
    machine = VendingMachine(item_count=2)
    machine.status()

    # ------------------------------------------------------------------
    # SCENARIO 1: Normal purchase — the happy path.
    # Insert coin → press button → item dispensed.
    # ------------------------------------------------------------------
    separator("Scenario 1: Normal purchase")
    machine.insert_coin()   # NoCoinState handles this: moves to HasCoinState
    machine.press_button()  # HasCoinState handles this: moves to SoldState, triggers dispense
    # SoldState.dispense() releases item, then moves back to NoCoinState
    machine.status()

    # ------------------------------------------------------------------
    # SCENARIO 2: Try to press button without a coin.
    # The machine is in NoCoinState — pressing the button is blocked.
    # ------------------------------------------------------------------
    separator("Scenario 2: Try to press button without coin")
    machine.press_button()  # NoCoinState handles this: prints "insert a coin first"
    # State does NOT change — still NoCoinState.

    # ------------------------------------------------------------------
    # SCENARIO 3: Insert coin, then change your mind and get it back.
    # ------------------------------------------------------------------
    separator("Scenario 3: Insert coin, then eject it")
    machine.insert_coin()  # NoCoinState → HasCoinState
    machine.eject_coin()   # HasCoinState → returns coin → NoCoinState
    machine.status()

    # ------------------------------------------------------------------
    # SCENARIO 4: Buy the last item.
    # After dispensing, the machine transitions to SoldOutState.
    # ------------------------------------------------------------------
    separator("Scenario 4: Buy the last item")
    machine.insert_coin()   # NoCoinState → HasCoinState
    machine.press_button()  # HasCoinState → SoldState → SoldOutState (no items left!)
    machine.status()

    # ------------------------------------------------------------------
    # SCENARIO 5: Try to use a sold-out machine.
    # SoldOutState handles all actions gracefully.
    # ------------------------------------------------------------------
    separator("Scenario 5: Machine is sold out")
    machine.insert_coin()   # SoldOutState: "Sorry, sold out" — coin refused
    machine.press_button()  # SoldOutState: "Machine is sold out"

    # ------------------------------------------------------------------
    # SCENARIO 6: Refill the machine and buy again.
    # refill() adds items and transitions from SoldOutState back to NoCoinState.
    # ------------------------------------------------------------------
    separator("Scenario 6: Refill and buy again")
    machine.refill(3)       # adds 3 items; transitions SoldOutState → NoCoinState
    machine.status()
    machine.insert_coin()   # NoCoinState → HasCoinState
    machine.press_button()  # HasCoinState → SoldState → NoCoinState (items remain)
    machine.status()
