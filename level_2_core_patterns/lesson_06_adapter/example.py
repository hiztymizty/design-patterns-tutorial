"""
Adapter Pattern - Example
==========================
An OldPrinter class with print_document(text) method.
A NewPrintingSystem interface that expects print_job(data_dict).
A PrinterAdapter that wraps OldPrinter to satisfy NewPrintingSystem.

Neither OldPrinter nor the client code is changed.

Run this file directly:  python example.py

===========================================================================
WHAT IS THE ADAPTER PATTERN? (Read this first!)
===========================================================================

Imagine you travel from the UK to the USA. Your UK phone charger has a
three-pin plug that doesn't fit into US two-pin sockets. You don't throw
away your charger (it still works perfectly!) and you don't rebuild the
hotel wall socket. Instead, you use a PLUG ADAPTER: a small converter that
sits between your charger and the socket, translating one format to the other.

That is EXACTLY what the Adapter design pattern does in code:

  - THE ADAPTEE       = the old system that works fine but has the "wrong plug"
                        (OldPrinter with its print_document(text) interface)

  - THE TARGET        = the interface the NEW code expects (the "wall socket")
                        (NewPrintingSystem with its print_job(dict) interface)

  - THE ADAPTER       = the converter that wraps the old system and presents
                        the new interface to the outside world
                        (PrinterAdapter)

  - CLIENT CODE       = your phone charger — it only knows about the new
                        interface and works with the adapter transparently
                        (submit_report, print_batch)

WHY NOT JUST MODIFY THE OLD CLASS?
------------------------------------
Three good reasons:

  1. The old class might be SHARED: other parts of the system still use
     OldPrinter's original interface. Changing it would break them.

  2. The old class might be EXTERNAL: it could come from a library or a
     vendor you don't have the source code for.

  3. SAFETY: "If it ain't broke, don't fix it." OldPrinter works. Editing
     working code risks introducing new bugs. The adapter isolates all the
     change in one small new class.

WHAT "INCOMPATIBLE INTERFACES" MEANS:
OldPrinter expects:  print_document("some text string")
NewPrintingSystem expects: print_job({"title": "...", "content": "..."})

The same job — printing a document — but completely different method names
and argument shapes. Neither side is "wrong", they're just designed differently.
The adapter translates between them.
===========================================================================
"""

# ABC = Abstract Base Class, abstractmethod = marks a method as required.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Step 1: The Existing System (the Adaptee)
# This is "legacy" code we cannot change.
# ---------------------------------------------------------------------------

class OldPrinter:
    """
    The legacy printer class.
    Interface: print_document(text: str)
    We cannot modify this class — it's used by other systems.

    NOTE FOR BEGINNERS: 'OldPrinter' does NOT inherit from ABC or
    NewPrintingSystem — it's a completely plain, independent class.
    That's the whole problem: it was designed before NewPrintingSystem
    existed, so it uses a totally different method signature.

    Think of this as the UK charger: it works perfectly, it just has
    the wrong plug shape for the new system.
    """

    def __init__(self, printer_name: str = "LegacyPrinter-3000"):
        # NOTE FOR BEGINNERS: The '= "LegacyPrinter-3000"' part is a DEFAULT
        # argument. If you write OldPrinter() without any arguments, Python
        # automatically uses "LegacyPrinter-3000". If you write
        # OldPrinter("MyPrinter"), it uses "MyPrinter" instead.
        self.printer_name = printer_name

    def print_document(self, text: str) -> None:
        """
        Prints a plain text string.

        This is the OLD interface — it takes a simple string.
        The new system will want to pass a dictionary with structured data.
        That mismatch is what the adapter solves.
        """
        print(f"  [{self.printer_name}] Printing plain text:")
        print(f"  >>> {text}")

    def get_ink_level(self) -> str:
        """
        Old printer has its own utility methods too.

        The adapter will need to translate this into the new system's
        equivalent method (get_status()) — demonstrating that adapters can
        also translate between utility/status methods, not just the main action.
        """
        return "Ink level: 75%"


# ---------------------------------------------------------------------------
# Step 2: The Target Interface (what new client code expects)
# ---------------------------------------------------------------------------

class NewPrintingSystem(ABC):
    """
    The interface that all new printing-related client code will use.
    Accepts a structured dictionary instead of a raw string.

    This is the "US wall socket" — it has a specific shape. Anything that
    wants to be used as a printer in the new system MUST match this shape.

    NOTE FOR BEGINNERS: Because this class inherits from ABC and uses
    @abstractmethod, Python REQUIRES any subclass to implement both
    print_job() and get_status(). This ensures every "printer" in the
    new system can reliably do both things.
    """

    @abstractmethod
    def print_job(self, data: dict) -> None:
        """
        Submit a print job.
        'data: dict' — a Python dictionary with structured job information.

        NOTE FOR BEGINNERS: A dict (dictionary) is a key-value store.
        Example: {"title": "Invoice", "content": "Pay $100", "copies": 2}
        You access values with data["title"] or data.get("title", "default").

        Expected dict keys:
          - 'title'   (str): the document title
          - 'content' (str): the body text
          - 'author'  (str, optional): the document author
          - 'copies'  (int, optional): number of copies (default 1)
        """
        pass

    @abstractmethod
    def get_status(self) -> str:
        """Return a status string for this printer."""
        pass


