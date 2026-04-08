"""
============================================================
SOLUTION: Traffic Light System — State Pattern + Observer Pattern
============================================================

WHAT THIS FILE DEMONSTRATES:
  Two design patterns working TOGETHER:

  1. STATE PATTERN:
     A traffic light that changes behavior based on its current signal:
     - GreenState         : vehicles go, pedestrian crossing available
     - YellowState        : slow down, transitioning to red
     - RedState           : stop, ready to transition to green
     - PedestrianCrossingState : special state for pedestrians to cross

     Each state knows what to do for: display(), next(), handle_emergency(),
     and request_pedestrian(). The light just delegates to current state.

  2. OBSERVER PATTERN (bonus):
     Multiple "displays" watch the traffic light and get notified on every
     state change. ConsoleDisplay prints to screen. LoggerDisplay logs to memory.
     Adding a new observer (e.g. LedSignDisplay) requires zero changes
     to the TrafficLight or state classes.

HOW THE TWO PATTERNS CONNECT:
  The Traffic Light is the CONTEXT (State pattern) AND the SUBJECT (Observer pattern).
  When a state transition happens (set_state()), the light:
    1. Updates self.current_state (State pattern)
    2. Calls notify_observers() to alert all watchers (Observer pattern)

COMPARISON TO VENDING MACHINE:
  Vending Machine example  →  Traffic Light example
  NoCoinState / HasCoinState → GreenState / RedState / etc.
  insert_coin() / press_button() → next() / handle_emergency() / request_pedestrian()
  machine.set_state()       → light.set_state()
  (no observers)            → ConsoleDisplay, LoggerDisplay (Observer pattern added!)

NOTE FOR BEGINNERS: Observer Pattern summary
  - Subject (TrafficLight): maintains a list of observers, notifies them on changes
  - Observer (TrafficDisplay): gets called with state_name and message on each update
  - Loose coupling: the TrafficLight doesn't know WHAT TYPE of display is watching,
    only that it implements TrafficDisplay.update(). Add/remove observers at any time.
============================================================
"""

from abc import ABC, abstractmethod
# List is a type hint helper — List[str] means "a list that contains strings"
from typing import List


# ===========================================================================
# OBSERVER INTERFACE AND CONCRETE OBSERVERS
# (Observer Pattern — the "watching" part of this system)
# ===========================================================================

class TrafficDisplay(ABC):
    """
    OBSERVER INTERFACE — all displays must implement update().

    When the TrafficLight changes state, it calls update() on every
    registered observer. What each observer DOES with that information
    is entirely up to it — the light doesn't care.

    This is the OBSERVER PATTERN contract:
    "I promise to implement update() so I can be notified of changes."
    """

    @abstractmethod
    def update(self, state_name: str, message: str) -> None:
        """
        Called by the TrafficLight when its state changes.

        state_name: the name of the new state (e.g. "RedState")
        message: a human-readable description of what happened
        """
        pass


class ConsoleDisplay(TrafficDisplay):
    """
    CONCRETE OBSERVER — prints every state change to the console.

    Multiple ConsoleDisplays can be registered. Each has its own ID
    so you can tell them apart in the output (e.g. "Display-A", "Display-B").
    This simulates multiple screens at an intersection showing the same signal.
    """

    def __init__(self, display_id: str) -> None:
        # Store a unique ID for this display instance.
        self.display_id = display_id

    def update(self, state_name: str, message: str) -> None:
        """
        Print the state change notification with the display's ID prefix.

        :<30 in the f-string means: left-align this value in a field 30 chars wide.
        This keeps the columns aligned even if state_name lengths vary.
        """
        print(f"  [{self.display_id}] {state_name:<30} — {message}")


