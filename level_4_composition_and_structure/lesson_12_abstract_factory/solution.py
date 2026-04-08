"""
============================================================
SOLUTION: Furniture Factory — Abstract Factory Pattern
============================================================

WHAT THIS FILE DEMONSTRATES:
  The Abstract Factory pattern applied to a FURNITURE SHOWROOM.

  A room needs CONSISTENT furniture — you want all pieces from the
  same style. This solution has two styles: Modern and Victorian.

  Modern style:    chrome legs, glass tops, minimalist design
  Victorian style: carved oak, mahogany, ornate/decorative design

  The Abstract Factory guarantees you never accidentally mix styles —
  a ModernFurnitureFactory ONLY creates Modern pieces, a
  VictorianFurnitureFactory ONLY creates Victorian pieces.

COMPARISON TO THE GUI EXAMPLE:
  GUI Toolkit Example      →  Furniture Example
  Button, Checkbox         →  Chair, Table, Sofa  (abstract products)
  WindowsButton, MacButton →  ModernChair, VictorianChair  (concrete products)
  GUIFactory               →  FurnitureFactory  (abstract factory)
  WindowsFactory, MacFactory → ModernFurnitureFactory, VictorianFurnitureFactory
  Application              →  Architect  (client code)

  The Furniture example adds a THIRD product type (Sofa) to show that
  Abstract Factory can manage families of any size — 2, 3, or more products.

THE "OPEN/CLOSED PRINCIPLE" IN ACTION:
  If you need an Art Deco style later, you add:
  - ArtDecoChair, ArtDecoTable, ArtDecoSofa  (3 new classes)
  - ArtDecoFurnitureFactory                  (1 new class)
  You change ZERO existing classes. Existing code is "closed" for modification
  but "open" for extension. This is one of the biggest benefits of this pattern.
============================================================
"""

from abc import ABC, abstractmethod


# ===========================================================================
# ABSTRACT PRODUCTS — one interface per product TYPE
# ===========================================================================

class Chair(ABC):
    """
    ABSTRACT PRODUCT — the interface all chair types must implement.

    Any chair (Modern, Victorian, Art Deco...) must be able to describe itself.
    The Architect class will hold 'Chair' references, not 'ModernChair' references,
    which means the Architect works with ANY chair style.
    """
    @abstractmethod
    def describe(self) -> None:
        """Print a description of this chair's style and materials."""
        pass


class Table(ABC):
    """
    ABSTRACT PRODUCT — the interface all table types must implement.

    Same idea as Chair: the Architect holds a 'Table' reference (not 'ModernTable'),
    so it can work with any table style without knowing which one it has.
    """
    @abstractmethod
    def describe(self) -> None:
        """Print a description of this table's style and materials."""
        pass


class Sofa(ABC):
    """
    ABSTRACT PRODUCT — the interface all sofa types must implement.

    The third product in our family. A factory must create all three
    (Chair, Table, Sofa) to furnish a complete room consistently.
    """
    @abstractmethod
    def describe(self) -> None:
        """Print a description of this sofa's style and materials."""
        pass


# ===========================================================================
# CONCRETE PRODUCTS — Modern family
# All three Modern products share the same visual language: minimal, clean, chrome.
# ===========================================================================

class ModernChair(Chair):
    """
    CONCRETE PRODUCT — a Modern-style chair.
    Part of the Modern FAMILY. Always created by ModernFurnitureFactory.
    """
    def describe(self) -> None:
        print("Modern Chair: minimalist design, chrome legs, neutral fabric")


class ModernTable(Table):
    """
    CONCRETE PRODUCT — a Modern-style table.
    Part of the Modern FAMILY. Matches ModernChair and ModernSofa visually.
    """
    def describe(self) -> None:
        print("Modern Table: glass top, steel frame, clean lines")


class ModernSofa(Sofa):
    """
    CONCRETE PRODUCT — a Modern-style sofa.
    Part of the Modern FAMILY. All three Modern products look great together.
    """
    def describe(self) -> None:
        print("Modern Sofa: low profile, modular sections, grey upholstery")


# ===========================================================================
# CONCRETE PRODUCTS — Victorian family
# All three Victorian products share the same visual language: ornate, dark wood, velvet.
# ===========================================================================

class VictorianChair(Chair):
    """
    CONCRETE PRODUCT — a Victorian-style chair.
    Part of the Victorian FAMILY. Always created by VictorianFurnitureFactory.

    KEY: VictorianChair and ModernChair both implement the same Chair interface.
    They are completely different visually, but the Architect doesn't care —
    it just calls describe() on whatever Chair it was given.
    """
    def describe(self) -> None:
        print("Victorian Chair: high back, carved oak, velvet cushion")


class VictorianTable(Table):
    """CONCRETE PRODUCT — a Victorian-style table. Part of the Victorian FAMILY."""
    def describe(self) -> None:
        print("Victorian Table: dark mahogany, ornate legs, green baize top")


class VictorianSofa(Sofa):
    """CONCRETE PRODUCT — a Victorian-style sofa. Part of the Victorian FAMILY."""
    def describe(self) -> None:
        print("Victorian Sofa: chesterfield style, rolled arms, tufted leather")


# ===========================================================================
# ABSTRACT FACTORY — the blueprint for all furniture factories
# ===========================================================================

