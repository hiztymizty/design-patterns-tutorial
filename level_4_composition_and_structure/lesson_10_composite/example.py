"""
============================================================
COMPOSITE PATTERN — Restaurant Menu System
============================================================

WHAT IS THE COMPOSITE PATTERN?
--------------------------------
Imagine a restaurant menu. A menu has sections (Appetizers, Mains,
Desserts). Each section has items (Bruschetta, Burger, Tiramisu).
But here is the interesting part: a section CAN ALSO contain
other sections! For example, "Today's Specials" might sit inside
"Main Course", making it a sub-section.

So you have a tree structure:
    Menu (root)
    ├── Appetizers (category)
    │   ├── Bruschetta (item)
    │   └── Calamari (item)
    ├── Main Course (category)
    │   ├── Burger (item)
    │   └── Today's Specials (sub-category!)
    │       └── Salmon (item)
    └── Desserts (category)
        └── Tiramisu (item)

THE PROBLEM this pattern solves:
  Without Composite, you would need to write DIFFERENT code to handle
  individual items vs. categories. You would be constantly checking:
  "Is this a MenuItem or a MenuCategory?" and writing separate branches
  for each case.

THE SOLUTION — the Composite pattern:
  Give BOTH individual items AND groups the EXACT SAME interface
  (the same methods). Then your code doesn't care whether it is talking
  to a single item or a whole category — it just calls the same method!

REAL-WORLD ANALOGY — File System:
  Think about files and folders on your computer.
  - A FILE has a size (e.g. 5 MB).
  - A FOLDER also has a size, but its size is the sum of everything inside it.
  - A folder can contain files AND other folders.
  If you right-click ANY item (file or folder) and pick "Properties",
  you always see a size. You don't need to know in advance whether you
  clicked a file or a folder — the interface is the same!
  That is the Composite pattern.

THE THREE ROLES in this pattern:
  1. Component  (MenuComponent) — the shared interface / blueprint
  2. Leaf       (MenuItem)      — a single item with no children
  3. Composite  (MenuCategory)  — a group that holds other Components

WHAT YOU WILL SEE:
  - get_total_price() called on a single item returns that item's price.
  - get_total_price() called on a category returns the SUM of all items
    inside it — even if those items are themselves categories (recursive!).
  - The SAME LINE OF CODE works for both cases.
============================================================
"""

# 'abc' stands for Abstract Base Classes — a Python module that helps
# us define "interface blueprints" that other classes MUST follow.
from abc import ABC, abstractmethod


# ===========================================================================
# COMPONENT — the shared interface for ALL nodes in the menu tree
# ===========================================================================

# NOTE FOR BEGINNERS: What is ABC?
#   When a class inherits from ABC (like "class MenuComponent(ABC):"),
#   it becomes an "abstract class" — a blueprint you cannot create directly.
#   Think of it like an architectural blueprint: you can't LIVE in a blueprint,
#   but you can BUILD a house from it.
#   The purpose: force every subclass to provide specific methods.

class MenuComponent(ABC):
    """
    The COMPONENT — the shared interface (blueprint) for every node
    in the menu tree.

    Both MenuItem (leaf) and MenuCategory (composite) will inherit from
    this class. Because they share this interface, we can treat them
    identically in our code — we never need to check "which type is this?"
    """

    # NOTE FOR BEGINNERS: What is @abstractmethod?
    #   The @abstractmethod decorator means: "every class that inherits from me
    #   MUST implement this method." If a subclass forgets to implement it,
    #   Python will raise an error when you try to create an object of that class.
    #   It is like a contract: "I promise to provide this method."

    @abstractmethod
    def display(self, indent: int = 0) -> None:
        """
        Print this node to the screen, indented to show its depth in the tree.

        'indent' is a number of spaces to print before the item.
        The deeper in the tree, the larger 'indent' is.

        NOTE FOR BEGINNERS: 'indent: int = 0' means the parameter 'indent'
        has a DEFAULT VALUE of 0. So you can call display() with no arguments
        and it defaults to no indentation, or call display(indent=4) to
        indent by 4 spaces.
        """

    @abstractmethod
    def get_total_price(self) -> float:
        """
        Return the total price of this node AND all its descendants.

        For a leaf (single item): just return its own price.
        For a composite (category): return the SUM of all children's prices.

        KEY INSIGHT: This is why the Composite pattern is powerful.
        The caller doesn't need to know what type of node they have —
        they just call get_total_price() and get a sensible answer either way.
        """


