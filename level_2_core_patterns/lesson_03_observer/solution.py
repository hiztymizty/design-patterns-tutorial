"""
Observer Pattern - Solution
============================
Complete solution for the WeatherStation exercise.

Run with:  python solution.py

===========================================================================
WHAT IS HAPPENING IN THIS FILE? (Big Picture)
===========================================================================

This file applies the Observer pattern to a weather station scenario.

Real-world analogy: Imagine a weather station on a rooftop. Several devices
are all "watching" it:
  - A digital display on the wall (shows current temperature)
  - A data logger (records every reading for historical charts)
  - An alarm system (sounds a buzzer if temperature exceeds a threshold)

When the weather station records a new temperature, it automatically
tells ALL of those devices. The devices don't poll the station repeatedly
asking "has anything changed?" — the station PUSHES updates to them.

That push-based notification is the Observer pattern.

ROLES IN THIS FILE:
  Subject  = WeatherStation   (the thing being watched)
  Observer = Observer ABC     (the interface all watchers must implement)
  Concrete Observers:
    TemperatureDisplay  -> shows the temperature
    HistoryLogger       -> records every reading in a list
    AlertSystem         -> fires an alert above a threshold temperature

KEY LEARNING from this file:
  - An observer can store its own state (_history in HistoryLogger)
  - An observer can have extra methods (get_history())
  - New observers (AlertSystem) can be added with zero changes to WeatherStation
===========================================================================
"""

# ABC = Abstract Base Class. Lets us define "interface" classes.
# abstractmethod = a decorator that marks a method as required in subclasses.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Observer Interface
# ---------------------------------------------------------------------------

class Observer(ABC):
    """
    Base class for all observers.

    Every observer watches the WeatherStation (the subject). When the
    temperature changes, WeatherStation will call update() on each observer.

    By making Observer an abstract class (ABC), we GUARANTEE that every
    concrete observer has update() defined. If a class inherits from Observer
    but forgets to write update(), Python raises a TypeError immediately
    when you try to create an object from it — catching the bug early.

    NOTE FOR BEGINNERS: This is different from just having update() in a
    regular class. With ABC + abstractmethod, Python ENFORCES the contract.
    Without it, a missing update() method would only fail at runtime when
    the subject actually tries to call it — much harder to debug.
    """

    # @abstractmethod means "every subclass MUST override this method."
    @abstractmethod
    def update(self, temperature: float) -> None:
        """
        Called by the subject when temperature changes.

        'temperature: float' — the new temperature value, as a decimal number.
        '-> None'            — this method returns nothing.
        """
        pass


# ---------------------------------------------------------------------------
# WeatherStation (Subject)
# ---------------------------------------------------------------------------

class WeatherStation:
    """
    The Subject. Tracks temperature and notifies all registered observers
    whenever the temperature is updated.

    Analogy: The rooftop weather station that broadcasts readings to all
    connected display devices, loggers, and alarms.

    NOTE FOR BEGINNERS: WeatherStation is NOT abstract — it is a regular
    class you can create objects from. Only the Observer is abstract,
    because WeatherStation has full, concrete behavior.
    """

    def __init__(self):
        # _observers holds the list of all currently subscribed observer objects.
        # The underscore prefix is a Python convention meaning "treat this as
        # private — use the subscribe/unsubscribe methods instead."
        self._observers: list = []

        # _temperature stores the most recent temperature reading.
        # We initialize it to 0.0 (a float, not an integer, because temperatures
        # can be decimal values like 22.5).
        self._temperature: float = 0.0

    def subscribe(self, observer: Observer) -> None:
        """
        Register an observer to receive future updates.
        Prevents duplicates — subscribing the same observer twice does nothing.
        """
        # 'not in' checks if the observer is NOT already in the list.
        # Python's 'in' works by comparing objects with ==.
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: Observer) -> None:
        """
        Remove an observer so it no longer receives updates.
        If the observer is not subscribed, nothing happens (no error).
        """
        if observer in self._observers:
            # .remove() deletes the first occurrence of the item from the list.
            self._observers.remove(observer)

    def notify_observers(self) -> None:
        """
        Notify all registered observers of the current temperature.

        KEY INSIGHT: This is where the "push" happens. The subject calls
        update() on every observer in its list. The subject does NOT need to
        know what each observer does — it just calls update() and each
        observer handles its own behavior.

        WHY list(self._observers)?
        We iterate over a COPY of the list (list(...)) so that observers can
        safely unsubscribe themselves during the update loop. If observer A's
        update() calls station.unsubscribe(A), the original list shrinks while
        we're iterating it — Python raises RuntimeError for this. The copy
        acts as a snapshot: we iterate the snapshot, modifications to the real
        list are fine.
        """
        # list(...) creates a shallow copy — a new list with the same references.
        for observer in list(self._observers):
            # Every observer in the list MUST have update() — the ABC enforces it.
            observer.update(self._temperature)

    def set_temperature(self, temperature: float) -> None:
        """
        Update the stored temperature and trigger notifications.
        This is the entry point that kicks off the observer chain.

        Analogy: The weather sensor records a new reading. The station
        stores it, then immediately broadcasts it to all watchers.
        """
        self._temperature = temperature
        print(f"\nTemperature updated to: {temperature}°C")
        # After saving the new temperature, we tell all observers about it.
        self.notify_observers()


# ---------------------------------------------------------------------------
# Concrete Observers
# ---------------------------------------------------------------------------
# Each class below represents a DIFFERENT "device" watching the weather station.
# They all implement update(temperature) but do completely different things with it.

