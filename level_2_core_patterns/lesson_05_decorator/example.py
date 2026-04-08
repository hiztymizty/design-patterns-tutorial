"""
Decorator Pattern - Example
============================
A coffee ordering system. BaseCoffee is the base component.
MilkDecorator, SugarDecorator, and WhipCreamDecorator wrap it.
Each decorator adds to the description and cost of whatever it wraps.

Run this file directly:  python example.py

===========================================================================
WHAT IS THE DECORATOR PATTERN? (Read this first!)
===========================================================================

IMPORTANT NOTE — TWO MEANINGS OF "DECORATOR":
Python has a built-in language feature called a "decorator" (the @symbol
syntax, like @abstractmethod or @staticmethod). The DECORATOR DESIGN PATTERN
is a completely different concept that happens to share the same name.
This lesson is about the DESIGN PATTERN, not the Python language feature.

THE DESIGN PATTERN EXPLAINED:
Imagine you're at an ice cream parlour. You start with a plain scoop of
vanilla ice cream. Then you add toppings: chocolate sauce, sprinkles,
whipped cream. Each topping WRAPS the existing order and adds something
to it. At any point, you can ask "how much does this cost?" and the
toppings all add up on top of the base price.

That is the Decorator design pattern:
  - BASE COMPONENT  = the plain ice cream (BaseCoffee here)
                      The starting point, no extras.
  - DECORATOR       = a topping (MilkDecorator, SugarDecorator, etc.)
                      It WRAPS the current order and adds cost + description.
  - STACKING        = adding multiple toppings one by one.
                      Each decorator wraps the previous layer.

THE CHAIN EXPLAINED:
When you ask for the cost of "Coffee + Milk + Sugar", here's what happens:

  SugarDecorator.get_cost()
      -> calls self._coffee.get_cost()   [self._coffee is the MilkDecorator]
      -> MilkDecorator.get_cost()
          -> calls self._coffee.get_cost()   [self._coffee is BaseCoffee]
          -> BaseCoffee.get_cost() returns 1.00
      -> MilkDecorator adds 0.30, returns 1.30
  -> SugarDecorator adds 0.20, returns 1.50

The call chains DOWN through the layers, then the results bubble back UP
with each layer adding its own contribution. This is called DELEGATION.

WHY NOT JUST USE SUBCLASSES?
Without decorators, you'd need a class for every combination:
  CoffeeWithMilk, CoffeeWithSugar, CoffeeWithMilkAndSugar,
  CoffeeWithMilkAndSugarAndWhip, CoffeeWithMilkAndWhip, ...
With 4 toppings that's already 16 combinations! With 10 toppings it's
over 1,000 classes. The Decorator pattern handles ALL combinations
with just 4 small decorator classes. No "class explosion."
===========================================================================
"""

# ABC = Abstract Base Class, abstractmethod = marks a method as required.
# These come from Python's standard 'abc' module (not a third-party library).
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Step 1: The Component Interface
# Both the base object and all decorators implement this interface.
# Client code holds a Coffee reference — it never cares what's inside.
# ---------------------------------------------------------------------------

class Coffee(ABC):
    """
    Abstract component. Defines the interface that both BaseCoffee and
    all decorators must implement.

    KEY INSIGHT: Both BaseCoffee AND all decorators implement this same
    interface. That means you can always swap a plain Coffee for a
    decorated one, or vice versa, without any other code noticing.
    They all look the same from the outside.

    Analogy: Whether it's a plain scoop or a fully loaded sundae, they're
    all "ice cream orders" — you ask any of them "what's the price?" and
    you get a valid number back.
    """

    @abstractmethod
    def get_description(self) -> str:
        """Return a string describing all ingredients in this coffee."""
        pass

    @abstractmethod
    def get_cost(self) -> float:
        """
        Return the total price of this coffee (base + all add-ons).
        '-> float' means this method returns a decimal number.
        """
        pass

    # NOTE FOR BEGINNERS: __str__ is a special Python method. When you
    # use str(obj) or print(obj), Python calls obj.__str__() automatically
    # to get a text representation. Here we define a convenient default
    # format: "House Blend Coffee, Milk — $1.30"
    def __str__(self) -> str:
        # :.2f formats the float to exactly 2 decimal places (e.g., 1.30 not 1.3)
        return f"{self.get_description()} — ${self.get_cost():.2f}"


# ---------------------------------------------------------------------------
# Step 2: The Base Component (concrete, not decorated)
# ---------------------------------------------------------------------------

class BaseCoffee(Coffee):
    """
    The plain, undecorated coffee. Starting point for all orders.

    This is the "vanilla scoop" — the foundation before any toppings.
    It has a fixed description and a fixed cost. Decorators will wrap
    this and build on top of it.
    """

    # No __init__ needed — BaseCoffee has no configuration data.
    # It always costs $1.00 and is always called "House Blend Coffee."

    def get_description(self) -> str:
        return "House Blend Coffee"

    def get_cost(self) -> float:
        return 1.00


