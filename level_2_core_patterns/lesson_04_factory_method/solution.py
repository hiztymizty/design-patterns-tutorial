"""
Factory Method Pattern - Solution
===================================
Complete solution for the VehicleFactory exercise.

Run with:  python solution.py

===========================================================================
WHAT IS HAPPENING IN THIS FILE? (Big Picture)
===========================================================================

This file applies the Factory Method pattern to a vehicle manufacturing
scenario.

Real-world analogy: Imagine three car assembly plants:
  - Plant A builds only Cars
  - Plant B builds only Motorcycles
  - Plant C builds only Trucks

Each plant follows the SAME production checklist:
  1. Assemble the vehicle
  2. Run engine diagnostics
  3. Mark it as ready for the road

But the actual vehicle each plant assembles is completely different.

In code:
  - VehicleFactory     = the abstract assembly plant template
  - create_vehicle()   = the "assemble" step (the factory method)
  - launch_vehicle()   = the full production checklist (shared workflow)
  - CarFactory, etc.   = concrete plants that each override only the assembly step

The KEY BENEFIT: launch_vehicle() was written ONCE in VehicleFactory.
Adding a new vehicle type (ElectricScooter) only requires writing two
new classes — not touching a single line of existing code.
===========================================================================
"""

# ABC (Abstract Base Class) lets us create template/interface classes.
# abstractmethod marks methods that MUST be overridden in subclasses.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Vehicle — the Product Interface
# ---------------------------------------------------------------------------

class Vehicle(ABC):
    """
    Abstract product. All vehicle types must implement these methods.

    This is the "vehicle blueprint" that every factory's output must follow.
    The shared workflow (launch_vehicle) only uses methods declared here —
    it never calls Car-specific or Truck-specific methods.

    NOTE FOR BEGINNERS: Because Vehicle is abstract (inherits from ABC),
    you cannot write Vehicle() directly. You can only create objects from
    its concrete subclasses (Car, Motorcycle, Truck, ElectricScooter).
    Python enforces this — trying to instantiate Vehicle raises TypeError.
    """

    @abstractmethod
    def get_info(self) -> str:
        """
        Return a description of this vehicle.
        '-> str' means this method must return a string.
        """
        pass

    @abstractmethod
    def start_engine(self) -> None:
        """
        Print a message simulating the engine starting.
        '-> None' means this method returns nothing.
        """
        pass


# ---------------------------------------------------------------------------
# Concrete Vehicles
# ---------------------------------------------------------------------------
# Each class below is a REAL vehicle — you can create objects from these.
# They each provide their own version of get_info() and start_engine().
# Notice how different start_engine() sounds for each — but the factory
# workflow (launch_vehicle) calls it the same way regardless.

class Car(Vehicle):
    """A standard passenger car."""

    # NOTE FOR BEGINNERS: No __init__ here because Car doesn't need to
    # store any data when created — it's just a type of vehicle with fixed
    # behaviour. Python gives it a free default __init__ automatically.

    def get_info(self) -> str:
        # Returns a descriptive string. The caller just sees a string — they
        # don't know or care what the string says internally.
        return "[Car] A 4-wheeled passenger vehicle | Seats: 5"

    def start_engine(self) -> None:
        print("  [Car] Vroom! Petrol engine started.")


class Motorcycle(Vehicle):
    """A two-wheeled motorcycle."""

    def get_info(self) -> str:
        return "[Motorcycle] A 2-wheeled vehicle | Seats: 2"

    def start_engine(self) -> None:
        print("  [Motorcycle] Brap! Engine started.")


class Truck(Vehicle):
    """A heavy-duty truck."""

    def get_info(self) -> str:
        return "[Truck] A heavy-duty freight vehicle | Payload: 10 tonnes"

    def start_engine(self) -> None:
        print("  [Truck] RUMBLE! Diesel engine started.")


# ---------------------------------------------------------------------------
# Bonus: A fourth vehicle type added without touching existing code
# ---------------------------------------------------------------------------

class ElectricScooter(Vehicle):
    """
    An electric scooter — added without modifying anything above.

    KEY INSIGHT — Open/Closed Principle:
    This class (and ElectricScooterFactory below) were added AFTER all the
    other code was written. Nothing above was changed. This is the goal:
    extend the system by writing NEW code, never by editing old code.
    Old code that was already working continues to work, untouched.
    """

    def get_info(self) -> str:
        return "[ElectricScooter] A lightweight electric vehicle | Range: 60km"

    def start_engine(self) -> None:
        # Electric vehicles don't have a traditional engine — they have a motor.
        # The method is still called start_engine() because it satisfies the
        # Vehicle interface contract. The behaviour is just different.
        print("  [ElectricScooter] Whirr... Motor engaged silently.")


# ---------------------------------------------------------------------------
# VehicleFactory — the Abstract Creator
# ---------------------------------------------------------------------------