class LoggerDisplay(TrafficDisplay):
    """
    CONCRETE OBSERVER — keeps a running log of every state change in memory.

    This observer doesn't print immediately — it stores each entry in a list.
    You can call print_history() later to dump the full log.

    Real-world use: audit log, debugging, analytics.
    """

    def __init__(self) -> None:
        # self.log is a list of strings — grows over time as events come in.
        self.log: List[str] = []
        # Track how many entries we have logged so far.
        self._entry_count = 0

    def update(self, state_name: str, message: str) -> None:
        """
        Record the state change in the log list.

        :02d means: format as integer, pad with zeros to at least 2 digits.
        1 → "01", 10 → "10", 100 → "100"
        """
        self._entry_count += 1
        entry = f"  #{self._entry_count:02d}  {state_name:<30}  {message}"
        self.log.append(entry)   # store for later retrieval
        print(f"  [Logger] recorded entry #{self._entry_count:02d}")

    def print_history(self) -> None:
        """Print all logged state changes in order."""
        if not self.log:
            print("  (log is empty)")
            return
        for entry in self.log:
            print(entry)


# ===========================================================================
# ABSTRACT STATE — defines what ALL traffic light states must implement
# ===========================================================================

class TrafficLightState(ABC):
    """
    The STATE INTERFACE — all traffic light states must implement these methods.

    Unlike the vending machine (4 methods), this state interface has 3 core
    methods PLUS one with a DEFAULT IMPLEMENTATION:

    - display()           → show the current light color and instructions
    - next()              → advance to the next state in normal sequence
    - handle_emergency()  → respond to an emergency vehicle (go red immediately)
    - request_pedestrian()→ handle a pedestrian crossing request
      (default: "not available" — only GreenState and PedestrianState override this)

    NOTE FOR BEGINNERS: Having a default implementation (not abstract) means
    subclasses don't HAVE to override it. If they don't, they get the default.
    Here, most states inherit the default "not available" message for pedestrian
    requests, and only GreenState overrides it with something meaningful.
    """

    @abstractmethod
    def display(self, light: "TrafficLight") -> None:
        """Show the current light color and driver instructions."""
        pass

    @abstractmethod
    def next(self, light: "TrafficLight") -> None:
        """Advance to the next state in the normal sequence (Green→Yellow→Red→Green)."""
        pass

    @abstractmethod
    def handle_emergency(self, light: "TrafficLight") -> None:
        """
        React to an emergency (ambulance, fire truck, etc.).
        Most states go to Red immediately. Red already holds.
        """
        pass

    def request_pedestrian(self, light: "TrafficLight") -> None:
        """
        DEFAULT implementation — pedestrian crossing not available in this state.

        This is NOT abstract, so subclasses that don't override it will use
        this default "not available" message. Only GreenState and
        PedestrianCrossingState need to provide different behavior.
        """
        print(f"  Pedestrian crossing not available in {self.__class__.__name__}.")

    def __str__(self) -> str:
        """Return the class name as a string for display purposes."""
        return self.__class__.__name__


# ===========================================================================
# CONCRETE STATES — each one is a specific traffic light signal
# ===========================================================================

class GreenState(TrafficLightState):
    """
    STATE: GREEN — vehicles may go, pedestrian crossing is available.

    Normal sequence: Green → Yellow
    Emergency: Green → Red (immediate)
    Pedestrian request: Green → PedestrianCrossingState (special detour)
    """

    def display(self, light: "TrafficLight") -> None:
        print("  TRAFFIC LIGHT >> GREEN  - Go!")

    def next(self, light: "TrafficLight") -> None:
        """Normal cycle: green time is over, slow traffic down."""
        light.set_state(light.yellow_state)

    def handle_emergency(self, light: "TrafficLight") -> None:
        """Emergency while green — skip yellow, go straight to red."""
        print("  Emergency! Switching green -> red immediately.")
        light.set_state(light.red_state)

    def request_pedestrian(self, light: "TrafficLight") -> None:
        """
        OVERRIDE the default — pedestrian crossing IS available from green.
        Transition to the special pedestrian crossing state.
        """
        print("  Pedestrian crossing requested. Activating pedestrian phase.")
        light.set_state(light.pedestrian_state)


