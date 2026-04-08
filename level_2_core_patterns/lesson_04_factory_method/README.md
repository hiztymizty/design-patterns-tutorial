# Lesson 4: Factory Method Pattern

## 1. The Problem

You're building a document management system. Early on, everything is PDF, so your
code is littered with direct instantiation:

```python
def generate_report():
    doc = PDFDocument()
    doc.render()

def export_contract():
    doc = PDFDocument()
    doc.render()
```

Now the product owner says: "We need Word documents for legal, and HTML documents for
the web portal." You count 23 places in the codebase where `PDFDocument()` is called.
You have to change all 23. Then tests break. Then QA finds edge cases. Two weeks of
work for what should have been a five-minute feature.

The core problem: **object creation is scattered everywhere and tied to a specific
class name**. When the class changes, you hunt through the entire codebase.

The Factory Method Pattern centralises creation. There's one place that decides what
type of object to make. Everything else just asks for "a document" and doesn't care
which concrete type it gets back.

---

## 2. The Analogy

Think about ordering at a restaurant.

You say to the waiter: "I'd like a burger." You don't walk into the kitchen, choose
the beef, season it, and cook it on the grill yourself. You place an order and the
kitchen (the factory) produces the burger for you.

Crucially, you don't care if today's chef uses a gas grill or a flat-top. You don't
care what brand of bun they use. You just get a burger.

- **You (the client code)** = asks for a product without knowing how it's made
- **The waiter/order system** = the factory method interface
- **The kitchen** = the concrete factory (PDFCreator, WordCreator)
- **The burger** = the product (PDFDocument, WordDocument)

If the kitchen changes suppliers, you still order the same way. That's the point.

---

## 3. The Pattern

The Factory Method defines an interface for creating an object, but lets subclasses
decide which class to instantiate. The base class calls the factory method; each
subclass overrides it to produce a different product.

```
        DocumentCreator (abstract base)
       ┌──────────────────────────────┐
       │  create_document()  ◄────────┼─── Abstract! Subclasses override this.
       │  open_document()             │
       │    calls create_document()   │
       └──────────────────────────────┘
                    ▲
          ┌─────────┴──────────┐
          │                    │
   PDFCreator             WordCreator
  ┌────────────────┐    ┌────────────────┐
  │create_document │    │create_document │
  │  returns       │    │  returns       │
  │  PDFDocument() │    │  WordDocument()│
  └────────────────┘    └────────────────┘
          │                    │
          ▼                    ▼
    PDFDocument           WordDocument
   ┌────────────┐        ┌────────────┐
   │  render()  │        │  render()  │
   └────────────┘        └────────────┘
```

Key insight: `DocumentCreator.open_document()` calls `self.create_document()` without
knowing what type it returns. The subclass determines the concrete product. The parent
class contains the shared workflow; only object creation varies.

---

## 4. The Code

Open `example.py` to follow along.

### The Product Interface

```python
class Document(ABC):
    @abstractmethod
    def render(self) -> None:
        pass

    @abstractmethod
    def get_file_extension(self) -> str:
        pass
```

Every document type must implement `render()` and `get_file_extension()`. The creator
works with `Document` objects — it doesn't care which specific type.

### The Creator Base Class

```python
class DocumentCreator(ABC):
    @abstractmethod
    def create_document(self) -> Document:
        """The Factory Method — subclasses override this."""
        pass

    def open_document(self) -> None:
        """
        Template method that uses the factory method.
        The workflow is defined here; the product type is decided by subclasses.
        """
        doc = self.create_document()          # calls the factory method
        print(f"Opening document...")
        doc.render()
        print(f"File saved as report.{doc.get_file_extension()}")
```

`open_document()` is the shared workflow. It calls `create_document()` to get a
document object, then uses it through the `Document` interface. It never says
`PDFDocument()` or `WordDocument()`.

### Concrete Creators

```python
class PDFCreator(DocumentCreator):
    def create_document(self) -> Document:
        return PDFDocument()

class WordCreator(DocumentCreator):
    def create_document(self) -> Document:
        return WordDocument()
```

Each subclass overrides only one method. All the shared behaviour in `open_document()`
is inherited for free.

### Using It

```python
def generate_report(creator: DocumentCreator) -> None:
    creator.open_document()

# Client chooses which factory to use — that's the only decision point
generate_report(PDFCreator())
generate_report(WordCreator())
```

