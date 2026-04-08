"""
============================================================
BUILDER PATTERN — House Construction
============================================================

WHAT IS THE BUILDER PATTERN?
------------------------------
Imagine ordering a custom pizza. You don't just say "give me a pizza."
You specify: size, crust type, sauce, toppings, extra cheese, etc.
The pizza is BUILT step by step based on your choices.

The Builder pattern is the same idea applied to complex objects in code.
Instead of creating an object in one big constructor call with tons of
arguments, you build it step by step using clear, named methods.

THE PROBLEM this pattern solves:
  Imagine creating a House object the "naive" way:
      house = House(4, 2, "gabled", "brick", True, False, True)
  What does that mean? Which argument is which?
  If you add a new option later, you must update every place you call House().
  This is called the "telescoping constructor problem."

THE SOLUTION — Builder pattern:
  house = (HouseBuilder()
           .set_walls(4)
           .set_floors(2)
           .set_roof("gabled")
           .set_material("brick")
           .add_garage()
           .add_garden()
           .build())

  Now each step is NAMED, the order is flexible, steps are OPTIONAL,
  and adding a new option only requires adding ONE new method.

REAL-WORLD ANALOGY — Pizza ordering:
  - The PIZZA is the "Product" (the complex object being built).
  - The ORDER FORM / YOUR WAITER is the "Builder" — it collects each
    choice one at a time and remembers them all.
  - The RESTAURANT MANAGER might say "make a Margherita" or
    "make a Pepperoni Special" — that is the "Director" role.
    The Director knows a preset recipe and uses the builder to execute it.
  - You can also ORDER CUSTOM (use the builder directly) for a unique pizza.

THE THREE ROLES in this pattern:
  1. Product  (House)          — the complex object being constructed
  2. Builder  (HouseBuilder)   — assembles the product step by step
  3. Director (HouseDirector)  — optional; knows preset "recipes" to build

METHOD CHAINING (FLUENT INTERFACE):
  Notice that every builder method returns 'self' (the builder object).
  This allows you to CHAIN calls:
      builder.set_walls(4).set_floors(2).set_roof("gabled").build()
  Each method returns the builder, so you can immediately call another method.
  Without returning self, you would need:
      builder.set_walls(4)
      builder.set_floors(2)
      builder.set_roof("gabled")
      house = builder.build()
  Both work identically — chaining is just more compact and readable.
============================================================
"""


# ===========================================================================
# PRODUCT — the complex object we are building step by step
# ===========================================================================

class House:
    """
    The PRODUCT — the complex object that the Builder will construct.

    KEY DESIGN DECISION: The House itself has NO constructor parameters.
    It starts with sensible defaults for every attribute, and the Builder
    modifies those defaults as needed.

    WHY? Because if House.__init__ had 7 parameters, you would need to
    provide all 7 every time — even for options you don't care about.
    By moving all configuration into the Builder, the House stays simple
    and the Builder provides the flexible construction logic.
    """

    def __init__(self) -> None:
        # Every attribute starts at a sensible default value.
        # The Builder will update these based on what the user configures.

        self.walls:    int   = 4       # number of exterior walls (default: 4)
        self.floors:   int   = 1       # number of storeys (default: 1 = single storey)
        self.roof:     str   = "flat"  # roof style (default: flat)
        self.garage:   bool  = False   # does it have a garage? (default: no)
        self.pool:     bool  = False   # does it have a pool? (default: no)
        self.garden:   bool  = False   # does it have a garden? (default: no)
        self.material: str   = "brick" # wall material (default: brick)

    def __str__(self) -> str:
        """
        Python calls this method when you print() a House object.
        It returns a nicely formatted summary string.

        NOTE FOR BEGINNERS: __str__ is a "magic method" (also called
        a "dunder method" — double underscore on each side). Python uses
        it automatically when you write print(house) or str(house).
        """
        # Build a list of optional features that were enabled.
        features = []
        if self.garage: features.append("garage")
        if self.pool:   features.append("swimming pool")
        if self.garden: features.append("garden")

        # If no extras were added, show "none". Otherwise join them with commas.
        # ", ".join(["garage", "garden"]) → "garage, garden"
        extras = (", ".join(features)) if features else "none"

        # Return a multi-line formatted summary string.
        # The \ at the end of each line means "this string continues on the
        # next line" — it is just for readability in the source code.
        return (
            f"House Summary\n"
            f"  Walls    : {self.walls}\n"
            f"  Floors   : {self.floors}\n"
            f"  Roof     : {self.roof}\n"
            f"  Material : {self.material}\n"
            f"  Extras   : {extras}"
        )