class Espresso(Coffee):
    """
    A second base option — demonstrates multiple starting points.

    You can start with Espresso instead of BaseCoffee. The decorators
    don't care which base they're wrapping — they just call get_cost()
    and get_description() on whatever is inside them.
    """

    def get_description(self) -> str:
        return "Espresso"

    def get_cost(self) -> float:
        return 1.50


# ---------------------------------------------------------------------------
# Step 3: The Abstract Decorator
# Implements Coffee AND holds a Coffee — this is the structural key.
# ---------------------------------------------------------------------------

class CoffeeDecorator(Coffee):
    """
    Abstract decorator. Wraps a Coffee object and delegates to it by default.

    This is the MOST IMPORTANT class to understand in this pattern.
    Look at what it does:

      1. It IS a Coffee:   class CoffeeDecorator(Coffee)
         This means you can use a CoffeeDecorator anywhere a Coffee is expected.
         A decorated coffee IS still a coffee. Milk-wrapped coffee is still coffee.

      2. It HAS a Coffee:  self._coffee = coffee
         It HOLDS a reference to the Coffee object it wraps (which could be a
         BaseCoffee OR another decorator). This is what creates the "layers."

    This combination — IS a Coffee AND HAS a Coffee — is the structural
    trick that makes the pattern work. The decorator can stand in for any
    Coffee object while also secretly holding one inside it.

    NOTE FOR BEGINNERS: This is called COMPOSITION — one object holds another
    inside it. It's different from inheritance (IS-A relationship). Here we
    use BOTH: CoffeeDecorator inherits from Coffee (IS-A relationship) and
    holds a Coffee (HAS-A relationship). Both at once!
    """

    # NOTE FOR BEGINNERS: __init__ here takes a 'coffee' parameter — the
    # Coffee object we are wrapping. When you write MilkDecorator(some_coffee),
    # Python calls CoffeeDecorator.__init__(self, some_coffee) and stores it.
    def __init__(self, coffee: Coffee):
        # We store the wrapped object as a "private" attribute (underscore prefix).
        # This is the inner layer that this decorator wraps.
        self._coffee = coffee   # the object this decorator wraps

    def get_description(self) -> str:
        # Default behaviour: just pass through to the wrapped object.
        # Concrete decorators will OVERRIDE this to add their own text.
        return self._coffee.get_description()

    def get_cost(self) -> float:
        # Default behaviour: just pass through to the wrapped object.
        # Concrete decorators will OVERRIDE this to add their own cost.
        return self._coffee.get_cost()


# ---------------------------------------------------------------------------
# Step 4: Concrete Decorators
# Each one calls self._coffee and adds its own contribution.
# ---------------------------------------------------------------------------
# NOTE FOR BEGINNERS: Each decorator below inherits from CoffeeDecorator,
# which means it also inherits the __init__ that stores self._coffee.
# We do NOT need to write __init__ in each decorator — it's inherited.
# We only need to override get_description() and get_cost().

class MilkDecorator(CoffeeDecorator):
    """
    Adds steamed milk to the coffee.

    HOW THE CHAIN WORKS for MilkDecorator(BaseCoffee()):
      get_description():
        - Calls self._coffee.get_description() -> "House Blend Coffee"
        - Appends ", Milk"
        - Returns "House Blend Coffee, Milk"

      get_cost():
        - Calls self._coffee.get_cost() -> 1.00
        - Adds 0.30
        - Returns 1.30
    """

    def get_description(self) -> str:
        # self._coffee.get_description() delegates to the wrapped object.
        # If _coffee is a BaseCoffee, we get "House Blend Coffee".
        # If _coffee is another decorator, we get its accumulated description.
        # Either way, we just add our own ", Milk" on top.
        return self._coffee.get_description() + ", Milk"

    def get_cost(self) -> float:
        # self._coffee.get_cost() gets the cost so far from whatever is wrapped.
        # We add 0.30 on top of that.
        return self._coffee.get_cost() + 0.30


class SugarDecorator(CoffeeDecorator):
    """
    Adds a sugar packet to the coffee.

    KEY INSIGHT: You can apply SugarDecorator TWICE to get double sugar.
    SugarDecorator(SugarDecorator(BaseCoffee())) is perfectly valid.
    Each layer just adds another 0.20 and another ", Sugar". No special
    code needed — the pattern handles it naturally.
    """

    def get_description(self) -> str:
        return self._coffee.get_description() + ", Sugar"

    def get_cost(self) -> float:
        return self._coffee.get_cost() + 0.20


class WhipCreamDecorator(CoffeeDecorator):
    """Adds whipped cream on top."""

    def get_description(self) -> str:
        return self._coffee.get_description() + ", Whip Cream"

    def get_cost(self) -> float:
        return self._coffee.get_cost() + 0.50


