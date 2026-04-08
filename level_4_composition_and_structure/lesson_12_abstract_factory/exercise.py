"""
CHALLENGE: Furniture Factory
==============================
An interior design application needs to furnish rooms in two styles:
Modern and Victorian.  Each style produces three matching pieces:
Chair, Table, and Sofa.

Rules:
- Create abstract product classes: Chair, Table, Sofa
  Each must have a describe() method that prints a one-line description.
- Create concrete product classes for each style:
    ModernChair, ModernTable, ModernSofa
    VictorianChair, VictorianTable, VictorianSofa
- Create an abstract factory: FurnitureFactory
  with three creation methods: create_chair(), create_table(), create_sofa()
- Create two concrete factories:
    ModernFurnitureFactory    — produces the Modern family
    VictorianFurnitureFactory — produces the Victorian family
- Create an Architect client class:
    __init__(self, factory: FurnitureFactory)
    furnish_room() -> None  : creates chair, table, sofa from the factory
                              and calls describe() on each

Running this file must produce output matching the expected block below.
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Abstract Products
# ---------------------------------------------------------------------------

class Chair(ABC):

    @abstractmethod
    def describe(self) -> None:
        pass


class Table(ABC):

    @abstractmethod
    def describe(self) -> None:
        pass


class Sofa(ABC):

    @abstractmethod
    def describe(self) -> None:
        pass


# ---------------------------------------------------------------------------
# Concrete Products — Modern family
# ---------------------------------------------------------------------------

class ModernChair(Chair):
    pass


class ModernTable(Table):
    pass


class ModernSofa(Sofa):
    pass


# ---------------------------------------------------------------------------
# Concrete Products — Victorian family
# ---------------------------------------------------------------------------

class VictorianChair(Chair):
    pass


class VictorianTable(Table):
    pass


class VictorianSofa(Sofa):
    pass


# ---------------------------------------------------------------------------
# Abstract Factory
# ---------------------------------------------------------------------------

class FurnitureFactory(ABC):

    @abstractmethod
    def create_chair(self) -> Chair:
        pass

    @abstractmethod
    def create_table(self) -> Table:
        pass

    @abstractmethod
    def create_sofa(self) -> Sofa:
        pass


# ---------------------------------------------------------------------------
# Concrete Factories
# ---------------------------------------------------------------------------

class ModernFurnitureFactory(FurnitureFactory):
    pass


class VictorianFurnitureFactory(FurnitureFactory):
    pass


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------

class Architect:
    pass


# ---------------------------------------------------------------------------
# Test block — do not modify below this line
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    print("=== Modern Room ===")
    modern_architect = Architect(ModernFurnitureFactory())
    modern_architect.furnish_room()

    print()
    print("=== Victorian Room ===")
    victorian_architect = Architect(VictorianFurnitureFactory())
    victorian_architect.furnish_room()

    print()
    print("Expected:")
    print("=== Modern Room ===")
    print("Modern Chair: minimalist design, chrome legs, neutral fabric")
    print("Modern Table: glass top, steel frame, clean lines")
    print("Modern Sofa: low profile, modular sections, grey upholstery")
    print()
    print("=== Victorian Room ===")
    print("Victorian Chair: high back, carved oak, velvet cushion")
    print("Victorian Table: dark mahogany, ornate legs, green baize top")
    print("Victorian Sofa: chesterfield style, rolled arms, tufted leather")
