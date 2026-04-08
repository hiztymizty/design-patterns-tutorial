"""
Factory Method Pattern - Exercise (Guided)
==========================================
Your task: Build a VehicleFactory system.

Vehicles: Car, Motorcycle, Truck
Each vehicle has: get_info() and start_engine() methods

Factories: CarFactory, MotorcycleFactory, TruckFactory
Each factory has a create_vehicle() factory method (the one you override)
and a launch_vehicle() shared workflow (already provided).

Work through the TODO sections in order.
Run with:  python exercise.py

Expected output (roughly):
    [Car] A 4-wheeled passenger vehicle | Seats: 5
    [Car] Vroom! Engine started.
    [Motorcycle] A 2-wheeled vehicle | Seats: 2
    [Motorcycle] Brap! Engine started.
    ...
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Part 1: Vehicle — the Product Interface
# ---------------------------------------------------------------------------

class Vehicle(ABC):
    """
    Abstract product. All vehicle types must implement these methods.
    """

    @abstractmethod
    def get_info(self) -> str:
        """Return a description of this vehicle."""
        # TODO 1: This is abstract — leave it as-is (it's already done for you).
        # Subclasses will implement the actual logic.
        pass

    @abstractmethod
    def start_engine(self) -> None:
        """Print a message simulating the engine starting."""
        # TODO 2: Same here — abstract, leave it.
        pass


# ---------------------------------------------------------------------------
# Part 2: Concrete Vehicles — implement get_info() and start_engine()
# ---------------------------------------------------------------------------

class Car(Vehicle):
    """A standard passenger car."""

    def get_info(self) -> str:
        # TODO 3: Return a string describing a car.
        # Example: "[Car] A 4-wheeled passenger vehicle | Seats: 5"
        pass  # Replace this with your return statement

    def start_engine(self) -> None:
        # TODO 4: Print a car engine start message.
        # Example: "[Car] Vroom! Engine started."
        pass  # Replace this with your print statement


class Motorcycle(Vehicle):
    """A two-wheeled motorcycle."""

    def get_info(self) -> str:
        # TODO 5: Return a string describing a motorcycle.
        # Example: "[Motorcycle] A 2-wheeled vehicle | Seats: 2"
        pass  # Replace this with your return statement

    def start_engine(self) -> None:
        # TODO 6: Print a motorcycle engine start message.
        # Example: "[Motorcycle] Brap! Engine started."
        pass  # Replace this with your print statement


class Truck(Vehicle):
    """A heavy-duty truck."""

    def get_info(self) -> str:
        # TODO 7: Return a string describing a truck.
        # Example: "[Truck] A heavy-duty freight vehicle | Payload: 10 tonnes"
        pass  # Replace this with your return statement

    def start_engine(self) -> None:
        # TODO 8: Print a truck engine start message.
        # Example: "[Truck] RUMBLE! Diesel engine started."
        pass  # Replace this with your print statement


# ---------------------------------------------------------------------------
# Part 3: VehicleFactory — the Abstract Creator
# ---------------------------------------------------------------------------

class VehicleFactory(ABC):
    """
    Abstract Creator. Declares the factory method that subclasses must override.
    Also contains shared workflow logic in launch_vehicle().
    """

    @abstractmethod
    def create_vehicle(self) -> Vehicle:
        """
        The Factory Method.
        TODO 9: This is abstract — leave the signature as-is.
        Subclasses will override this to return a specific Vehicle.
        """
        pass

    def launch_vehicle(self) -> None:
        """
        Shared workflow. Uses the factory method to get a vehicle,
        then operates on it through the Vehicle interface.
        This method is already implemented — do NOT change it.
        It demonstrates how the factory method is used.
        """
        vehicle = self.create_vehicle()   # calls your factory method
        print(f"  Info    : {vehicle.get_info()}")
        vehicle.start_engine()
        print(f"  Status  : Vehicle is ready to go!")


# ---------------------------------------------------------------------------
# Part 4: Concrete Factories — override create_vehicle()
# ---------------------------------------------------------------------------

class CarFactory(VehicleFactory):
    """Concrete factory that creates Car objects."""

    def create_vehicle(self) -> Vehicle:
        # TODO 10: Return a new Car() instance.
        # Hint: return Car()
        pass  # Replace this with your return statement


class MotorcycleFactory(VehicleFactory):
    """Concrete factory that creates Motorcycle objects."""

    def create_vehicle(self) -> Vehicle:
        # TODO 11: Return a new Motorcycle() instance.
        # Hint: return Motorcycle()
        pass  # Replace this with your return statement


class TruckFactory(VehicleFactory):
    """Concrete factory that creates Truck objects."""

    def create_vehicle(self) -> Vehicle:
        # TODO 12: Return a new Truck() instance.
        # Hint: return Truck()
        pass  # Replace this with your return statement


# ---------------------------------------------------------------------------
# Demo — do not modify this block, it tests your implementation
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("VehicleFactory - Factory Method Exercise")
    print("=" * 55)

    factories = [
        ("Car", CarFactory()),
        ("Motorcycle", MotorcycleFactory()),
        ("Truck", TruckFactory()),
    ]

    for name, factory in factories:
        print(f"\n--- {name}Factory: launch_vehicle() ---")
        factory.launch_vehicle()

    print("\n--- Standalone create_vehicle() calls ---")
    car = CarFactory().create_vehicle()
    print(f"Direct car info: {car.get_info()}")

    moto = MotorcycleFactory().create_vehicle()
    print(f"Direct motorcycle info: {moto.get_info()}")

    print("\nDone! If you see info and engine messages for all three vehicles,")
    print("your Factory Method implementation is working correctly.")