class YellowState(TrafficLightState):
    """
    STATE: YELLOW — warning, traffic should slow down.

    Normal sequence: Yellow → Red
    Emergency: Yellow → Red (already on the way there)
    Pedestrian: not available (uses default "not available" message)
    """

    def display(self, light: "TrafficLight") -> None:
        print("  TRAFFIC LIGHT >> YELLOW - Slow down!")

    def next(self, light: "TrafficLight") -> None:
        """Normal cycle: yellow ends, red begins."""
        light.set_state(light.red_state)

    def handle_emergency(self, light: "TrafficLight") -> None:
        """Emergency while yellow — complete the transition to red immediately."""
        print("  Emergency! Switching yellow -> red immediately.")
        light.set_state(light.red_state)

    # request_pedestrian() uses the DEFAULT from TrafficLightState — not overridden here.


class RedState(TrafficLightState):
    """
    STATE: RED — all vehicles must stop.

    Normal sequence: Red → Green
    Emergency: already red, just hold and note it
    Pedestrian: not available (pedestrian phase handled in GreenState → PedestrianCrossingState)
    """

    def display(self, light: "TrafficLight") -> None:
        print("  TRAFFIC LIGHT >> RED    - Stop!")

    def next(self, light: "TrafficLight") -> None:
        """Normal cycle: red ends, green begins."""
        light.set_state(light.green_state)

    def handle_emergency(self, light: "TrafficLight") -> None:
        """Already red — best possible state for an emergency. Just hold."""
        print("  Already red — emergency noted. Holding red.")
        # No state change — we're already in the safest state.


class PedestrianCrossingState(TrafficLightState):
    """
    STATE: PEDESTRIAN CROSSING — special phase for pedestrians.

    This state is only reachable FROM GreenState (when someone presses
    the pedestrian button). It shows RED to vehicles (to stop them)
    while pedestrians cross, then returns to GreenState.

    This demonstrates that state machines don't have to be simple linear
    sequences — they can have special "branch" states.

    Flow: GreenState → [pedestrian button pressed] → PedestrianCrossingState
          PedestrianCrossingState → [next() called after pedestrians cross] → GreenState
    """

    def display(self, light: "TrafficLight") -> None:
        print("  TRAFFIC LIGHT >> RED    - Pedestrian crossing. Please wait.")

    def next(self, light: "TrafficLight") -> None:
        """Pedestrians have finished crossing — return to green."""
        print("  Pedestrian crossing complete. Returning to green.")
        light.set_state(light.green_state)
        # Note: we go BACK to green, not forward to yellow.
        # This is a "branch" in the state machine, not the normal cycle.

    def handle_emergency(self, light: "TrafficLight") -> None:
        """Emergency during pedestrian crossing — abort crossing, hold red."""
        print("  Emergency during pedestrian crossing! Forcing red (hold).")
        light.set_state(light.red_state)

    def request_pedestrian(self, light: "TrafficLight") -> None:
        """Already in pedestrian mode — no need to request it again."""
        print("  Already in pedestrian crossing mode.")


# ===========================================================================
# CONTEXT — the TrafficLight (State + Subject combined)
# ===========================================================================

