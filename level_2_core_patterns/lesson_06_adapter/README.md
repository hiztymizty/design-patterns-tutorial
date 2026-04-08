# Lesson 6: Adapter Pattern

## 1. The Problem

Your company built an analytics dashboard years ago. It pulls data from your internal
system as XML strings and sends them to an `XMLAnalytics` class. Everything works.

Now the team wants to use a cutting-edge third-party analytics library, `JSONAnalytics`.
The problem: `JSONAnalytics` only accepts Python dictionaries. Your internal system
outputs XML. You can't modify the internal system — it's used by twenty other teams.
You can't modify `JSONAnalytics` — it's a third-party library you don't own.

Without a solution, you'd duplicate data pipelines: one for the old system and one for
the new library. Or you'd scatter XML-to-dict conversion code everywhere it's needed.

The Adapter Pattern solves this cleanly: you write a single `XMLToJSONAdapter` class
that sits between the two incompatible interfaces. Your internal system never knows
`JSONAnalytics` exists. `JSONAnalytics` never knows XML exists. The adapter translates
between them.

---

## 2. The Analogy

Think about power plug adapters when you travel internationally.

A US plug has two flat prongs. A European socket has two round holes. The plug and the
socket are incompatible. You need electricity — you don't want to rewire your laptop
charger, and you can't rewire the hotel's wall socket.

The travel adapter slots between them. It accepts the US plug on one side and fits
into the European socket on the other. Neither the charger nor the socket changes at
all. The adapter just translates the physical interface.

