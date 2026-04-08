"""
============================================================
ABSTRACT FACTORY PATTERN — Cross-Platform GUI Toolkit
============================================================

WHAT IS THE ABSTRACT FACTORY PATTERN?
---------------------------------------
Imagine you are furnishing a room. You decide on a style: Modern or Victorian.
If you choose Modern, you want a Modern chair, a Modern table, and a Modern sofa —
all matching each other. You would NOT mix a Victorian sofa with a Modern chair.
The set must be CONSISTENT.

The Abstract Factory pattern is about creating FAMILIES of related objects
that are designed to work together, without specifying which exact products
you are creating.

THE PROBLEM this pattern solves:
  Imagine building a GUI (Graphical User Interface) app that must run on
  both Windows and Mac. Each platform has its own visual style:
    - Windows: sharp edges, blue highlights, Windows sounds
    - Mac: rounded corners, gradients, haptic feedback

  Without Abstract Factory, you might write:
      if platform == "windows":
          button = WindowsButton()
          checkbox = WindowsCheckbox()
      elif platform == "mac":
          button = MacButton()
          checkbox = MacCheckbox()

  This if/elif block must appear EVERY PLACE you create a UI element.
  If you add Linux support, you must find and update every single if/elif.

THE SOLUTION — Abstract Factory:
  Put the "which platform" decision in ONE place (the factory selection).
  Then use the factory everywhere else. The rest of your code NEVER
  mentions Windows or Mac — it just asks the factory for "a button."

  factory = WindowsFactory()   ← ONE decision, in ONE place
  button = factory.create_button()     ← works for ANY platform!
  checkbox = factory.create_checkbox() ← works for ANY platform!

REAL-WORLD ANALOGY — IKEA Furniture Set:
  IKEA sells complete room sets. The "HEMNES" set has a matching bed,
  wardrobe, dresser, and nightstand. The "MALM" set has its own matching versions.

  - Each SET is a "Concrete Factory" (HEMNES factory, MALM factory).
  - Each PIECE OF FURNITURE (bed, wardrobe) is a "Product."
  - The SHOPPER (client code) just picks a set and uses it —
    they never mix a HEMNES wardrobe with a MALM bed.

  You CAN'T accidentally mix products from different factories because
  the factory always returns its own family's products.

THE FOUR ROLES in this pattern:
  1. Abstract Product    — interface for each product TYPE (Button, Checkbox)
  2. Concrete Product    — platform-specific implementation (WindowsButton, MacButton)
  3. Abstract Factory    — blueprint declaring what products a factory can create
  4. Concrete Factory    — platform-specific factory (WindowsFactory, MacFactory)
  + Client (Application) — uses only abstract types; never mentions concrete classes

WHY YOU CAN'T MIX PRODUCTS FROM DIFFERENT FACTORIES:
  The WindowsFactory always creates WindowsButton and WindowsCheckbox together.
  The MacFactory always creates MacButton and MacCheckbox together.
  If you use WindowsFactory, you get a consistent Windows set.
  If you use MacFactory, you get a consistent Mac set.
  You cannot get MacButton + WindowsCheckbox — each factory controls its whole family.
============================================================
"""

# ABC and abstractmethod create "blueprints" that subclasses must implement.
from abc import ABC, abstractmethod


# ===========================================================================
# ABSTRACT PRODUCTS — the interfaces every platform's components must follow
# ===========================================================================

# NOTE FOR BEGINNERS: These abstract classes define WHAT capabilities each
# product type must have, WITHOUT saying HOW they look or work.
# Think of them as "contracts" — Windows and Mac BOTH agree to honour these contracts.

class Button(ABC):
    """
    ABSTRACT PRODUCT — the interface all Button types must implement.

    Every platform's button (Windows, Mac, Linux...) must be able to:
    1. render() — display itself on screen
    2. on_click() — respond to a mouse click

    Client code works with 'Button' references, never 'WindowsButton' or 'MacButton'.
    This means we can swap platforms without changing any client code.
    """

    @abstractmethod
    def render(self) -> None:
        """Draw this button on the screen."""
        pass

    @abstractmethod
    def on_click(self) -> None:
        """Handle a click event on this button."""
        pass


class Checkbox(ABC):
    """
    ABSTRACT PRODUCT — the interface all Checkbox types must implement.

    Every platform's checkbox must be able to:
    1. render() — display itself on screen
    2. toggle() — switch between checked and unchecked state

    Again, client code only ever holds a 'Checkbox' reference, not
    'WindowsCheckbox' or 'MacCheckbox'. This is the key to swappability.
    """

    @abstractmethod
    def render(self) -> None:
        """Draw this checkbox on the screen."""
        pass

    @abstractmethod
    def toggle(self) -> None:
        """Switch between checked and unchecked state."""
        pass


