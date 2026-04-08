// =============================================================================
// Abstract Factory Pattern — Cross-Platform UI Toolkit
// =============================================================================
//
// In Python the Abstract Factory is usually expressed with abstract base
// classes (ABC) or simply by convention (duck typing). Java expresses it
// more naturally with INTERFACES.
//
// What is a Java interface?
//   An interface is a pure contract — a list of method signatures with no
//   implementation. Any class that says "implements MyInterface" must provide
//   bodies for every method listed. Think of it like Python's Protocol or a
//   strict ABC where every method is @abstractmethod.
//
//   Python (duck-typed, no enforcement):
//     class Button:
//         def click(self): raise NotImplementedError
//         def render(self): raise NotImplementedError
//
//   Java (compile-time enforcement):
//     interface Button {
//         void click();
//         void render();
//     }
//
// Why does the type system matter here?
//   If you accidentally pair a WindowsButton with a MacCheckbox, Java's
//   compiler refuses to build the program. In Python that mismatch would
//   only surface at runtime — or silently produce wrong behaviour.
// =============================================================================

// =============================================================================
// PRODUCT INTERFACES
// These define what every Button and every Checkbox must be able to do,
// regardless of which platform created them.
// =============================================================================

// 'interface' replaces 'abstract class' when there is NO shared state or
// default logic — it is a pure list of capabilities.
interface Button {
    void click();    // Every button must handle a click
    void render();   // Every button must know how to draw itself
}

interface Checkbox {
    void toggle();   // Every checkbox must handle a toggle
    void render();   // Every checkbox must know how to draw itself
}

// =============================================================================
// CONCRETE PRODUCTS — Windows
// 'implements' is Java's way of saying "this class fulfils the contract."
// A class can implement multiple interfaces (unlike 'extends', which allows
// only one parent class).
// =============================================================================

class WindowsButton implements Button {

    // @Override signals to the compiler: "this is supposed to match a method
    // from the interface." A typo in the method name becomes a compile error
    // instead of a silent new method.
    @Override
    public void click() {
        System.out.println("  [WindowsButton] Click! Playing Windows click sound.");
    }

    @Override
    public void render() {
        System.out.println("  [WindowsButton] Rendering with flat Windows 11 style.");
    }
}

class WindowsCheckbox implements Checkbox {

    @Override
    public void toggle() {
        System.out.println("  [WindowsCheckbox] Toggled. Showing Windows square tick.");
    }

    @Override
    public void render() {
        System.out.println("  [WindowsCheckbox] Rendering with flat Windows 11 style.");
    }
}

// =============================================================================
// CONCRETE PRODUCTS — Mac
// =============================================================================

class MacButton implements Button {

    @Override
    public void click() {
        System.out.println("  [MacButton] Click! Playing macOS click sound.");
    }

    @Override
    public void render() {
        System.out.println("  [MacButton] Rendering with rounded macOS Aqua style.");
    }
}

class MacCheckbox implements Checkbox {

    @Override
    public void toggle() {
        System.out.println("  [MacCheckbox] Toggled. Showing macOS rounded tick.");
    }

    @Override
    public void render() {
        System.out.println("  [MacCheckbox] Rendering with rounded macOS Aqua style.");
    }
}

// =============================================================================
// ABSTRACT FACTORY INTERFACE
//
// This is the core of the pattern. GUIFactory is a contract that promises:
// "Whatever platform I represent, I can create a matching Button and Checkbox."
//
// The return types are the INTERFACES (Button, Checkbox), not the concrete
// classes. This means the caller never needs to know which platform it got —
// it just uses the agreed-upon interface methods.
//
// Python equivalent (ABC version):
//   class GUIFactory(ABC):
//       @abstractmethod
//       def create_button(self) -> Button: ...
//       @abstractmethod
//       def create_checkbox(self) -> Checkbox: ...
// =============================================================================

interface GUIFactory {
    Button createButton();
    Checkbox createCheckbox();
}