If you later add `HTMLCreator`, you create one new class. Zero changes to
`generate_report()`, zero changes to `DocumentCreator`, zero changes anywhere else.

---

## 5. Common Mistakes

**Mistake 1: Confusing Factory Method with Simple Factory**

A Simple Factory is just a function or class with a big `if/elif` block:

```python
def create_document(doc_type):
    if doc_type == "pdf":
        return PDFDocument()
    elif doc_type == "word":
        return WordDocument()
```

This is NOT the Factory Method pattern. It is a common and useful pattern, but adding
a new type still requires modifying the function. Factory Method uses subclassing so
new types are added by writing new classes, never by modifying existing ones.

**Mistake 2: Putting business logic in the factory method**

The factory method should only create and return an object. Business logic belongs
elsewhere:

```python
# Bad: factory method doing too much
def create_document(self) -> Document:
    doc = PDFDocument()
    doc.set_margins(2.0)        # setup logic here is okay
    send_email_notification()   # this is NOT the factory method's job!
    return doc

# Good: factory method is lean
def create_document(self) -> Document:
    return PDFDocument()
```

**Mistake 3: Using Factory Method when a simple function works**

If you only ever create one type of object, a factory method is overkill. The pattern's
value shows up when you have multiple product variants and the creation decision needs
to be centralised and extensible. For a single-type scenario, `doc = MyDocument()` is
perfectly fine.

---

## 6. When NOT to Use It

**When your product hierarchy is shallow and stable**

If you have exactly one document type and no plans to add more, introducing an abstract
creator and factory method is premature abstraction. Start simple; refactor when the
second variant actually appears.

**When the creation logic is trivial**

If creating an object is just `return SomeClass()` with no variation, a factory method
adds a layer of indirection for no real benefit. The pattern earns its complexity when
different subclasses genuinely need to produce different product types.

**When you're already using dependency injection**

In many frameworks (Django, Flask with extensions, FastAPI), objects are injected from
outside. The factory method pattern can overlap or conflict with DI containers.
Understand your framework's conventions first.

**When a module-level factory function suffices**

Python's dynamic typing means a simple `dict` dispatch is often enough:

```python
CREATORS = {"pdf": PDFDocument, "word": WordDocument}
doc = CREATORS[doc_type]()
```

For small projects, this is simpler and equally extensible via the dict.

---

## 7. The Exercise

Open `exercise.py`. You will build a `VehicleFactory` system with three vehicle types:
`Car`, `Motorcycle`, and `Truck`.

The file has TODO markers guiding you through:
1. Define the `Vehicle` abstract base class with `get_info()` and `start_engine()`
2. Implement the `Car`, `Motorcycle`, and `Truck` concrete classes
3. Define the `VehicleFactory` abstract creator with a `create_vehicle()` factory method
4. Implement `CarFactory`, `MotorcycleFactory`, `TruckFactory` as concrete creators
5. Use the factories to create and operate vehicles

Run your solution with `python exercise.py`. Check `solution.py` if you get stuck.

---

## 8. Interview Corner

**Q: What is the Factory Method pattern and how does it differ from just calling a constructor?**

A: The Factory Method defines an interface for creating an object but defers the actual
instantiation to subclasses. Calling a constructor directly (`PDFDocument()`) hard-codes
the concrete type at the call site. With Factory Method, the call site uses an abstract
creator and calls `create_document()` — the subclass decides what gets created. This
means the call site never needs to change when new types are added, and you can swap
implementations by changing which factory subclass you pass in.

**Q: What is the Open/Closed Principle and how does Factory Method support it?**

A: The Open/Closed Principle states that classes should be open for extension but closed
for modification. Factory Method supports this because adding a new product type means
writing a new subclass (extension) without touching existing creator classes or client
code (no modification). If you used a simple if/elif factory, every new type requires
modifying the factory function — violating the principle.

**Q: When would you choose Factory Method over Abstract Factory?**

A: Use Factory Method when you need to vary a single product type — your factory creates
one kind of thing (a Document, a Vehicle). Use Abstract Factory when your code needs to
create families of related objects that must be used together — for example, a UI toolkit
factory that creates both a Button and a Checkbox that must match the same OS theme. Abstract
Factory typically uses composition (holds factory objects); Factory Method uses inheritance
(subclasses override the creation method). Factory Method is simpler; start there.