# ---------------------------------------------------------------------------
# Step 3: A Native Implementation of NewPrintingSystem (for comparison)
# ---------------------------------------------------------------------------

class ModernPrinter(NewPrintingSystem):
    """
    A brand-new printer that natively implements NewPrintingSystem.
    Shown for comparison — the adapter will behave like this from outside.

    This is a printer built specifically for the new system — it already
    has the right "plug shape." No adapter needed.

    Later in the demo, you'll see that client code (submit_report) works
    identically with ModernPrinter and with PrinterAdapter — because both
    implement NewPrintingSystem.
    """

    def __init__(self, model: str = "ModernPrinter-X1"):
        self.model = model

    def print_job(self, data: dict) -> None:
        # .get("key", default) fetches a value from the dict, using the
        # default if the key doesn't exist. This is safer than data["key"]
        # which would raise a KeyError if the key is missing.
        title = data.get("title", "Untitled")
        content = data.get("content", "")
        author = data.get("author", "Unknown")
        copies = data.get("copies", 1)
        print(f"  [{self.model}] Rendering job:")
        print(f"    Title  : {title}")
        print(f"    Author : {author}")
        print(f"    Content: {content}")
        print(f"    Copies : {copies}")

    def get_status(self) -> str:
        return f"{self.model}: Online (native)"


# ---------------------------------------------------------------------------
# Step 4: The Adapter
# Wraps OldPrinter and presents the NewPrintingSystem interface.
# ---------------------------------------------------------------------------

class PrinterAdapter(NewPrintingSystem):
    """
    Adapts OldPrinter to the NewPrintingSystem interface.

    KEY INSIGHT: The adapter does two things simultaneously:
      1. IS a NewPrintingSystem (class PrinterAdapter(NewPrintingSystem))
         This makes it pass as a "new-style printer" to any client code.
      2. HAS an OldPrinter (self._old_printer = old_printer)
         This is the actual printer it delegates real work to.

    From the outside, a PrinterAdapter looks exactly like a ModernPrinter
    (same interface: print_job and get_status). From the inside, it secretly
    calls OldPrinter's methods. The adapter is the translator between worlds.

    Analogy: The plug adapter looks like a US plug to the socket (new interface)
    but connects to the UK plug on the other side (old interface).

    IMPORTANT: We never change OldPrinter. All the translation logic lives
    here in PrinterAdapter. That keeps the old code safe and the new
    translation code isolated in one place — easy to find, easy to modify.
    """

    def __init__(self, old_printer: OldPrinter):
        # We hold a REFERENCE to the old printer object.
        # NOTE FOR BEGINNERS: We don't call super().__init__() here because
        # NewPrintingSystem is abstract — it has no __init__ logic to call.
        # We just store the old printer for later use.
        self._old_printer = old_printer  # the wrapped adaptee

    def print_job(self, data: dict) -> None:
        """
        Translate a dict job into the text string OldPrinter expects.
        This is the translation/adaptation logic — the core of the adapter.

        NEW INTERFACE received:  print_job({"title": "Invoice", "content": "...", ...})
        OLD INTERFACE called:    self._old_printer.print_document("some text string")

        The adapter's job is to convert between these two formats.
        """
        # Step 1: Unpack the dictionary into individual variables.
        # .get() uses the second argument as a default if the key is absent.
        title = data.get("title", "Untitled")
        content = data.get("content", "")
        author = data.get("author", "Unknown Author")
        copies = data.get("copies", 1)

        # Step 2: Build a plain-text string from the structured dict data.
        # OldPrinter only understands a string — so we create one that
        # captures all the important information from the dict.
        text = (
            f"DOCUMENT: {title} | "
            f"By: {author} | "
            f"Content: {content} | "
            f"Copies: {copies}"
        )

        # Step 3: Delegate to the old printer — the actual printing happens here.
        # From OldPrinter's perspective, it just received a plain text string.
        # It has no idea that the string came from a dictionary translation.
        self._old_printer.print_document(text)

    def get_status(self) -> str:
        """
        Adapts OldPrinter's get_ink_level() to the status interface.

        NEW INTERFACE expected:  get_status() -> "SomePrinter: Online"
        OLD INTERFACE available: get_ink_level() -> "Ink level: 75%"

        The adapter translates the old method into the format the new
        interface expects — combining the printer name with the ink level.
        """
        # Call the OLD method, get the old-format result.
        ink = self._old_printer.get_ink_level()
        # Return a new-format string that matches what get_status() should return.
        return f"{self._old_printer.printer_name}: Online via adapter ({ink})"