class TemperatureDisplay(Observer):
    """
    Displays the current temperature to the console each time it changes.

    Analogy: The digital thermometer display on the office wall — it simply
    shows the latest number. It has no memory of previous readings.
    """

    # NOTE FOR BEGINNERS: This class has no __init__ because it doesn't need
    # to store any initial data. Python automatically provides a default
    # __init__ that does nothing special when you omit it.
    def update(self, temperature: float) -> None:
        # This overrides Observer's abstract update().
        # When WeatherStation calls observer.update(temp), this code runs
        # for TemperatureDisplay objects.
        print(f"  [Display] Current temperature: {temperature}°C")


class HistoryLogger(Observer):
    """
    Records every temperature reading in a running list.

    Analogy: A data logger that writes readings to a spreadsheet — it
    accumulates a complete history so you can chart trends over time.

    KEY INSIGHT: This observer has its OWN state (_history list). Each
    observer is an independent object that can carry its own data. The
    subject (WeatherStation) doesn't know or care about _history — it just
    calls update() and HistoryLogger decides what to do internally.
    """

    def __init__(self):
        # _history is a list that grows each time update() is called.
        # It belongs to THIS observer, not to WeatherStation.
        self._history: list = []

    def update(self, temperature: float) -> None:
        # .append() adds a new item to the end of the list.
        self._history.append(temperature)
        # len() returns the number of items currently in the list.
        print(f"  [Logger] Recorded: {temperature}°C "
              f"(total readings: {len(self._history)})")

    def get_history(self) -> list:
        """
        Return the full list of recorded temperatures.

        NOTE FOR BEGINNERS: Observers can have extra methods beyond update()!
        The Observer interface only REQUIRES update(), but nothing stops us
        from adding more methods that callers can use directly.
        The return type hint '-> list' tells us this returns a list.
        """
        return self._history


# ---------------------------------------------------------------------------
# Bonus: A third observer added without touching WeatherStation
# ---------------------------------------------------------------------------

class AlertSystem(Observer):
    """
    Sends an alert if the temperature exceeds a threshold.

    KEY INSIGHT — Open/Closed Principle:
    We added this ENTIRELY NEW feature without changing a single line of
    WeatherStation. WeatherStation was written once and never edited again.
    This is the power of the Observer pattern: you extend behavior by
    ADDING new observer classes, not by modifying the subject.

    Real-world analogy: Plugging a new device into a wall socket. The
    socket (WeatherStation) doesn't know about the new device (AlertSystem)
    and doesn't need to. The device just plugs in (subscribes) and starts
    receiving power (updates).
    """

    def __init__(self, threshold: float):
        # Store the threshold temperature above which we should alert.
        # Each AlertSystem object can have a DIFFERENT threshold — you could
        # create one for "above 30°C" and another for "above 40°C".
        self._threshold = threshold

    def update(self, temperature: float) -> None:
        # Only alert if the new temperature exceeds our personal threshold.
        # This is just normal Python if/else logic inside the update() method.
        if temperature > self._threshold:
            print(f"  [ALERT] Temperature {temperature}°C exceeds "
                  f"threshold {self._threshold}°C!")
        # If temperature is within range, we do nothing (no output).
        # The subject doesn't care — it called update() and we handled it.


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("WeatherStation Observer Pattern - Solution")
    print("=" * 55)

    # Create the weather station (subject) — this is the "channel"
    station = WeatherStation()

    # Create three observer objects — these are the "subscribers"
    display = TemperatureDisplay()
    logger = HistoryLogger()
    alert = AlertSystem(threshold=28.0)  # Alert if temperature > 28°C

    # Register all three observers with the station.
    # After this, station._observers = [display, logger, alert]
    print("\n--- Subscribing display, logger, and alert system ---")
    station.subscribe(display)
    station.subscribe(logger)
    station.subscribe(alert)

    # Simulate a series of temperature readings coming in.
    # Each call to set_temperature() automatically notifies all three observers.
    print("\n--- Recording temperatures ---")
    station.set_temperature(22.5)   # All three run update(22.5)
    station.set_temperature(25.0)   # All three run update(25.0)
    station.set_temperature(19.8)   # All three run update(19.8)
    station.set_temperature(31.2)   # Should trigger the alert (31.2 > 28.0)

    # The logger kept its own running history — we can now ask for it.
    print("\n--- Temperature History ---")
    print(f"  [Logger] Full history: {logger.get_history()}")
    # get_history() returns a list like [22.5, 25.0, 19.8, 31.2]

    # Unsubscribe display — it will no longer receive updates.
    # station and the remaining observers (logger, alert) are completely unchanged.
    print("\n--- Unsubscribing display ---")
    station.unsubscribe(display)
    # station._observers is now [logger, alert]

    station.set_temperature(30.1)   # Only logger and alert run update(30.1)
    print("  (Display should NOT appear above; logger and alert still active)")

    # The logger collected ALL five readings, even after display left.
    print("\n--- Final History ---")
    print(f"  [Logger] History: {logger.get_history()}")
    # Expected: [22.5, 25.0, 19.8, 31.2, 30.1]

    print("\n" + "=" * 55)
    print("Pattern summary:")
    print("  - WeatherStation never imported TemperatureDisplay, etc.")
    print("  - AlertSystem was added with zero changes to WeatherStation.")
    print("  - Observers can be added/removed at runtime dynamically.")
    print("=" * 55)
