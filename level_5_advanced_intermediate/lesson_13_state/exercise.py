"""
Lesson 13: State Pattern — Mini-Project Exercise
=================================================

MINI-PROJECT: Traffic Light Control System
-------------------------------------------

You are building the control software for a city traffic light.
The system must combine TWO design patterns:

  1. STATE PATTERN    — to model the light's behavior in each phase
  2. OBSERVER PATTERN — to notify registered displays when the light changes

---------------------------------------------------------------------------
REQUIREMENTS
---------------------------------------------------------------------------

STATES to implement (each must extend TrafficLightState):

  GreenState
    - display()           : print "GREEN  - Go!"
    - next()              : transition to YellowState
    - handle_emergency()  : transition immediately to RedState
    - request_pedestrian(): transition to PedestrianCrossingState

  YellowState
    - display()           : print "YELLOW - Slow down!"
    - next()              : transition to RedState
    - handle_emergency()  : transition immediately to RedState

  RedState
    - display()           : print "RED    - Stop!"
    - next()              : transition to GreenState
    - handle_emergency()  : already red, print a message saying so

  PedestrianCrossingState  (only reachable from GreenState)
    - display()           : print "RED    - Pedestrian crossing. Wait."
    - next()              : transition back to GreenState
    - handle_emergency()  : transition to RedState

OBSERVER PATTERN:
  - TrafficDisplay is an observer. It has an update(state_name, message) method
    that prints a formatted notification.
  - TrafficLight (the context) maintains a list of observers.
  - notify_observers() calls update() on every registered observer whenever
    the state changes.
  - register_display(display)   adds an observer
  - unregister_display(display) removes an observer

TRAFFIC LIGHT (Context) must support:
  - auto_cycle(steps)     : automatically advance 'steps' times through next()
  - handle_emergency()    : delegate to current state
  - request_pedestrian()  : delegate to current state (only works from Green)
  - current_state_name()  : returns the name of the current state class

---------------------------------------------------------------------------
TIPS
---------------------------------------------------------------------------
- States need a reference to the traffic light to call set_state().
  Pass the light as a parameter to each state method, just like example.py.
- Create all state objects once inside TrafficLight.__init__ and reuse them.
- The PedestrianCrossingState is temporary — after next() it returns to Green.
- In handle_emergency() for RedState, just print "Already red — emergency noted."

---------------------------------------------------------------------------
TESTS
---------------------------------------------------------------------------
Run this file directly. The test block at the bottom will exercise your code.
All tests use print statements — visually verify the output makes sense.
"""

from abc import ABC, abstractmethod
from typing import List


# ---------------------------------------------------------------------------
# Observer Interface
# ---------------------------------------------------------------------------

class TrafficDisplay(ABC):
    """Observer interface. Any display that wants updates must implement this."""

    @abstractmethod
    def update(self, state_name: str, message: str) -> None:
        """Called by the traffic light whenever the state changes."""
        pass


class ConsoleDisplay(TrafficDisplay):
    """A simple console-based observer. Fill in the update method."""

    def __init__(self, display_id: str) -> None:
        self.display_id = display_id

    def update(self, state_name: str, message: str) -> None:
        # TODO: print something like:
        # "[Display A] STATE_NAME — message"
        pass


class LoggerDisplay(TrafficDisplay):
    """An observer that keeps a history log of all state changes."""

    def __init__(self) -> None:
        self.log: List[str] = []

    def update(self, state_name: str, message: str) -> None:
        # TODO: append a log entry to self.log and print it
        pass

    def print_history(self) -> None:
        # TODO: print all entries in self.log
        pass


# ---------------------------------------------------------------------------
# Abstract State
# ---------------------------------------------------------------------------

class TrafficLightState(ABC):
    """Base class for all traffic light states."""

    @abstractmethod
    def display(self, light: "TrafficLight") -> None:
        pass

    @abstractmethod
    def next(self, light: "TrafficLight") -> None:
        pass

    @abstractmethod
    def handle_emergency(self, light: "TrafficLight") -> None:
        pass

    def request_pedestrian(self, light: "TrafficLight") -> None:
        """Default: pedestrian crossing not available in this state."""
        print(f"  Pedestrian crossing not available in {self.__class__.__name__}.")

    def __str__(self) -> str:
        return self.__class__.__name__


# ---------------------------------------------------------------------------
# Concrete States — implement each one
# ---------------------------------------------------------------------------