class FurnitureFactory(ABC):
    """
    ABSTRACT FACTORY — declares what a furniture factory must be able to create.

    Any concrete factory (Modern, Victorian, Art Deco...) MUST provide methods
    to create all three product types: Chair, Table, and Sofa.

    This GUARANTEES completeness — you cannot have a factory that only
    creates chairs and forgets tables. The abstract methods enforce the contract.

    WHY does the Architect accept a 'FurnitureFactory' (abstract) rather than
    'ModernFurnitureFactory' (concrete)?
    Because that means the SAME Architect class can furnish a room in ANY style —
    just pass it a different factory. No changes to Architect needed!
    """

    @abstractmethod
    def create_chair(self) -> Chair:
        """Create and return a style-appropriate Chair."""
        pass

    @abstractmethod
    def create_table(self) -> Table:
        """Create and return a style-appropriate Table."""
        pass

    @abstractmethod
    def create_sofa(self) -> Sofa:
        """Create and return a style-appropriate Sofa."""
        pass


# ===========================================================================
# CONCRETE FACTORIES — one per style; each returns its own family
# ===========================================================================

class ModernFurnitureFactory(FurnitureFactory):
    """
    CONCRETE FACTORY — creates the complete Modern furniture family.

    Notice: every method returns a CONCRETE Modern object, but the return
    TYPE annotation says Chair / Table / Sofa (abstract). This means
    client code that calls create_chair() sees only 'Chair', never 'ModernChair'.
    This is the key to keeping client code decoupled from concrete types.
    """

    def create_chair(self) -> Chair:
        return ModernChair()

    def create_table(self) -> Table:
        return ModernTable()

    def create_sofa(self) -> Sofa:
        return ModernSofa()


class VictorianFurnitureFactory(FurnitureFactory):
    """
    CONCRETE FACTORY — creates the complete Victorian furniture family.

    Structurally IDENTICAL to ModernFurnitureFactory, just producing
    different (Victorian) products. The Architect cannot tell the difference —
    it just calls the same abstract methods and gets Victorian furniture.
    """

    def create_chair(self) -> Chair:
        return VictorianChair()

    def create_table(self) -> Table:
        return VictorianTable()

    def create_sofa(self) -> Sofa:
        return VictorianSofa()


# ===========================================================================
# CLIENT — the Architect who uses the factory to furnish rooms
# ===========================================================================

class Architect:
    """
    The CLIENT — uses a factory to furnish a room without knowing the style.

    KEY INSIGHT: Architect holds:
    - self._chair  → type 'Chair'  (abstract)
    - self._table  → type 'Table'  (abstract)
    - self._sofa   → type 'Sofa'   (abstract)

    It does NOT hold:
    - ModernChair, VictorianChair, etc. (concrete)

    This means the Architect is completely style-agnostic. Pass it a
    ModernFurnitureFactory and the room is Modern. Pass it a
    VictorianFurnitureFactory and the room is Victorian. The Architect
    code is NEVER changed — only the factory passed in changes.

    This is called "programming to interfaces, not implementations."
    """

    def __init__(self, factory: FurnitureFactory) -> None:
        # The factory is passed in from outside (Dependency Injection).
        # We ask the factory to create all three furniture pieces.
        # Because the factory is abstract, this works for ANY style.
        self._chair: Chair = factory.create_chair()
        self._table: Table = factory.create_table()
        self._sofa:  Sofa  = factory.create_sofa()
        # At this point, _chair might be ModernChair or VictorianChair —
        # but the Architect doesn't know, and doesn't need to know.

    def furnish_room(self) -> None:
        """
        Describe all furniture in the room.

        This method is IDENTICAL regardless of which factory was used.
        The polymorphism (each object's own describe() method) handles
        the visual differences automatically.
        """
        self._chair.describe()  # calls ModernChair.describe() or VictorianChair.describe()
        self._table.describe()  # calls the appropriate table's describe()
        self._sofa.describe()   # calls the appropriate sofa's describe()


# ===========================================================================
# DEMO — see two different factories furnishing two different rooms
# ===========================================================================

if __name__ == "__main__":

    # ------------------------------------------------------------------
    # ROOM 1: Modern style
    # ModernFurnitureFactory creates all Modern pieces.
    # The Architect furnish_room() method is the SAME code either way.
    # ------------------------------------------------------------------
    print("=== Modern Room ===")
    modern_architect = Architect(ModernFurnitureFactory())
    modern_architect.furnish_room()
    # OUTPUT:
    #   Modern Chair: minimalist design, chrome legs, neutral fabric
    #   Modern Table: glass top, steel frame, clean lines
    #   Modern Sofa: low profile, modular sections, grey upholstery

    print()

    # ------------------------------------------------------------------
    # ROOM 2: Victorian style
    # Same Architect class, different factory. Everything changes.
    # ------------------------------------------------------------------
    print("=== Victorian Room ===")
    victorian_architect = Architect(VictorianFurnitureFactory())
    victorian_architect.furnish_room()
    # OUTPUT:
    #   Victorian Chair: high back, carved oak, velvet cushion
    #   Victorian Table: dark mahogany, ornate legs, green baize top
    #   Victorian Sofa: chesterfield style, rolled arms, tufted leather

    print()

    # ------------------------------------------------------------------
    # EXPLANATION: Adding a new style (Art Deco)
    # This shows the "Open/Closed Principle" benefit of Abstract Factory.
    # ------------------------------------------------------------------
    print("--- Adding a new style (Art Deco) ---")
    print("Would only require:")
    print("  1. ArtDecoChair, ArtDecoTable, ArtDecoSofa  (3 new classes)")
    print("  2. ArtDecoFurnitureFactory                  (1 new class)")
    print("  Zero changes to Architect, FurnitureFactory, or existing families.")
    print("  This is the Open/Closed Principle in action.")
    # Open/Closed Principle:
    # OPEN for extension: you can ADD new furniture styles freely.
    # CLOSED for modification: you don't CHANGE any existing class to do it.
    # This keeps existing, tested code safe and stable while still allowing growth.