# ---------------------------------------------------------------------------
# Step 5: Client code
# Uses only the NewPrintingSystem interface. Never touches OldPrinter directly.
# ---------------------------------------------------------------------------

def submit_report(printer: NewPrintingSystem, report_data: dict) -> None:
    """
    Client function. Accepts ANY NewPrintingSystem.
    Works with both ModernPrinter and PrinterAdapter without modification.

    KEY INSIGHT: This function was written ONCE and never changes.
    It works with ModernPrinter (native) and PrinterAdapter (wrapping old
    hardware) because both satisfy the NewPrintingSystem interface.
    The function doesn't know — and doesn't need to know — what's inside.

    NOTE FOR BEGINNERS: 'printer: NewPrintingSystem' is a type hint. It
    says "this argument should be a NewPrintingSystem (or any subclass)."
    Both ModernPrinter and PrinterAdapter ARE NewPrintingSystem subclasses,
    so both are valid here.
    """
    print(f"  Status: {printer.get_status()}")
    printer.print_job(report_data)


def print_batch(printer: NewPrintingSystem, jobs: list) -> None:
    """
    Another client function that submits multiple jobs.

    NOTE FOR BEGINNERS: 'for i, job in enumerate(jobs, start=1):' is a
    Python trick. enumerate() adds a counter to each loop iteration.
    'start=1' makes the counter start at 1 instead of 0. So if jobs has
    3 items, i takes values 1, 2, 3 and job takes each list element.
    """
    print(f"  Submitting batch of {len(jobs)} job(s) to: {printer.get_status()}")
    for i, job in enumerate(jobs, start=1):
        print(f"  Job {i}:")
        printer.print_job(job)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 65)
    print("Adapter Pattern Demo: Printing System")
    print("=" * 65)

    # Sample print job data — structured as dictionaries (new format)
    invoice_job = {
        "title": "Invoice #1042",
        "content": "Amount due: $1,500.00 — due by 2026-04-30",
        "author": "Accounts Department",
        "copies": 2,
    }

    contract_job = {
        "title": "Service Contract",
        "content": "This agreement is entered into by both parties...",
        "author": "Legal Team",
        "copies": 1,
    }

    # --- Scene 1: Using the modern printer natively ---
    # ModernPrinter implements NewPrintingSystem directly — no adapter needed.
    print("\n--- Scene 1: ModernPrinter (native) ---")
    modern = ModernPrinter()
    submit_report(modern, invoice_job)

    # --- Scene 2: Using OldPrinter through the adapter ---
    # We wrap the old printer in an adapter before passing to submit_report.
    # submit_report never knows it's talking to an OldPrinter under the hood.
    print("\n--- Scene 2: OldPrinter via PrinterAdapter ---")
    old_printer = OldPrinter("LaserPrinter-1998")
    adapter = PrinterAdapter(old_printer)  # wrap old in adapter
    submit_report(adapter, invoice_job)    # same client function, works fine!

    # --- Scene 3: Both printers used via the same client function ---
    # This makes the key point crystal clear: both work through the same interface.
    print("\n--- Scene 3: Same client function, different printers ---")
    printers = [
        ModernPrinter("Office-Printer-A"),
        # NOTE: PrinterAdapter wraps a newly created OldPrinter inline.
        PrinterAdapter(OldPrinter("Basement-Printer-B")),
    ]
    # The same loop body works for both — polymorphism through shared interface.
    for printer in printers:
        print(f"\n  Printer: {printer.get_status()}")
        printer.print_job(contract_job)

    # --- Scene 4: Batch printing ---
    # Client code (print_batch) sends multiple jobs — works through adapter too.
    print("\n--- Scene 4: Batch printing through adapter ---")
    batch_adapter = PrinterAdapter(OldPrinter("BatchPrinter-Classic"))
    print_batch(batch_adapter, [invoice_job, contract_job])

    # --- Scene 5: Direct OldPrinter still works as before ---
    # KEY INSIGHT: We never touched OldPrinter. It still has its original
    # print_document() interface and still works exactly as it always did.
    # The adapter didn't replace or modify it — it just wrapped it.
    print("\n--- Scene 5: OldPrinter still works via its original interface ---")
    legacy = OldPrinter("OriginalPrinter")
    legacy.print_document("This is old-style plain text output.")
    print(f"  {legacy.get_ink_level()}")

    print("\n" + "=" * 65)
    print("Key takeaway: OldPrinter was never modified.")
    print("submit_report() was written once and works with both printers.")
    print("PrinterAdapter is the only new code — it's all contained there.")
    print("=" * 65)