# ===========================================================================
# BUILDER — assembles the House step by step
# ===========================================================================

class HouseBuilder:
    """
    The BUILDER — provides a clear, step-by-step API for constructing a House.

    Every configuration method:
    1. Updates one attribute on the House being built.
    2. Returns 'self' (the builder object) to enable method chaining.

    Call build() at the end to receive the finished House object.

    KEY INSIGHT: The Builder is the only class that directly sets
    attributes on the House. Client code never touches the House directly
    until it calls build(). This keeps construction logic centralized.
    """

    def __init__(self) -> None:
        # Start with a brand-new House with all defaults.
        # The builder "owns" this House until build() is called.
        self._house = House()

    # -----------------------------------------------------------------------
    # Configuration methods — each sets ONE attribute and returns self
    # -----------------------------------------------------------------------

    def set_walls(self, count: int) -> "HouseBuilder":
        """
        Set the number of exterior walls.

        Returns self (the builder) so we can chain another method call:
            builder.set_walls(4).set_floors(2)
                                 ↑
                         This is called on the builder that set_walls() returned.
        """
        self._house.walls = count
        return self  # KEY: returning self enables method chaining

    def set_floors(self, count: int) -> "HouseBuilder":
        """
        Set the number of storeys (floors).

        NOTE FOR BEGINNERS: The return type "HouseBuilder" in quotes is
        a "forward reference" — we write it as a string because Python
        hasn't finished defining HouseBuilder when it reads this line.
        It works fine at runtime; the quotes just prevent a NameError.
        """
        self._house.floors = count
        return self

    def set_roof(self, style: str) -> "HouseBuilder":
        """Set the roof style (e.g. 'flat', 'gabled', 'hip', 'slate')."""
        self._house.roof = style
        return self

    def set_material(self, material: str) -> "HouseBuilder":
        """Set the wall material (e.g. 'brick', 'wood', 'concrete')."""
        self._house.material = material
        return self

    def add_garage(self) -> "HouseBuilder":
        """
        Include a garage.

        Notice this method is named 'add_garage' rather than
        'set_garage(True)'. This is intentional — it reads more
        naturally in a chained call:
            builder.add_garage().add_pool()   ← reads like plain English!
        vs:
            builder.set_garage(True).set_pool(True)  ← less readable
        """
        self._house.garage = True
        return self

    def add_pool(self) -> "HouseBuilder":
        """Include a swimming pool."""
        self._house.pool = True
        return self

    def add_garden(self) -> "HouseBuilder":
        """Include a garden."""
        self._house.garden = True
        return self

    # -----------------------------------------------------------------------
    # Terminal method — returns the finished product
    # -----------------------------------------------------------------------

    def build(self) -> House:
        """
        FINALIZE construction and return the completed House.

        This is the final step in the builder chain.
        After calling build(), you get your finished House object.

        IMPORTANT: After returning the House, we reset the internal
        _house to a fresh House() with all defaults. This means the
        SAME builder object can be reused to build another house!

        Example:
            builder = HouseBuilder()
            house1 = builder.set_floors(1).set_roof("flat").build()
            house2 = builder.set_floors(3).set_roof("slate").build()
            # house1 and house2 are completely independent objects.
        """
        # Save a reference to the completed house
        house = self._house

        # Reset the internal state to a fresh house so this builder
        # can be reused for a new construction project.
        self._house = House()

        # Return the completed house to the caller
        return house


# ===========================================================================
# DIRECTOR — encodes common "recipes" using the builder
# ===========================================================================