// =============================================================================
// CONCRETE FACTORIES
// Each factory knows exactly which product family to create.
// =============================================================================

class WindowsFactory implements GUIFactory {

    @Override
    public Button createButton() {
        return new WindowsButton();   // Returns a WindowsButton typed as Button
    }

    @Override
    public Checkbox createCheckbox() {
        return new WindowsCheckbox(); // Returns a WindowsCheckbox typed as Checkbox
    }
}

class MacFactory implements GUIFactory {

    @Override
    public Button createButton() {
        return new MacButton();
    }

    @Override
    public Checkbox createCheckbox() {
        return new MacCheckbox();
    }
}

// =============================================================================
// APPLICATION CLASS
//
// Application works entirely with the GUIFactory interface and the product
// interfaces (Button, Checkbox). It has ZERO knowledge of Windows vs Mac.
//
// This is the key benefit of Abstract Factory:
//   - Switching platforms = swapping the factory object
//   - Application code never changes
//
// Compare to Python:
//   class Application:
//       def __init__(self, factory: GUIFactory):
//           self.button = factory.create_button()
//           self.checkbox = factory.create_checkbox()
//
// The Java version below is structurally identical. The difference is that
// Java's type system guarantees the factory always produces a consistent
// family — you cannot accidentally pass a factory that returns a Mac checkbox
// alongside a Windows button.
// =============================================================================

class Application {

    // These fields are typed as interfaces, not concrete classes.
    // The application only ever calls .render(), .click(), .toggle() —
    // methods guaranteed to exist by the interface contract.
    private Button button;
    private Checkbox checkbox;

    // Constructor receives any GUIFactory — Windows, Mac, or a future Linux one.
    // In Java, constructor names match the class name exactly (no __init__).
    Application(GUIFactory factory) {
        // The factory creates a consistent pair — both from the same platform.
        this.button   = factory.createButton();
        this.checkbox = factory.createCheckbox();
    }

    void renderUI() {
        System.out.println("  Rendering UI components:");
        button.render();
        checkbox.render();
    }

    void interact() {
        System.out.println("  Simulating user interaction:");
        button.click();
        checkbox.toggle();
    }
}

// =============================================================================
// ENTRY POINT
// =============================================================================

public class Example {

    public static void main(String[] args) {

        System.out.println("=== Abstract Factory Pattern: Cross-Platform UI ===\n");

        // -------------------------------------------------------------------
        // Scenario 1: Windows platform
        // We hand the Application a WindowsFactory. It will create a
        // WindowsButton and a WindowsCheckbox — guaranteed consistent.
        // -------------------------------------------------------------------
        System.out.println("--- Running on Windows ---");
        GUIFactory windowsFactory = new WindowsFactory();
        Application app = new Application(windowsFactory);
        app.renderUI();
        app.interact();

        System.out.println();

        // -------------------------------------------------------------------
        // Scenario 2: Mac platform
        // Swap the factory — nothing else in Application changes.
        // -------------------------------------------------------------------
        System.out.println("--- Running on macOS ---");
        GUIFactory macFactory = new MacFactory();
        app = new Application(macFactory);
        app.renderUI();
        app.interact();

        System.out.println();

        // -------------------------------------------------------------------
        // Why Java's type system helps here:
        //
        // The following line would be a COMPILE ERROR — you cannot pass a
        // plain Button where a GUIFactory is expected:
        //
        //   Application broken = new Application(new WindowsButton()); // ERROR
        //
        // In Python, passing the wrong object type would only fail at
        // runtime when create_button() or create_checkbox() is called.
        // Java catches the mismatch before the program ever runs.
        //
        // Similarly, the factory interface guarantees createButton() always
        // returns something that implements Button. You can never get back a
        // raw WindowsButton and accidentally call a Windows-only method —
        // the compiler only lets you call Button's interface methods.
        // -------------------------------------------------------------------
        System.out.println("Platform switch complete — Application code was unchanged.");
    }
}