class VanillaSyrupDecorator(CoffeeDecorator):
    """
    Adds vanilla syrup — a fourth decorator, added without changing anything.

    Just like with Observer and Factory Method, adding a new option
    (vanilla syrup) required NO changes to existing code. We wrote one
    new class. That's all. Open/Closed Principle again.
    """

    def get_description(self) -> str:
        return self._coffee.get_description() + ", Vanilla Syrup"

    def get_cost(self) -> float:
        return self._coffee.get_cost() + 0.40


# ---------------------------------------------------------------------------
# Step 5: Client / Demo
# ---------------------------------------------------------------------------

def print_order(label: str, coffee: Coffee) -> None:
    """
    Helper to print a formatted order summary.

    NOTE FOR BEGINNERS: The format specifier '<35' means "left-align the
    string in a field 35 characters wide." This lines up the prices on
    the right side regardless of how long the label is.
    """
    # :.2f formats the cost to 2 decimal places (1.50 not 1.5)
    print(f"  {label:<35} ${coffee.get_cost():.2f}")
    print(f"  {'':35} {coffee.get_description()}")


if __name__ == "__main__":
    print("=" * 60)
    print("Decorator Pattern Demo: Coffee Shop")
    print("=" * 60)

    # --- Order 1: Plain coffee, no decorators ---
    print("\n--- Order 1: Plain ---")
    order1 = BaseCoffee()
    # order1 is just a BaseCoffee — no wrapping, no layers.
    print_order("House Blend (plain):", order1)
    # get_cost() -> 1.00, get_description() -> "House Blend Coffee"

    # --- Order 2: Coffee with milk ---
    print("\n--- Order 2: With milk ---")
    order2 = BaseCoffee()
    # We WRAP order2 in a MilkDecorator. Now order2 points to the decorator.
    # MilkDecorator holds BaseCoffee inside it.
    order2 = MilkDecorator(order2)
    # When we call order2.get_cost(), MilkDecorator asks BaseCoffee for its
    # cost (1.00) and adds 0.30, returning 1.30.
    print_order("House Blend + Milk:", order2)

    # --- Order 3: Coffee with milk and sugar ---
    print("\n--- Order 3: With milk and sugar ---")
    order3 = BaseCoffee()
    order3 = MilkDecorator(order3)    # Layer 1: BaseCoffee wrapped in Milk
    order3 = SugarDecorator(order3)   # Layer 2: (Milk+Base) wrapped in Sugar
    # Structure: SugarDecorator -> MilkDecorator -> BaseCoffee
    # get_cost(): Sugar(1.30 + 0.20 = 1.50)
    #             where 1.30 = Milk(1.00 + 0.30)
    #             where 1.00 = BaseCoffee
    print_order("House Blend + Milk + Sugar:", order3)

    # --- Order 4: The full works ---
    print("\n--- Order 4: Fully loaded ---")
    order4 = BaseCoffee()
    order4 = MilkDecorator(order4)         # + $0.30
    order4 = SugarDecorator(order4)        # + $0.20
    order4 = WhipCreamDecorator(order4)    # + $0.50
    order4 = VanillaSyrupDecorator(order4) # + $0.40
    # Structure: Vanilla -> Whip -> Sugar -> Milk -> BaseCoffee
    # Total: 1.00 + 0.30 + 0.20 + 0.50 + 0.40 = 2.40
    print_order("House Blend + all toppings:", order4)

    # --- Order 5: Double sugar (decorator applied twice) ---
    print("\n--- Order 5: Double sugar ---")
    order5 = BaseCoffee()
    order5 = SugarDecorator(order5)
    order5 = SugarDecorator(order5)  # applied twice — valid! Just wraps again.
    # Structure: Sugar -> Sugar -> BaseCoffee
    # Total: 1.00 + 0.20 + 0.20 = 1.40
    print_order("House Blend + Sugar x2:", order5)

    # --- Order 6: Espresso base with different toppings ---
    print("\n--- Order 6: Espresso base ---")
    order6 = Espresso()                    # Different base ($1.50)
    order6 = WhipCreamDecorator(order6)    # + $0.50
    order6 = VanillaSyrupDecorator(order6) # + $0.40
    # The decorators don't know or care that it's Espresso instead of BaseCoffee.
    # They just call self._coffee.get_cost() and add their own. Same logic, any base.
    print_order("Espresso + Whip + Vanilla:", order6)

    # --- Summary: Show cost breakdown for order4 ---
    # This makes the chaining visible: each layer contributes its piece.
    print("\n--- Cost breakdown for Order 4 ---")
    print(f"  Base coffee (House Blend): $1.00")
    print(f"  + Milk:                   $0.30")
    print(f"  + Sugar:                  $0.20")
    print(f"  + Whip Cream:             $0.50")
    print(f"  + Vanilla Syrup:          $0.40")
    print(f"  {'Total:':30} ${order4.get_cost():.2f}")

    print("\n" + "=" * 60)
    print("Key takeaway: Each coffee is a Coffee object regardless of")
    print("how many decorators are stacked. No class explosion — we")
    print("handle all combinations with just 4 small decorator classes.")
    print("=" * 60)