class HouseDirector:
    """
    The DIRECTOR — an optional component that knows preset "recipes."

    The Director is essentially a librarian of common configurations.
    It uses a Builder internally and provides named methods for
    commonly requested house types (simple, family, luxury).

    ANALOGY: In a pizza shop, the Director is the "menu." The menu
    knows that a "Margherita" means: tomato sauce, mozzarella, basil.
    You don't have to specify each ingredient — you just say "Margherita."
    But you CAN still order a custom pizza by using the builder directly.

    WHY use a Director?
    - If many parts of your code need a "standard family house," you
      don't want to copy-paste the same 5 builder calls everywhere.
    - The Director centralizes that recipe in one place.
    - If the recipe changes (e.g. family houses now always get a pool),
      you update ONE method in the Director, not every place in your code.

    WHY is the Director OPTIONAL?
    - If you always build custom configurations, you don't need it.
    - The Builder is perfectly usable without the Director.
    """

    def __init__(self, builder: HouseBuilder) -> None:
        # The Director takes a Builder object and uses it to build houses.
        # KEY DESIGN: The Director doesn't create the Builder — it receives
        # one from the outside. This means you can swap in a different
        # Builder subclass later (e.g. "ModernHouseBuilder") without
        # changing the Director.
        self._builder = builder

    def build_simple_house(self) -> House:
        """
        A no-frills starter home: 4 walls, 1 floor, gabled roof, wood.
        Uses the builder's chaining to configure and build in one expression.
        """
        return (
            self._builder          # start with the builder
            .set_walls(4)          # step 1: set walls
            .set_floors(1)         # step 2: set floors
            .set_roof("gabled")    # step 3: set roof style
            .set_material("wood")  # step 4: set material
            .build()               # FINAL STEP: construct and return the House
        )
        # No .add_garage(), .add_pool(), or .add_garden() —
        # they are omitted so they keep their default value of False.

    def build_family_house(self) -> House:
        """
        A practical family home: 4 walls, 2 floors, hip roof, brick,
        with a garage and garden (but no pool).
        """
        return (
            self._builder
            .set_walls(4)
            .set_floors(2)
            .set_roof("hip")
            .set_material("brick")
            .add_garage()   # garages are common in family homes
            .add_garden()   # gardens too
            # Note: .add_pool() is intentionally omitted — no pool
            .build()
        )

    def build_luxury_house(self) -> House:
        """
        A high-end home with every feature: 6 walls, 3 floors, slate roof,
        concrete construction, garage, pool, AND garden.
        """
        return (
            self._builder
            .set_walls(6)
            .set_floors(3)
            .set_roof("slate")
            .set_material("concrete")
            .add_garage()   # all three extras enabled
            .add_pool()
            .add_garden()
            .build()
        )


# ===========================================================================
# DEMO — see the pattern in action
# ===========================================================================

if __name__ == "__main__":

    # Create ONE builder and ONE director.
    # The director uses the builder internally.
    builder  = HouseBuilder()
    director = HouseDirector(builder)
    # KEY: The builder is passed into the director. The director doesn't
    # create its own builder — this is called "Dependency Injection."
    # It means we could pass a different builder type if needed.

    # ------------------------------------------------------------------
    # SCENARIO 1: Use the Director for a preset "simple house" recipe.
    # The Director knows all the steps — we just say "build_simple_house."
    # ------------------------------------------------------------------
    print("=" * 40)
    print("SIMPLE HOUSE (via Director)")
    print("=" * 40)
    simple = director.build_simple_house()
    print(simple)
    # print() calls simple.__str__() automatically to get the text to display

    print()
    print("=" * 40)
    print("FAMILY HOUSE (via Director)")
    print("=" * 40)
    family = director.build_family_house()
    print(family)
    # Note: even though we used the SAME builder object both times,
    # we get TWO separate House objects. The builder resets after each .build().

    print()
    print("=" * 40)
    print("LUXURY HOUSE (via Director)")
    print("=" * 40)
    luxury = director.build_luxury_house()
    print(luxury)

    # ------------------------------------------------------------------
    # SCENARIO 2: Skip the Director and use the Builder DIRECTLY.
    # This is for custom configurations that the Director doesn't cover.
    # KEY: We create a fresh HouseBuilder() here (not reusing the old one).
    # ------------------------------------------------------------------
    print()
    print("=" * 40)
    print("CUSTOM HOUSE (direct Builder use)")
    print("=" * 40)
    custom = (
        HouseBuilder()          # create a fresh builder
        .set_walls(4)
        .set_floors(2)
        .set_roof("gabled")
        .set_material("wood")
        .add_pool()             # pool but no garage — unusual, but possible!
        # Not calling .add_garage() or .add_garden() — they stay False
        .build()
    )
    print(custom)
    # The Builder lets you create ANY combination, even unusual ones.
    # The Director only covers common presets — custom orders go direct to Builder.

    print()
    print("Key point: the House itself has no constructor arguments.")
    print("All complexity lives in the Builder, not the Product.")
    # If House.__init__ took 7 parameters, it would be hard to use.
    # By keeping House simple and moving all logic to HouseBuilder,
    # we get a clean, readable API AND a flexible construction system.