# ===========================================================================
# LEAF — a single menu item with no children
# ===========================================================================

# NOTE FOR BEGINNERS: When a class "inherits" from another class
# (written as "class MenuItem(MenuComponent):"), it receives all the
# structure of the parent and MUST implement any abstract methods.
# Here, MenuItem inherits from MenuComponent, so it MUST implement
# display() and get_total_price().

class MenuItem(MenuComponent):
    """
    A LEAF node: represents one dish on the menu.

    "Leaf" in tree terminology means a node with NO children.
    A MenuItem has a name and a price, but it cannot contain other
    MenuItems or MenuCategories — it is the end of the line.

    Real-world analogy: a single file on your computer.
    It has a size, it has a name, but it cannot contain other files.
    """

    # NOTE FOR BEGINNERS: __init__ is the "constructor" — the method
    # Python calls automatically when you create a new object.
    # 'self' refers to the object being created.
    # 'description: str = ""' means description is optional — if you
    # don't provide it, it defaults to an empty string "".

    def __init__(self, name: str, price: float, description: str = "") -> None:
        # Store the values passed in as attributes on this object.
        # 'self.name' means "this object's name attribute".
        self.name = name
        self.price = price
        self.description = description

    def display(self, indent: int = 0) -> None:
        """
        Print this menu item with its price, indented by 'indent' spaces.

        Example output (indent=4):
            - Bruschetta: $6.50  (Toasted bread with tomatoes)
        """
        # " " * indent creates a string of 'indent' spaces.
        # E.g. " " * 4 → "    " (four spaces)
        prefix = " " * indent

        # NOTE FOR BEGINNERS: This is an f-string (formatted string).
        # Anything inside { } gets evaluated and inserted into the string.
        # f"Hello {name}" would produce "Hello Alice" if name = "Alice".

        # Only show the description part if a description was provided.
        # 'if self.description' is True when the string is non-empty.
        desc_part = f"  ({self.description})" if self.description else ""

        # :.2f means "format this float with 2 decimal places"
        # So 6.5 becomes "6.50"
        print(f"{prefix}- {self.name}: ${self.price:.2f}{desc_part}")

    def get_total_price(self) -> float:
        """
        A leaf's total price is simply its own price — no children to add up.
        This is the BASE CASE in our recursive pattern (more on recursion below).
        """
        return self.price


# ===========================================================================
# COMPOSITE — a category that holds other MenuComponents
# ===========================================================================