# ===========================================================================
# CONCRETE PRODUCTS — Windows family
# All Windows products are visually consistent with each other.
# ===========================================================================

class WindowsButton(Button):
    """
    CONCRETE PRODUCT — the Windows-style button.

    Implements the Button interface with Windows-specific visuals and behavior.
    The Application class will never see this class directly —
    it only sees 'Button'. But at runtime, this is what gets created
    when using the WindowsFactory.
    """
    def render(self) -> None:
        print("  [Windows Button] Rendering with sharp edges and blue highlight")

    def on_click(self) -> None:
        print("  [Windows Button] Click — Windows click sound effect")


class WindowsCheckbox(Checkbox):
    """
    CONCRETE PRODUCT — the Windows-style checkbox.

    Part of the Windows FAMILY. Because WindowsFactory always creates
    BOTH WindowsButton AND WindowsCheckbox together, the UI stays consistent.
    """
    def render(self) -> None:
        print("  [Windows Checkbox] Rendering square checkbox with checkmark")

    def toggle(self) -> None:
        print("  [Windows Checkbox] Toggled — Windows toggle animation")


# ===========================================================================
# CONCRETE PRODUCTS — Mac family
# All Mac products are visually consistent with each other.
# ===========================================================================

class MacButton(Button):
    """
    CONCRETE PRODUCT — the Mac-style button.

    Notice that MacButton and WindowsButton implement the EXACT SAME INTERFACE
    (both have render() and on_click()), but their implementations are different.
    This is called "polymorphism" — same method name, different behavior.
    """
    def render(self) -> None:
        print("  [Mac Button] Rendering with rounded corners and gradient")

    def on_click(self) -> None:
        print("  [Mac Button] Click — macOS click haptic feedback")


class MacCheckbox(Checkbox):
    """CONCRETE PRODUCT — the Mac-style checkbox. Part of the Mac family."""
    def render(self) -> None:
        print("  [Mac Checkbox] Rendering rounded checkbox with tick")

    def toggle(self) -> None:
        print("  [Mac Checkbox] Toggled — macOS spring animation")


# ===========================================================================
# ABSTRACT FACTORY — declares what a factory can create
# ===========================================================================

class GUIFactory(ABC):
    """
    ABSTRACT FACTORY — the blueprint (interface) that all concrete factories
    must follow.

    This class declares the CREATION METHODS — "I can create a button" and
    "I can create a checkbox." It does NOT say HOW to create them.

    Every concrete factory (WindowsFactory, MacFactory) must implement
    both of these methods. This guarantees that all factories can produce
    a COMPLETE, CONSISTENT set of UI components.

    KEY INSIGHT: The Abstract Factory is what allows client code (Application)
    to work with ANY factory without knowing which one it has.
    The Application only calls create_button() and create_checkbox() —
    it doesn't care if the factory is Windows or Mac.
    """

    @abstractmethod
    def create_button(self) -> Button:
        """Create and return a platform-appropriate Button."""
        pass

    @abstractmethod
    def create_checkbox(self) -> Checkbox:
        """Create and return a platform-appropriate Checkbox."""
        pass


# ===========================================================================
# CONCRETE FACTORIES — one per platform; each produces a matching family
# ===========================================================================

class WindowsFactory(GUIFactory):
    """
    CONCRETE FACTORY — produces the Windows UI component family.

    When you call create_button(), you get a WindowsButton.
    When you call create_checkbox(), you get a WindowsCheckbox.
    Both are from the SAME Windows family — they look consistent together.

    KEY: The return TYPE is the ABSTRACT type (Button, Checkbox), not the
    concrete type (WindowsButton, WindowsCheckbox). This means client code
    that uses the factory only sees the abstract type and stays decoupled.
    """

    def create_button(self) -> Button:
        # Create and return a Windows-specific button
        return WindowsButton()

    def create_checkbox(self) -> Checkbox:
        # Create and return a Windows-specific checkbox
        return WindowsCheckbox()


class MacFactory(GUIFactory):
    """
    CONCRETE FACTORY — produces the macOS UI component family.

    This is structurally IDENTICAL to WindowsFactory, just producing
    Mac-specific products. Adding a new platform is as simple as:
    1. Create MacButton, MacCheckbox, etc. (concrete products)
    2. Create MacFactory (concrete factory)
    Zero changes to existing code!
    """

    def create_button(self) -> Button:
        return MacButton()

    def create_checkbox(self) -> Checkbox:
        return MacCheckbox()