class GreenState(TrafficLightState):

    def display(self, light: "TrafficLight") -> None:
        pass  # TODO

    def next(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to YellowState

    def handle_emergency(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to RedState

    def request_pedestrian(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to PedestrianCrossingState


class YellowState(TrafficLightState):

    def display(self, light: "TrafficLight") -> None:
        pass  # TODO

    def next(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to RedState

    def handle_emergency(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to RedState


class RedState(TrafficLightState):

    def display(self, light: "TrafficLight") -> None:
        pass  # TODO

    def next(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to GreenState

    def handle_emergency(self, light: "TrafficLight") -> None:
        pass  # TODO: print "Already red — emergency noted."


class PedestrianCrossingState(TrafficLightState):

    def display(self, light: "TrafficLight") -> None:
        pass  # TODO

    def next(self, light: "TrafficLight") -> None:
        pass  # TODO: transition back to GreenState

    def handle_emergency(self, light: "TrafficLight") -> None:
        pass  # TODO: transition to RedState


# ---------------------------------------------------------------------------
# Context: TrafficLight
# ---------------------------------------------------------------------------

class TrafficLight:
    """
    The Context. Holds the current state and a list of observer displays.
    Delegates all behavior to the current state.
    """

    def __init__(self) -> None:
        # TODO: create all state objects and store as attributes
        # TODO: set initial state to GreenState
        # TODO: initialize observers list
        self.green_state      = None  # replace with GreenState()
        self.yellow_state     = None  # replace with YellowState()
        self.red_state        = None  # replace with RedState()
        self.pedestrian_state = None  # replace with PedestrianCrossingState()
        self.current_state: TrafficLightState = None  # replace
        self._observers: List[TrafficDisplay] = []

    def set_state(self, state: TrafficLightState) -> None:
        """Change the current state and notify all observers."""
        # TODO:
        #   1. Update self.current_state
        #   2. Call self.current_state.display(self) to show the new light
        #   3. Call notify_observers() with the state name and a message
        pass

    def register_display(self, display: TrafficDisplay) -> None:
        pass  # TODO

    def unregister_display(self, display: TrafficDisplay) -> None:
        pass  # TODO

    def notify_observers(self, state_name: str, message: str) -> None:
        pass  # TODO: call update() on every registered observer

    def next(self) -> None:
        pass  # TODO: delegate to current state

    def handle_emergency(self) -> None:
        pass  # TODO: delegate to current state

    def request_pedestrian(self) -> None:
        pass  # TODO: delegate to current state

    def auto_cycle(self, steps: int) -> None:
        """Automatically advance through 'steps' state transitions."""
        # TODO: call self.next() 'steps' times, printing a step header each time
        pass

    def current_state_name(self) -> str:
        # TODO: return the class name of the current state
        pass


# ---------------------------------------------------------------------------
# Tests — run this file to check your implementation
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("  TRAFFIC LIGHT SYSTEM — Mini-Project Tests")
    print("=" * 60)

    # --- Test 1: Basic state cycle ---
    print("\n[Test 1] Basic automatic cycle: Green -> Yellow -> Red -> Green")
    light = TrafficLight()
    display_a = ConsoleDisplay("Display-A")
    logger    = LoggerDisplay()
    light.register_display(display_a)
    light.register_display(logger)

    light.auto_cycle(steps=4)   # Green -> Yellow -> Red -> Green -> Yellow

    print("\n--- Logger history ---")
    logger.print_history()

    # --- Test 2: Emergency override ---
    print("\n[Test 2] Emergency override from Yellow state")
    light2 = TrafficLight()
    light2.next()               # Green -> Yellow
    print(f"  Current state: {light2.current_state_name()}")
    light2.handle_emergency()   # Yellow -> Red (emergency)
    print(f"  After emergency: {light2.current_state_name()}")

    # --- Test 3: Emergency when already Red ---
    print("\n[Test 3] Emergency when already Red (should just print a note)")
    light3 = TrafficLight()
    light3.next()   # -> Yellow
    light3.next()   # -> Red
    light3.handle_emergency()   # Already red

    # --- Test 4: Pedestrian crossing ---
    print("\n[Test 4] Pedestrian crossing request from Green")
    light4 = TrafficLight()
    print(f"  Current: {light4.current_state_name()}")
    light4.request_pedestrian()
    print(f"  After pedestrian request: {light4.current_state_name()}")
    light4.next()               # Pedestrian -> back to Green
    print(f"  After next(): {light4.current_state_name()}")

    # --- Test 5: Pedestrian crossing not available from Yellow ---
    print("\n[Test 5] Pedestrian request from Yellow (should be refused)")
    light5 = TrafficLight()
    light5.next()               # Green -> Yellow
    light5.request_pedestrian() # should print "not available" message

    # --- Test 6: Observer unregistration ---
    print("\n[Test 6] Unregister a display, verify it stops receiving updates")
    light6 = TrafficLight()
    display_b = ConsoleDisplay("Display-B")
    light6.register_display(display_b)
    light6.next()               # Display-B should receive this
    light6.unregister_display(display_b)
    light6.next()               # Display-B should NOT receive this
    print("  (Display-B should have received only 1 update above)")

    # --- Test 7: Emergency from PedestrianCrossingState ---
    print("\n[Test 7] Emergency during pedestrian crossing -> should go to Red")
    light7 = TrafficLight()
    light7.request_pedestrian()  # Green -> Pedestrian
    print(f"  In pedestrian state: {light7.current_state_name()}")
    light7.handle_emergency()
    print(f"  After emergency: {light7.current_state_name()}")

    print("\n" + "=" * 60)
    print("  All tests complete. Review the output above.")
    print("=" * 60)