class MenuCategory(MenuComponent):
    """
    A COMPOSITE node: a named category that CAN CONTAIN other MenuComponents.

    "Composite" means "made of parts." A MenuCategory is made of:
    - MenuItems (leaf nodes), and/or
    - Other MenuCategories (nested composite nodes)

    KEY INSIGHT: Notice that MenuCategory stores a list of MenuComponent
    objects — NOT a list of MenuItem or MenuCategory specifically.
    This means it can hold ANY type that implements the MenuComponent
    interface. That is the whole point!

    Real-world analogy: a folder on your computer.
    It can contain files AND other folders (sub-folders).
    """

    def __init__(self, name: str, description: str = "") -> None:
        self.name = name
        self.description = description

        # This list will hold the children — could be MenuItem objects,
        # MenuCategory objects, or a mix of both.
        # NOTE FOR BEGINNERS: list[MenuComponent] is a "type hint" — it
        # tells us (and our editor) what type of things the list contains.
        # Python doesn't enforce this at runtime, but it helps readability.
        self._children: list[MenuComponent] = []

        # WHY the underscore in _children?
        # The underscore prefix is a Python convention meaning "this is
        # intended to be private — don't mess with it from outside the class."
        # It is not enforced by Python, just a polite signal to other developers.

    def add(self, component: MenuComponent) -> "MenuCategory":
        """
        Add a child component (a MenuItem or another MenuCategory).

        Returns 'self' (this same category object) so you can CHAIN calls:
            drinks.add(soda).add(juice).add(coffee)
        That is called "method chaining" or a "fluent interface."
        Each .add() call returns the category, so you can immediately
        call .add() again on the result.

        NOTE FOR BEGINNERS: Why "MenuCategory" in quotes?
        When Python reads this class definition top-to-bottom, it hasn't
        finished defining MenuCategory yet when it sees the return type.
        Writing it as a string "MenuCategory" is a "forward reference" —
        Python will look it up later once the class is fully defined.
        """
        self._children.append(component)
        return self  # returning self enables method chaining

    def remove(self, component: MenuComponent) -> None:
        """
        Remove a child component from this category.

        Practical use: a menu item is discontinued, so you remove it from
        its parent category without rebuilding the whole menu.
        """
        self._children.remove(component)

    def display(self, indent: int = 0) -> None:
        """
        Print this category's name, then display ALL its children.

        KEY INSIGHT — RECURSION:
        When this method calls 'child.display(indent + 2)', and that child
        is itself a MenuCategory, that child's display() method will also
        loop through ITS children and call display() on them too.
        This keeps going until it reaches leaf nodes (MenuItems), which
        have no children to recurse into.

        Recursion = a function that calls itself (or a method that triggers
        another call of the same method further down the tree).

        Think of it like Russian nesting dolls — each doll opens to reveal
        another doll, until you reach the smallest one that doesn't open.
        """
        prefix = " " * indent
        desc_part = f" — {self.description}" if self.description else ""

        # Print the category header with a visual box bracket style
        print(f"{prefix}[{self.name}]{desc_part}")

        # Loop through every child and display it, indented 2 more spaces.
        # Each child handles its OWN display() logic — we don't need to
        # know whether it's a MenuItem or a MenuCategory. That's the power
        # of a shared interface!
        for child in self._children:
            child.display(indent + 2)
            #              ^^^^^^^^
            # indent increases by 2 each level deeper in the tree,
            # creating the visual indentation that shows hierarchy.

    def get_total_price(self) -> float:
        """
        Return the sum of prices of ALL items in this category,
        including items inside nested sub-categories.

        KEY INSIGHT — RECURSIVE SUMMATION:
        'sum(child.get_total_price() for child in self._children)'
        is a "generator expression" — it calls get_total_price() on
        each child and adds up all the results.

        If a child is a MenuItem: it returns its own price (base case).
        If a child is a MenuCategory: it calls THIS same method again
        on its own children (recursive case).

        The recursion automatically handles any depth of nesting!
        You could have categories 10 levels deep, and this would still
        give the correct total without any extra code.
        """
        # 'sum(... for ... in ...)' is Python's elegant way to sum up
        # values from a list. It is equivalent to:
        #
        #   total = 0
        #   for child in self._children:
        #       total += child.get_total_price()
        #   return total
        #
        # The generator expression is just shorter and more "Pythonic."
        return sum(child.get_total_price() for child in self._children)


# ===========================================================================
# DEMO — see the pattern in action
# ===========================================================================