class TrafficLight:
    """
    The CONTEXT (State pattern) AND the SUBJECT (Observer pattern).

    As CONTEXT: holds current state, delegates all behavior to it.
    As SUBJECT: maintains a list of observers, notifies them on state changes.

    KEY DESIGN: This class has no if/elif for state logic.
    It just delegates every action to self.current_state.
    New states can be added without changing this class.
    """

    def __init__(self) -> None:
        # --- Create all state objects ONCE ---
        # State transitions reference these by name: light.yellow_state, etc.
        self.green_state      = GreenState()
        self.yellow_state     = YellowState()
        self.red_state        = RedState()
        self.pedestrian_state = PedestrianCrossingState()

        # --- Start at Green ---
        self.current_state: TrafficLightState = self.green_state

        # --- Observer list (Observer pattern) ---
        # Each observer in this list will be notified on every state change.
        # Type List[TrafficDisplay] means: a list of TrafficDisplay objects.
        self._observers: List[TrafficDisplay] = []

        # Show initial state on creation
        print("  [TrafficLight initialized]")
        self.current_state.display(self)

    # -----------------------------------------------------------------------
    # Observer management (Observer Pattern)
    # -----------------------------------------------------------------------

    def register_display(self, display: TrafficDisplay) -> None:
        """
        Add an observer to the notification list.

        The 'not in' check prevents the same observer being added twice.
        """
        if display not in self._observers:
            self._observers.append(display)

    def unregister_display(self, display: TrafficDisplay) -> None:
        """Remove an observer — they will no longer receive notifications."""
        if display in self._observers:
            self._observers.remove(display)

    def notify_observers(self, state_name: str, message: str) -> None:
        """
        Tell ALL registered observers about a state change.

        This is the "broadcast" step of the Observer pattern.
        We loop through the list and call update() on each one.
        Each observer handles the notification in its own way.
        """
        for observer in self._observers:
            observer.update(state_name, message)

    # -----------------------------------------------------------------------
    # State management (State Pattern)
    # -----------------------------------------------------------------------

    def set_state(self, state: TrafficLightState) -> None:
        """
        Transition to a new state.

        After updating the state:
        1. Display the new state's signal (show updated light)
        2. Notify all observers (Observer pattern broadcast)

        This is where the two patterns CONNECT:
        every state change triggers an observer notification.
        """
        old_name = str(self.current_state)   # capture the old state name BEFORE changing
        self.current_state = state           # update to the new state
        self.current_state.display(self)     # show the new signal
        self.notify_observers(
            state_name=str(self.current_state),
            message=f"transitioned from {old_name}"
        )

    # -----------------------------------------------------------------------
    # Public interface — all delegated to current state
    # -----------------------------------------------------------------------

    def next(self) -> None:
        """Advance to the next state in the normal sequence."""
        self.current_state.next(self)

    def handle_emergency(self) -> None:
        """Handle an emergency vehicle override."""
        self.current_state.handle_emergency(self)

    def request_pedestrian(self) -> None:
        """Handle a pedestrian crossing button press."""
        self.current_state.request_pedestrian(self)

    def auto_cycle(self, steps: int) -> None:
        """
        Automatically advance through 'steps' state transitions.

        Useful for simulating the normal light cycle without manually
        calling next() each time. Each step calls next() once.

        NOTE FOR BEGINNERS: range(1, steps + 1) generates numbers from 1 to steps.
        range(1, 4) → 1, 2, 3  (not including 4)
        We start from 1 (not 0) just so the step number printed starts at 1.
        """
        for i in range(1, steps + 1):
            print(f"\n  --- Auto-cycle step {i} ---")
            self.next()

    def current_state_name(self) -> str:
        """Return the name of the current state as a string."""
        return str(self.current_state)


# ===========================================================================
# DEMO — run many scenarios to show both patterns working together
# ===========================================================================

def section(title: str) -> None:
    """Print a visual section separator."""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


