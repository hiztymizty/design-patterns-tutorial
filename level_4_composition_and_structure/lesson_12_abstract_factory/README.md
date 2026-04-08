# Lesson 12: The Abstract Factory Pattern

## 1. The Problem

You are building a cross-platform UI toolkit. Your application needs to run on both Windows and Mac. Each platform has its own look and feel — Windows uses sharp corners and a certain color scheme; Mac uses rounded corners and a different visual language.

So you need `WindowsButton`, `MacButton`, `WindowsCheckbox`, `MacCheckbox`, and so on. That part is manageable. The real problem comes when you try to assemble them.

If you scatter platform checks throughout your code, you end up with something like this everywhere:

```python
if platform == "windows":
    button   = WindowsButton()
    checkbox = WindowsCheckbox()
else:
    button   = MacButton()
    checkbox = MacCheckbox()
```

Now imagine this check is needed in fifty different places. When you add a Linux platform, you have to find and update all fifty spots. And worse — what stops a programmer from accidentally writing `WindowsButton` with `MacCheckbox`? The visual inconsistency would be a bug that is hard to track down.

The problem: **you need to create families of related objects, all from the same platform, without specifying their concrete classes throughout your code.**

---

## 2. The Analogy

Think about **IKEA furniture sets**.

IKEA sells complete room collections. The "STOCKHOLM" collection includes a Stockholm table, Stockholm chair, Stockholm bookshelf — all in the same style, all designed to go together. The "HEMNES" collection has its own matching table, chair, and bookshelf.

When you choose a collection (factory), everything it produces is guaranteed to match. You do not go to the Stockholm shelf, pick up a Hemnes chair by mistake, and end up with a mismatched room. The collection is the contract.

The Abstract Factory is the collection catalogue. `WindowsFactory` is the Windows collection — it only produces Windows components. `MacFactory` is the Mac collection. You pick your factory once, and every object it produces is consistent.

---

## 3. The Pattern

The Abstract Factory pattern involves four roles:

- **Abstract Factory** — the interface listing what a factory can create
- **Concrete Factory** — a specific implementation (e.g., `WindowsFactory`, `MacFactory`), creates one consistent family
- **Abstract Product** — the interface for each type of product (e.g., `Button`, `Checkbox`)
- **Concrete Product** — the platform-specific implementation (e.g., `WindowsButton`, `MacButton`)

```
  AbstractFactory              AbstractProduct
  +--------------------+       +-----------------+
  | create_button()    |       |   Button (ABC)  |
  | create_checkbox()  |       | + render()      |
  +--------------------+       +-----------------+
           |                          |
    +------+------+           +-------+-------+
    |             |           |               |
WindowsFactory  MacFactory  WindowsButton   MacButton
+ create_button -> WindowsButton            + render()
+ create_checkbox -> WindowsCheckbox

  Client receives an AbstractFactory.
  It calls create_button() — it never knows if it gets
  a WindowsButton or MacButton.  Both honour the Button interface.
```

The key insight: the **client only depends on abstractions** — the Abstract Factory and the Abstract Products. The concrete classes are isolated in the factory implementations. Swapping the whole platform means changing one line: the factory you pass to the client.

---

## 4. The Code

Open `example.py`. Here is what each part does.

**Button and Checkbox (Abstract Products):** These are ABC classes with abstract methods `render()`. Every platform-specific button must implement `render()`. The client code only ever holds a `Button` reference — it does not know or care if it is a `WindowsButton` or `MacButton`.

**WindowsButton, MacButton, WindowsCheckbox, MacCheckbox (Concrete Products):** Four concrete classes, each implementing `render()` in the style of their platform. They are simple and focused — no factory logic here.

**GUIFactory (Abstract Factory):** Declares two creation methods: `create_button()` and `create_checkbox()`. Both are abstract. Subclasses must implement both.

**WindowsFactory and MacFactory (Concrete Factories):** Each implements both creation methods to return the matching platform component. `WindowsFactory.create_button()` returns a `WindowsButton`. `MacFactory.create_button()` returns a `MacButton`. The pair is always consistent within a factory.

