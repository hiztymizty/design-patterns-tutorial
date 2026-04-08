"""
Observer Pattern - Exercise (Guided)
=====================================
Your task: Build a WeatherStation (subject) with two observers:
  - TemperatureDisplay: prints the current temperature to the screen
  - HistoryLogger: keeps a list of all temperatures recorded

Work through the TODO sections in order. Each one has a hint.
Run with:  python exercise.py

Expected output (roughly):
    Temperature updated to: 22.5°C
    [Display] Current temperature: 22.5°C
    [Logger] Recorded: 22.5°C (total readings: 1)
    ...
    [Logger] History: [22.5, 25.0, 19.8]
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Part 1: Observer Interface
# ---------------------------------------------------------------------------

class Observer(ABC):
    """Base class for all observers. Do not modify this."""

    @abstractmethod
    def update(self, temperature: float) -> None:
        """Called by the subject when temperature changes."""
        pass


# ---------------------------------------------------------------------------
# Part 2: WeatherStation (Subject)
# ---------------------------------------------------------------------------

class WeatherStation:
    """
    The Subject. Tracks temperature and notifies observers when it changes.
    """

    def __init__(self):
        # TODO 1: Create an empty list to hold observers.
        # Store it as self._observers
        # Hint: self._observers = []
        pass  # Replace this with your code

        # TODO 2: Create self._temperature to store the current temperature.
        # Initialize it to 0.0
        # Hint: self._temperature = 0.0
        pass  # Replace this with your code

    def subscribe(self, observer: Observer) -> None:
        """Register an observer so it receives future updates."""
        # TODO 3: Add the observer to self._observers.
        # Hint: self._observers.append(observer)
        pass  # Replace this with your code

    def unsubscribe(self, observer: Observer) -> None:
        """Remove an observer so it no longer receives updates."""
        # TODO 4: Remove the observer from self._observers.
        # Hint: use self._observers.remove(observer)
        # Bonus: check first that it IS in the list to avoid a ValueError
        pass  # Replace this with your code

    def notify_observers(self) -> None:
        """Call update() on every registered observer."""
        # TODO 5: Loop through self._observers and call update() on each one.
        # Pass self._temperature as the argument.
        # Hint:
        #   for observer in list(self._observers):  # copy avoids mutation bugs
        #       observer.update(self._temperature)
        pass  # Replace this with your code

    def set_temperature(self, temperature: float) -> None:
        """
        Update the temperature and notify all observers.
        This is the method that triggers the whole notification chain.
        """
        # TODO 6: Store the temperature and trigger notifications.
        # Step a: save temperature to self._temperature
        # Step b: print a confirmation message like:
        #         f"Temperature updated to: {temperature}°C"
        # Step c: call self.notify_observers()
        pass  # Replace this with your code


# ---------------------------------------------------------------------------
# Part 3: Concrete Observers
# ---------------------------------------------------------------------------

class TemperatureDisplay(Observer):
    """
    Displays the current temperature every time it changes.
    """

    def update(self, temperature: float) -> None:
        # TODO 7: Print the current temperature in a nice format.
        # Example output: "[Display] Current temperature: 22.5°C"
        # Hint: print(f"[Display] Current temperature: {temperature}°C")
        pass  # Replace this with your code


class HistoryLogger(Observer):
    """
    Keeps a running log of every temperature reading.
    """

    def __init__(self):
        # TODO 8: Create an empty list self._history to store readings.
        # Hint: self._history = []
        pass  # Replace this with your code

    def update(self, temperature: float) -> None:
        # TODO 9: Append the temperature to self._history, then print
        # how many total readings have been recorded.
        # Example output: "[Logger] Recorded: 22.5°C (total readings: 1)"
        # Hint:
        #   self._history.append(temperature)
        #   print(f"[Logger] Recorded: {temperature}°C "
        #         f"(total readings: {len(self._history)})")
        pass  # Replace this with your code

    def get_history(self) -> list:
        """Return the full history list."""
        # TODO 10: Return self._history
        # Hint: return self._history
        pass  # Replace this with your code


# ---------------------------------------------------------------------------
# Demo — do not modify this block, it tests your implementation
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("WeatherStation Observer Exercise")
    print("=" * 55)

    # Create the weather station
    station = WeatherStation()

    # Create observers
    display = TemperatureDisplay()
    logger = HistoryLogger()

    # Subscribe both observers
    print("\n--- Subscribing observers ---")
    station.subscribe(display)
    station.subscribe(logger)

    # Simulate temperature readings
    print("\n--- Recording temperatures ---")
    station.set_temperature(22.5)
    station.set_temperature(25.0)
    station.set_temperature(19.8)

    # Show the logged history
    print("\n--- Temperature History ---")
    history = logger.get_history()
    print(f"[Logger] History: {history}")

    # Unsubscribe the display and record one more temperature
    print("\n--- Unsubscribing display ---")
    station.unsubscribe(display)
    station.set_temperature(30.1)
    print("(Only logger should receive the update above)")

    print("\n--- Final History ---")
    print(f"[Logger] History: {logger.get_history()}")
    print("\nDone! If you see temperature readings and a history list,")
    print("your Observer implementation is working correctly.")