# ===========================================================================
# CLIENT — uses only the abstract factory and abstract product interfaces
# ===========================================================================

class Application:
    """
    The CLIENT — the code that USES the factory and its products.

    KEY INSIGHT: Application only knows about:
    - GUIFactory (abstract)  — for creating components
    - Button (abstract)      — for using buttons
    - Checkbox (abstract)    — for using checkboxes

    Application NEVER mentions:
    - WindowsFactory, MacFactory, WindowsButton, MacButton, etc.

    This means:
    - Swap out the factory → the entire app changes visuals automatically.
    - Add a new platform → create a new factory and product classes.
      The Application class is UNTOUCHED.

    This is the "Open/Closed Principle":
    OPEN for extension (add new platforms) but CLOSED for modification
    (don't touch existing Application code to support new platforms).
    """

    def __init__(self, factory: GUIFactory) -> None:
        # The factory is INJECTED (passed in from outside) rather than
        # created inside this class. This is "Dependency Injection."
        # It means the Application doesn't decide which platform to use —
        # that decision is made by whoever creates the Application object.

        # We ask the factory to create our components.
        # The types stored are ABSTRACT (Button, Checkbox), not concrete.
        self._button:   Button   = factory.create_button()
        self._checkbox: Checkbox = factory.create_checkbox()
        # At this point, self._button might be a WindowsButton or a MacButton,
        # but Application doesn't know (or care!) which one.

    def render_ui(self) -> None:
        """Display all UI components. Works identically for any platform."""
        print("Rendering UI components:")
        self._button.render()    # calls WindowsButton.render() or MacButton.render()
        self._checkbox.render()  # calls the appropriate platform's render()

    def simulate_interaction(self) -> None:
        """Simulate user interactions. Works identically for any platform."""
        print("Simulating user interactions:")
        self._button.on_click()  # platform-appropriate click behavior
        self._checkbox.toggle()  # platform-appropriate toggle behavior


# ===========================================================================
# DEMO — the pattern in action
# ===========================================================================

def create_application(platform: str) -> Application:
    """
    The "factory selection" function — the ONE place in the code
    that decides which factory to use.

    All other code (Application, render_ui, etc.) never makes this decision.
    If you need to add Linux support, you:
    1. Add "linux": LinuxFactory to the factories dict.
    2. Create LinuxFactory, LinuxButton, LinuxCheckbox.
    That is it — no other changes needed!

    NOTE FOR BEGINNERS: This dictionary approach is a clean Python idiom.
    'factories[platform]' looks up the class (e.g. WindowsFactory).
    'factories[platform]()' then CALLS that class to create an instance.
    """
    factories = {
        "windows": WindowsFactory,
        "mac":     MacFactory,
    }
    if platform not in factories:
        raise ValueError(f"Unknown platform: {platform!r}")
    return Application(factories[platform]())
    # factories[platform]   → the class (e.g. WindowsFactory)
    # factories[platform]() → creates an instance (e.g. WindowsFactory())
    # Application(...)      → passes that factory to Application's __init__


if __name__ == "__main__":

    # ------------------------------------------------------------------
    # SCENARIO 1: Run on Windows.
    # create_application("windows") creates a WindowsFactory, passes it
    # to Application. Application gets Windows-styled components.
    # ------------------------------------------------------------------
    print("=" * 50)
    print("Running on WINDOWS")
    print("=" * 50)
    win_app = create_application("windows")
    win_app.render_ui()
    print()
    win_app.simulate_interaction()

    print()

    # ------------------------------------------------------------------
    # SCENARIO 2: Run on Mac.
    # IDENTICAL code — just a different string passed to create_application.
    # The Application.render_ui() and simulate_interaction() code is
    # EXACTLY the same as above. Only the factory changes.
    # ------------------------------------------------------------------
    print("=" * 50)
    print("Running on MAC")
    print("=" * 50)
    mac_app = create_application("mac")
    mac_app.render_ui()
    print()
    mac_app.simulate_interaction()

    print()
    print("Key point: Application.render_ui() and simulate_interaction()")
    print("are IDENTICAL in both cases. The factory swap changes everything")
    print("without touching a single line of application logic.")
    # This is the whole promise of the Abstract Factory pattern:
    # Change the FACTORY, and the entire "family" of products changes with it.
    # The client code (Application) never needs to know about the swap.