if __name__ == "__main__":
    # NOTE FOR BEGINNERS: 'if __name__ == "__main__":' means
    # "only run this code if THIS file is run directly."
    # If another file imports this file, this block is skipped.
    # It is the standard Python way to write "demo / test" code.

    # ------------------------------------------------------------------
    # STEP 1: Build individual menu items (LEAF nodes)
    # These have NO children — they are the "bottom" of our tree.
    # ------------------------------------------------------------------

    # Appetizers
    bruschetta   = MenuItem("Bruschetta",       6.50,  "Toasted bread with tomatoes")
    calamari     = MenuItem("Calamari",         8.00,  "Fried squid rings")
    soup         = MenuItem("Soup of the Day",  5.00)
    # Notice soup has no description — the default "" is used.

    # Main courses
    burger       = MenuItem("Classic Burger",  12.00,  "Beef patty, lettuce, tomato")
    pasta        = MenuItem("Penne Arrabbiata", 11.00,  "Spicy tomato sauce")
    salmon       = MenuItem("Grilled Salmon",  16.50,  "With lemon butter")

    # Desserts
    tiramisu     = MenuItem("Tiramisu",         6.00,  "Classic Italian dessert")
    cheesecake   = MenuItem("Cheesecake",       5.50,  "New York style")

    # Drinks
    soda         = MenuItem("Soda",             2.00)
    juice        = MenuItem("Fresh Juice",      3.50)
    coffee       = MenuItem("Coffee",           2.50)

    # ------------------------------------------------------------------
    # STEP 2: Build COMPOSITE categories and add leaf items to them.
    # Notice the chaining: drinks.add(soda).add(juice).add(coffee)
    # Each .add() returns the 'drinks' object, so we can keep calling .add().
    # ------------------------------------------------------------------

    drinks = MenuCategory("Drinks", "Hot & cold beverages")
    drinks.add(soda).add(juice).add(coffee)
    # This is the same as:
    #   drinks.add(soda)
    #   drinks.add(juice)
    #   drinks.add(coffee)
    # But the chaining style is cleaner and more readable.

    appetizers = MenuCategory("Appetizers", "Start your meal right")
    appetizers.add(bruschetta).add(calamari).add(soup)

    mains = MenuCategory("Main Course", "Hearty dishes")
    mains.add(burger).add(pasta).add(salmon)

    desserts = MenuCategory("Desserts", "Sweet endings")
    desserts.add(tiramisu).add(cheesecake)

    # A combo meal: a composite that contains BOTH individual items
    # AND could contain sub-categories (showing the pattern's flexibility)
    combo_drink  = MenuItem("Combo Soda",       1.50,  "Included with combo")
    combo_burger = MenuItem("Combo Burger",     9.00,  "Slightly smaller patty")
    combo_meal   = MenuCategory("Combo Meal", "Burger + fries + drink")
    combo_meal.add(combo_burger).add(combo_drink)

    # ------------------------------------------------------------------
    # STEP 3: Build the ROOT composite — a category that contains
    # other categories. This is the "full tree."
    # ------------------------------------------------------------------

    # The root is just another MenuCategory — no special treatment needed!
    # KEY INSIGHT: The root, categories, and leaf items all share the
    # SAME interface. The root doesn't know or care what it contains.
    full_menu = MenuCategory("GRAND CAFE MENU", "Full dine-in menu")
    full_menu.add(appetizers)   # adding a COMPOSITE (category) as a child
    full_menu.add(mains)        # adding another COMPOSITE
    full_menu.add(desserts)     # adding another COMPOSITE
    full_menu.add(drinks)       # adding another COMPOSITE
    full_menu.add(combo_meal)   # adding another COMPOSITE

    # ------------------------------------------------------------------
    # STEP 4: Display the entire menu tree with ONE method call.
    # display() will recursively display every level of the tree.
    # ------------------------------------------------------------------

    print("=" * 50)
    full_menu.display()
    # This single call triggers a cascade:
    #   full_menu.display() loops through its 5 children...
    #     appetizers.display() loops through its 3 children...
    #       bruschetta.display() → prints one line (BASE CASE, no children)
    #       calamari.display()   → prints one line
    #       soup.display()       → prints one line
    #     mains.display() loops through its 3 children...
    #       ... and so on for every level
    print("=" * 50)

    # ------------------------------------------------------------------
    # STEP 5: Call get_total_price() on DIFFERENT levels of the tree.
    # KEY INSIGHT: The SAME method call works whether you are talking to
    # a single leaf item, a sub-category, or the entire menu.
    # This is the payoff of the Composite pattern!
    # ------------------------------------------------------------------

    print(f"\nTotal price of full menu:  ${full_menu.get_total_price():.2f}")
    # full_menu.get_total_price() sums EVERY item in the whole menu.

    print(f"Total price of appetizers: ${appetizers.get_total_price():.2f}")
    # appetizers.get_total_price() sums only the items in that category.

    print(f"Total price of combo meal: ${combo_meal.get_total_price():.2f}")
    # combo_meal.get_total_price() sums just the combo items.

    print(f"Price of one burger:       ${burger.get_total_price():.2f}")
    # burger.get_total_price() returns just the burger's own price.
    # Notice we call the EXACT SAME METHOD on a single leaf item!
    # The Composite pattern means we never need to write:
    #   if isinstance(item, MenuItem): ... else if isinstance(item, MenuCategory): ...

    print()
    print("Notice: the same method call works on a single item,")
    print("a category, or the entire menu. That is the Composite pattern.")