- **Your laptop charger** = the old/legacy system (the component you can't change)
- **The European wall socket** = the new system (the interface you need to satisfy)
- **The travel adapter** = the Adapter class
- **Electricity** = the actual service being provided (your data, your output)

---

## 3. The Pattern

The Adapter Pattern converts the interface of a class into another interface that
clients expect. It lets classes work together that couldn't otherwise because of
incompatible interfaces.

```
  CLIENT CODE
  (uses NewPrintingSystem interface)
         │
         │ calls print_job(data_dict)
         ▼
  ┌────────────────────────┐
  │   PrinterAdapter       │  ← implements NewPrintingSystem interface
  │                        │
  │  print_job(data_dict): │
  │    1. convert dict     │
  │       to text          │
  │    2. call             │
  │  self._old_printer     │
  │    .print_document()   │
  └────────────────────────┘
         │
         │ calls print_document(text)
         ▼
  ┌────────────────────────┐
  │   OldPrinter           │  ← the existing class (unchanged)
  │                        │
  │  print_document(text)  │
  └────────────────────────┘
```

Two roles:
- **Adaptee**: the existing class with an incompatible interface (`OldPrinter`)
- **Adapter**: the new class that wraps the adaptee and presents the expected interface

The client never touches `OldPrinter` directly. It only talks to `PrinterAdapter`
through the `NewPrintingSystem` interface.

### Object Adapter vs. Class Adapter

There are two ways to implement this:

**Object Adapter** (more common, shown above): the adapter *holds* an instance of the
adaptee via composition (`self._old_printer = OldPrinter()`).

**Class Adapter** (uses multiple inheritance): the adapter *is* the adaptee via
inheritance (`class PrinterAdapter(OldPrinter, NewPrintingSystem)`).

Python supports both, but the object adapter is generally preferred because it's more
flexible — you can pass in the adaptee instance rather than hard-coding the class.

---

## 4. The Code

Open `example.py` to follow along.

### The Existing (Old) Interface

```python
class OldPrinter:
    """The legacy system. Can't be changed."""

    def print_document(self, text: str) -> None:
        print(f"[OldPrinter] Printing: {text}")
```

Straightforward. Takes a plain text string.

### The New Interface (what client code expects)

```python
class NewPrintingSystem(ABC):
    """Interface that new client code expects."""

    @abstractmethod
    def print_job(self, data: dict) -> None:
        """Accepts a dict with 'title' and 'content' keys."""
        pass
```

Takes a dictionary. Incompatible with `OldPrinter`.

### The Adapter

```python
class PrinterAdapter(NewPrintingSystem):
    """
    Adapts OldPrinter to work as a NewPrintingSystem.
    """

    def __init__(self, old_printer: OldPrinter):
        self._old_printer = old_printer   # wraps the old system

    def print_job(self, data: dict) -> None:
        # Translate: dict -> text string
        title = data.get("title", "Untitled")
        content = data.get("content", "")
        text = f"{title}: {content}"
        # Delegate to the old printer
        self._old_printer.print_document(text)
```

The adapter accepts what the client provides (`dict`), translates it to what the old
system needs (`str`), and delegates the actual work. Neither side is modified.

### Using It

```python
old_printer = OldPrinter()
adapter = PrinterAdapter(old_printer)

# Client code only calls print_job() — it never knows OldPrinter exists
adapter.print_job({"title": "Invoice", "content": "Amount due: $150"})
```

---

## 5. Common Mistakes

**Mistake 1: Modifying the adaptee instead of writing an adapter**

The whole point of the Adapter is to avoid changing existing code. If you start
modifying `OldPrinter` to accept dicts, you risk breaking every existing caller of
`print_document()`. The adapter sits in the middle — neither side changes.

```python
# Wrong: modifying the adaptee
class OldPrinter:
    def print_document(self, text_or_dict):   # breaking the original signature
        if isinstance(text_or_dict, dict):
            ...

# Right: write a separate adapter class
class PrinterAdapter(NewPrintingSystem):
    ...
```

**Mistake 2: Putting business logic in the adapter**

The adapter should translate interfaces, not make decisions. If you find yourself
writing `if/elif` branching logic in the adapter, that logic belongs in the client or
in a separate class.

```python
# Wrong: adapter doing too much
def print_job(self, data: dict) -> None:
    if data.get("urgent"):
        send_priority_email()   # not the adapter's job!
    ...

# Right: adapter only translates
def print_job(self, data: dict) -> None:
    text = f"{data['title']}: {data['content']}"
    self._old_printer.print_document(text)
```

**Mistake 3: Writing the adapter when the new system could just be configured**

Before writing an adapter, check if the new library has a configuration option that
accepts your existing data format. Adapters are appropriate when there's a genuine,
unchangeable interface mismatch — not when you haven't read the documentation.

---

## 6. When NOT to Use It

**When both interfaces are under your control**

If you own both the old system and the new system, just update one of them to match
the other. Writing an adapter to bridge two things you could simply align is
unnecessary complexity.

**When the interface mismatch is so deep that translation is lossy**

If converting from one format to another means you lose important information, the
adapter is papering over a deeper architectural problem. For example, adapting a
synchronous API to an async one is possible but often introduces subtle bugs around
error handling and timing.

**When you're adapting just one call in one place**

If the "old" interface is only called once, in one file, an inline conversion is
simpler than a full adapter class:

```python
# Simpler for a one-off call:
old_printer.print_document(f"{data['title']}: {data['content']}")

# Only worth an adapter class when this translation happens in many places
```

**When the "legacy" system is being retired soon**

If the old system is being replaced in the next sprint, building an adapter might be
wasted effort. Sometimes the right call is to live with a temporary ugliness rather
than architect a solution to a disappearing problem.

---

## 7. The Exercise

Open `exercise.py`. You will build a `MediaPlayerAdapter` system.

- `OldAudioPlayer` has a `play_mp3(filename)` method
- `ModernMediaPlayer` interface has `play(file_path, format)` method
- Your adapter should make `OldAudioPlayer` usable wherever `ModernMediaPlayer` is expected
- When format is `"mp3"`, delegate to the old player; for other formats, print an unsupported message

The file has TODO markers guiding you through:
1. Create the `ModernMediaPlayer` abstract interface
2. Implement the `MediaPlayerAdapter` that wraps `OldAudioPlayer`
3. Implement the `play()` method that translates and delegates

Run with `python exercise.py`. Check `solution.py` if you get stuck.

---

## 8. Interview Corner

**Q: What is the Adapter Pattern and what problem does it solve?**

A: The Adapter Pattern converts the interface of a class into another interface that
clients expect. It's used when you have existing code (a legacy system, a third-party
library) whose interface doesn't match what your client code needs, and you can't or
don't want to modify either side. The adapter wraps the incompatible class and presents
the expected interface, acting as a translator between the two.

**Q: What's the difference between an Adapter and a Facade?**

A: Both wrap existing classes, but their intent is different. An Adapter changes an
interface so that incompatible classes can work together — it's about making one
interface look like another. A Facade simplifies a complex subsystem by providing a
single, easier-to-use interface — it's about hiding complexity. An Adapter doesn't
simplify; it translates. A Facade doesn't make incompatible things compatible; it
makes complex things simple. You can have both: a Facade that internally uses an
Adapter.

**Q: What is the difference between an Object Adapter and a Class Adapter?**

A: An Object Adapter (the most common form) uses composition — the adapter holds an
instance of the adaptee as a field and delegates to it. This is flexible because you
can inject different adaptee instances. A Class Adapter uses multiple inheritance —
the adapter inherits from both the target interface and the adaptee class. Python
supports multiple inheritance so class adapters are possible, but they're tighter
coupled (you inherit a concrete class) and can't easily switch adaptee implementations.
Object adapters are generally preferred in Python.