**Application (Client):** Takes a `GUIFactory` in its constructor. It calls `factory.create_button()` and `factory.create_checkbox()` — never knowing or caring which platform it gets. The entire platform is configurable from outside the class.

**The demo:** Shows that the exact same `Application` class produces platform-consistent output just by receiving a different factory. Switching platforms is one line of code.

---

## 5. Common Mistakes

**Mistake 1: Putting platform checks inside the product classes.**

```python
class Button:
    def render(self):
        if platform == "windows":
            print("Rendering Windows button")
        else:
            print("Rendering Mac button")
```

This is the opposite of the pattern. You have one class trying to be every platform at once. It becomes a maintenance nightmare when platforms are added. Keep each concrete product focused on exactly one platform. Use the factory to select which class to instantiate.

**Mistake 2: Instantiating concrete products directly in application code.**

```python
# Wrong — your application is now coupled to WindowsButton
button = WindowsButton()
```

The whole point of Abstract Factory is that the application only knows about `Button` (the abstract product) and `GUIFactory` (the abstract factory). The second you write `WindowsButton()` in your application logic, you have broken the pattern and re-introduced the coupling it was designed to eliminate.

**Mistake 3: Adding a new product type to the abstract factory without updating all concrete factories.**

If you add `create_textfield()` to `GUIFactory` but forget to add it to `MacFactory`, Python will raise a `TypeError` when `MacFactory` is instantiated. This is actually the Abstract Factory working as intended — the abstract base enforces consistency. But beginners are sometimes surprised by this. The rule is: every concrete factory must implement every creation method declared in the abstract factory.

---

## 6. When NOT to Use It

**When you only have one platform or one product family.** If your app runs on one platform and always will, Abstract Factory is overkill. A plain factory function or even direct instantiation is simpler and easier to understand.

**When your product families rarely expand.** Abstract Factory is excellent at adding new platforms (a new Concrete Factory) but expensive at adding new product types (a new creation method requires changes to every factory). If your product types change often but your platforms do not, consider a different approach.

**When the number of products per factory is very small.** If each factory only creates one type of object, a simpler Factory Method pattern is sufficient. Abstract Factory is most valuable when there are three or more related products that must stay consistent.

---

## 7. The Exercise

Open `exercise.py`.

Your challenge is to build a **furniture factory system**. Two styles exist: Modern and Victorian. Each style produces three matching pieces: Chair, Table, and Sofa. Your code must implement the abstract factory, both concrete factories, all six concrete product classes, and an `Architect` client class that uses any factory to furnish a room.

The test block at the bottom of `exercise.py` shows exactly what output to produce. Running `python exercise.py` must match the expected block.

---

## 8. Interview Corner

**Q: What is the difference between Abstract Factory and Factory Method?**

A: Factory Method uses inheritance — a subclass overrides one method to decide which single product to create. Abstract Factory uses composition — an object holds a factory and calls multiple creation methods to produce a *family* of related products. Factory Method is for varying one product type; Abstract Factory is for varying an entire family of products at once.

**Q: How does Abstract Factory enforce consistency across a product family?**

A: By design — each concrete factory only creates products from its own family. `WindowsFactory.create_button()` can only return a `WindowsButton`, and `WindowsFactory.create_checkbox()` can only return a `WindowsCheckbox`. There is no way for client code to accidentally mix families, because all creation goes through one factory object.

**Q: How would you add a new platform (e.g., Linux) to an existing Abstract Factory system?**

A: Create a new Concrete Factory class (e.g., `LinuxFactory`) that implements all creation methods, and create the corresponding Concrete Product classes (e.g., `LinuxButton`, `LinuxCheckbox`). You do not need to change any existing code — not the abstract factory, not the abstract products, not the client. This is the Open/Closed Principle in action: the system is open for extension (new platform) but closed for modification (existing code untouched).