class VehicleFactory(ABC):
    """
    Abstract Creator with the factory method and shared workflow.

    This is the "assembly plant template". It says:
      - Every factory MUST implement create_vehicle() (the factory method).
      - Every factory GETS launch_vehicle() and fleet_deploy() for free
        (the shared workflows — written once, usable by all).

    The shared workflows only use the Vehicle interface (get_info and
    start_engine). They never reference Car, Truck, or any specific type.
    This is what makes them reusable for every vehicle type, including
    ones that haven't been invented yet.
    """

    @abstractmethod
    def create_vehicle(self) -> Vehicle:
        """
        The Factory Method — subclasses override this.

        This is the ONLY method that knows which concrete vehicle to create.
        Everything else in VehicleFactory works through the Vehicle interface.
        """
        pass

    def launch_vehicle(self) -> None:
        """
        Shared workflow. Calls the factory method then operates through
        the Vehicle interface. No concrete vehicle type is mentioned here.

        When a CarFactory object calls this method:
          self.create_vehicle() -> returns a Car() object
          vehicle.get_info()    -> calls Car.get_info()
          vehicle.start_engine()-> calls Car.start_engine()

        When a TruckFactory object calls this method:
          self.create_vehicle() -> returns a Truck() object
          vehicle.get_info()    -> calls Truck.get_info()
          vehicle.start_engine()-> calls Truck.start_engine()

        Same code, different results — this is POLYMORPHISM.
        """
        # self.create_vehicle() is the factory method call.
        # Python's dynamic dispatch ensures the SUBCLASS version runs.
        vehicle = self.create_vehicle()
        print(f"  Info    : {vehicle.get_info()}")
        vehicle.start_engine()
        print(f"  Status  : Vehicle is ready to go!")

    def fleet_deploy(self, count: int) -> None:
        """
        Another shared workflow: create and deploy multiple vehicles.

        KEY INSIGHT: create_vehicle() is called MULTIPLE TIMES — once for
        each vehicle in the fleet. Each call returns a fresh new vehicle
        object of whichever type this factory produces.

        NOTE FOR BEGINNERS: range(1, count + 1) generates numbers starting
        at 1 and ending at count (inclusive). For count=3: [1, 2, 3].
        The 'for i in range(...)' loop runs the body once for each number.
        """
        print(f"  Deploying a fleet of {count} vehicles:")
        for i in range(1, count + 1):
            # A new vehicle is created on every iteration.
            vehicle = self.create_vehicle()
            vehicle.start_engine()
            print(f"    Unit {i}: {vehicle.get_info()}")


# ---------------------------------------------------------------------------
# Concrete Factories
# ---------------------------------------------------------------------------
# These are the REAL factories. Each overrides ONLY create_vehicle().
# launch_vehicle() and fleet_deploy() are inherited from VehicleFactory.
# With just 2 lines per class, we get the full factory behaviour for free.

class CarFactory(VehicleFactory):
    """Concrete factory that creates Car objects."""

    def create_vehicle(self) -> Vehicle:
        # This is the only decision this factory makes: return a Car.
        # VehicleFactory.launch_vehicle() will call this and receive a Car.
        return Car()


class MotorcycleFactory(VehicleFactory):
    """Concrete factory that creates Motorcycle objects."""

    def create_vehicle(self) -> Vehicle:
        return Motorcycle()


class TruckFactory(VehicleFactory):
    """Concrete factory that creates Truck objects."""

    def create_vehicle(self) -> Vehicle:
        return Truck()


class ElectricScooterFactory(VehicleFactory):
    """
    Concrete factory for the bonus vehicle type.

    This was added AFTER all other factories were written. Zero changes
    were made to CarFactory, MotorcycleFactory, TruckFactory, or anything
    in VehicleFactory. That's the beauty of the pattern.
    """

    def create_vehicle(self) -> Vehicle:
        return ElectricScooter()


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("VehicleFactory - Factory Method Pattern Solution")
    print("=" * 55)

    # Build a list of (name, factory) pairs for easy iteration.
    # NOTE FOR BEGINNERS: This is a list of tuples. Each tuple holds a
    # name string and a factory object. We loop over all four factories below.
    factories = [
        ("Car", CarFactory()),
        ("Motorcycle", MotorcycleFactory()),
        ("Truck", TruckFactory()),
        ("ElectricScooter", ElectricScooterFactory()),
    ]

    # --- Scene 1: launch_vehicle() with each factory ---
    # The same method (launch_vehicle) is called on all four factories.
    # Internally, each one calls its own create_vehicle() and gets a
    # different vehicle. The shared workflow handles the rest.
    print("\n--- launch_vehicle() for each factory ---")
    for name, factory in factories:
        # NOTE FOR BEGINNERS: 'for name, factory in factories:' is tuple
        # unpacking — Python splits ("Car", CarFactory()) into name="Car"
        # and factory=CarFactory() automatically.
        print(f"\n  {name}Factory:")
        factory.launch_vehicle()

    # --- Scene 2: fleet_deploy() — calling factory method multiple times ---
    # fleet_deploy creates 3 separate Car objects, one per loop iteration.
    print("\n--- fleet_deploy() demo (CarFactory) ---")
    CarFactory().fleet_deploy(3)

    # --- Scene 3: Client function accepting any factory ---
    # prepare_delivery() is a standalone function (not inside a class).
    # It accepts any VehicleFactory — it doesn't care which concrete type.
    print("\n--- Client function: prepare_delivery ---")

    def prepare_delivery(factory: VehicleFactory, destination: str) -> None:
        """
        Works with ANY factory — never names a concrete vehicle class.

        NOTE FOR BEGINNERS: This function is defined INSIDE the if __name__
        block — that's fine in Python. It's only used in the demo here.
        In a real project you'd define it outside (like generate_monthly_report
        in the example.py file).
        """
        print(f"  Preparing delivery to {destination}:")
        # launch_vehicle() does all the work — we just pass the factory in.
        factory.launch_vehicle()

    # Both calls go to the same function. The factory decides the vehicle type.
    prepare_delivery(TruckFactory(), "Warehouse B")
    prepare_delivery(MotorcycleFactory(), "City Centre")

    print("\n" + "=" * 55)
    print("Pattern summary:")
    print("  - launch_vehicle() was written once; used by all factory types.")
    print("  - ElectricScooter + ElectricScooterFactory added with no")
    print("    modifications to any existing class.")
    print("  - Client code (prepare_delivery) works with any factory.")
    print("=" * 55)