if __name__ == "__main__":

    # ------------------------------------------------------------------
    # TEST 1: Normal automatic light cycle with observers watching.
    # Two ConsoleDisplays and one LoggerDisplay all subscribe.
    # ------------------------------------------------------------------
    section("Test 1: Basic automatic cycle")
    light = TrafficLight()                    # starts at Green

    # Create and register three observers.
    # These will all be notified on EVERY state change.
    display_a = ConsoleDisplay("Display-A")
    display_b = ConsoleDisplay("Display-B")
    logger    = LoggerDisplay()
    light.register_display(display_a)
    light.register_display(display_b)
    light.register_display(logger)

    # Cycle: Green → Yellow → Red → Green → Yellow (4 steps)
    light.auto_cycle(steps=4)

    print("\n--- Full state-change log ---")
    logger.print_history()  # dump everything the logger recorded

    # ------------------------------------------------------------------
    # TEST 2: Emergency override from Yellow → jumps straight to Red.
    # ------------------------------------------------------------------
    section("Test 2: Emergency override from Yellow")
    light2 = TrafficLight()
    light2.next()   # Green → Yellow
    print(f"  Current: {light2.current_state_name()}")
    light2.handle_emergency()  # Yellow → Red (skip normal sequence)
    print(f"  After emergency: {light2.current_state_name()}")

    # ------------------------------------------------------------------
    # TEST 3: Emergency when already at Red — should hold, not change.
    # ------------------------------------------------------------------
    section("Test 3: Emergency when already at Red")
    light3 = TrafficLight()
    light3.next()  # Green → Yellow
    light3.next()  # Yellow → Red
    light3.handle_emergency()  # Already red — just print a note, no change

    # ------------------------------------------------------------------
    # TEST 4: Pedestrian crossing from Green.
    # Pressing pedestrian button triggers a special detour state.
    # ------------------------------------------------------------------
    section("Test 4: Pedestrian crossing from Green")
    light4 = TrafficLight()
    print(f"  Current: {light4.current_state_name()}")
    light4.request_pedestrian()    # Green → PedestrianCrossingState
    print(f"  During crossing: {light4.current_state_name()}")
    light4.next()                  # PedestrianCrossingState → Green (complete crossing)
    print(f"  After crossing: {light4.current_state_name()}")

    # ------------------------------------------------------------------
    # TEST 5: Pedestrian request refused from Yellow.
    # YellowState uses the DEFAULT implementation from TrafficLightState.
    # ------------------------------------------------------------------
    section("Test 5: Pedestrian request refused from Yellow")
    light5 = TrafficLight()
    light5.next()                   # Green → Yellow
    light5.request_pedestrian()     # Yellow: "not available in YellowState"

    # ------------------------------------------------------------------
    # TEST 6: Observer unregistration.
    # After unregistering, the removed observer should NOT see further changes.
    # ------------------------------------------------------------------
    section("Test 6: Observer unregistration")
    light6 = TrafficLight()
    temp_display = ConsoleDisplay("Temp-Display")
    light6.register_display(temp_display)
    print(f"  [Temp-Display registered]")
    light6.next()  # Green → Yellow (Temp-Display sees this)
    light6.unregister_display(temp_display)
    print(f"  [Temp-Display unregistered]")
    light6.next()  # Yellow → Red (Temp-Display should NOT see this)
    print("  (Temp-Display should have received only 1 notification)")

    # ------------------------------------------------------------------
    # TEST 7: Emergency during pedestrian crossing.
    # ------------------------------------------------------------------
    section("Test 7: Emergency during pedestrian crossing")
    light7 = TrafficLight()
    light7.request_pedestrian()   # Green → PedestrianCrossingState
    print(f"  In pedestrian state: {light7.current_state_name()}")
    light7.handle_emergency()     # PedestrianCrossingState → Red (safety first!)
    print(f"  After emergency: {light7.current_state_name()}")

    # ------------------------------------------------------------------
    # TEST 8: Full realistic sequence simulating a busy intersection.
    # Normal cycle + pedestrian crossing + emergency, all logged.
    # ------------------------------------------------------------------
    section("Test 8: Full realistic sequence")
    print("\n  Simulating a busy intersection for 8 cycles...")
    intersection = TrafficLight()
    main_logger = LoggerDisplay()
    intersection.register_display(main_logger)

    # Normal 3-step cycle: Green → Yellow → Red → Green
    intersection.auto_cycle(steps=3)

    # A pedestrian wants to cross
    print("\n  [Pedestrian button pressed]")
    intersection.request_pedestrian()   # Green → PedestrianCrossingState
    intersection.next()                 # PedestrianCrossingState → Green

    # Emergency vehicle detected
    print("\n  [Emergency vehicle detected!]")
    intersection.handle_emergency()     # Green → Red (immediate)

    # Resume normal operation
    intersection.auto_cycle(steps=2)

    print("\n--- Intersection event log ---")
    main_logger.print_history()
