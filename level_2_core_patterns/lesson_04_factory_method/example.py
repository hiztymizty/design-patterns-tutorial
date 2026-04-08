"""
Factory Method Pattern - Example
==================================
A document creation system. DocumentCreator is the abstract creator with a
create_document() factory method. PDFCreator, WordCreator, and HTMLCreator
are concrete subclasses that each return a different Document type.

Run this file directly:  python example.py

===========================================================================
WHAT IS THE FACTORY METHOD PATTERN? (Read this first!)
===========================================================================

Imagine you walk into a restaurant. You tell the waiter "I'd like the pasta."
You do NOT go into the kitchen yourself and make the pasta. The kitchen (a
"factory") makes it for you. You just asked for food — the kitchen decided
HOW to produce it.

The Factory Method pattern works the same way:

  - CLIENT CODE says: "Give me a document."
  - THE FACTORY (creator subclass) decides WHICH type of document to make
    and HOW to build it.
  - CLIENT CODE only uses the finished document through a common interface.

WHY NOT JUST USE if/elif?
--------------------------
You might think: "Why not write this?"

    def open_document(self, format):
        if format == "pdf":
            doc = PDFDocument()
        elif format == "word":
            doc = WordDocument()
        elif format == "html":
            doc = HTMLDocument()

The problem: every time you add a new format (Markdown, XML, CSV...),
you must EDIT this function. That risks breaking PDF/Word/HTML for users
who are already working fine. Over time, the if/elif chain grows huge.

With the Factory Method, EACH format is its own tiny creator subclass.
Adding Markdown means writing ONE new class. Zero lines of existing code
are touched. This is the Open/Closed Principle at work again:
  "Open for extension (add new subclasses), closed for modification
   (never touch existing code)."

THE RESTAURANT ANALOGY:
  DocumentCreator  = the restaurant (knows HOW to open/export a document)
  create_document()= the kitchen order — different kitchens cook differently
  PDFCreator       = an Italian restaurant (makes PDFDocument)
  WordCreator      = a French restaurant (makes WordDocument)
  Document         = the meal — every restaurant produces "food", but each
                     restaurant's food is different

CLIENT CODE (generate_monthly_report) is like a diner who just says
"I'd like the report". They don't care if the restaurant is Italian or
French — they just receive a meal (Document) and eat (render) it.
===========================================================================
"""

# ABC and abstractmethod let us define abstract classes and required methods.
# If you haven't seen these before: ABC makes a class into a "template",
# and @abstractmethod marks methods that MUST be implemented by subclasses.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Step 1: The Product Interface
# All documents share this interface. The creator only uses this interface —
# it never knows the concrete type.
# ---------------------------------------------------------------------------

# NOTE FOR BEGINNERS: 'class Document(ABC)' makes Document abstract.
# You cannot write doc = Document() — Python will raise TypeError.
# Document is purely a CONTRACT: "any class calling itself a Document
# MUST provide render(), get_file_extension(), and get_mime_type()."
class Document(ABC):
    """
    Abstract product. All document types must implement these methods.

    Think of this as the "meal" interface in our restaurant analogy.
    No matter which restaurant you go to, every meal can be:
      - served (render)
      - described by cuisine type (get_file_extension)
      - described for dietary purposes (get_mime_type)
    """

    @abstractmethod
    def render(self) -> None:
        """Display/output the document content."""
        pass

    @abstractmethod
    def get_file_extension(self) -> str:
        """
        Return the appropriate file extension for this document type.
        '-> str' means this method returns a string value.
        """
        pass

    @abstractmethod
    def get_mime_type(self) -> str:
        """Return the MIME type for this document format."""
        pass


# ---------------------------------------------------------------------------
# Step 2: Concrete Products
# ---------------------------------------------------------------------------
# Each class below is a real, usable Document type.
# They all implement the three methods Document demands.
# Notice how different each render() is — but to CLIENT CODE they are identical.

class PDFDocument(Document):
    """A PDF document."""

    # NOTE FOR BEGINNERS: There is no __init__ here because PDFDocument
    # doesn't need to store anything on creation. Python provides a default
    # empty __init__ automatically for classes that don't define one.

    def render(self) -> None:
        # This is PDF-specific rendering. WordDocument.render() will be
        # completely different. But DocumentCreator.open_document() calls
        # doc.render() and doesn't need to know which one runs.
        print("  [PDF] Rendering vector graphics and embedded fonts...")
        print("  [PDF] Applying compression...")
        print("  [PDF] Document ready for print/share.")

    def get_file_extension(self) -> str:
        return "pdf"

    def get_mime_type(self) -> str:
        return "application/pdf"


class WordDocument(Document):
    """A Microsoft Word document."""

    def render(self) -> None:
        print("  [Word] Applying paragraph styles...")
        print("  [Word] Generating .docx XML structure...")
        print("  [Word] Document ready for editing.")

    def get_file_extension(self) -> str:
        return "docx"

    def get_mime_type(self) -> str:
        # MIME types are standardized identifiers used by web servers and
        # email systems to describe file formats.
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


class HTMLDocument(Document):
    """An HTML document for web display."""

    def render(self) -> None:
        print("  [HTML] Building DOM structure...")
        print("  [HTML] Applying CSS styles...")
        print("  [HTML] Document ready for browser display.")

    def get_file_extension(self) -> str:
        return "html"

    def get_mime_type(self) -> str:
        return "text/html"


# ---------------------------------------------------------------------------
# Step 3: The Abstract Creator (defines the Factory Method)
# ---------------------------------------------------------------------------

class DocumentCreator(ABC):
    """
    Abstract Creator. Declares the factory method that subclasses must
    implement. Also contains the shared workflow that uses the factory method.

    KEY INSIGHT: DocumentCreator has TWO jobs:
      1. Declare create_document() as abstract (the factory method).
         Subclasses will override this to return their specific document type.
      2. Implement open_document() and export_document() — shared workflows
         that work with ANY document type through the Document interface.

    Job 2 is the real magic. open_document() was written ONCE. It works
    for PDF, Word, HTML, Markdown, and any future format — because it only
    calls methods defined on the Document interface (render, get_file_extension,
    get_mime_type). It never mentions PDFDocument or WordDocument by name.

    Analogy: The restaurant MANAGER knows how to serve a table, clear dishes,
    and present the bill — but each individual restaurant's KITCHEN (subclass)
    decides what food to cook. The manager's process never changes.
    """

    @abstractmethod
    def create_document(self) -> Document:
        """
        The Factory Method.
        Subclasses override this to return their specific Document type.
        This is the ONE place where the concrete class is named.

        Notice the return type hint '-> Document'. This means subclasses
        must return something that IS a Document (i.e., implements Document's
        interface). Python won't enforce this at runtime, but it documents
        the expectation clearly.
        """
        pass

    def open_document(self) -> None:
        """
        Shared workflow that uses the factory method.

        KEY INSIGHT: Notice that this method NEVER imports or mentions
        PDFDocument, WordDocument, or HTMLDocument. It only uses the
        Document interface. This means open_document() works correctly
        for every document type — past, present, and future — without
        ever being modified.

        When we call self.create_document(), Python's method resolution
        runs the subclass's version (e.g., PDFCreator.create_document()),
        which returns a PDFDocument. But open_document() doesn't know that
        — it just sees a Document and uses render() / get_file_extension()
        etc. This is called POLYMORPHISM.
        """
        print("  Creating document via factory method...")
        # self.create_document() calls the subclass's version of this method.
        # 'self' here refers to the actual concrete object (e.g., a PDFCreator),
        # not the abstract DocumentCreator. Python automatically finds the right
        # version — this is called dynamic dispatch.
        doc = self.create_document()     # <-- THE FACTORY METHOD CALL
        doc.render()
        # f-string: doc.get_file_extension() returns "pdf" or "docx" etc.
        print(f"  Saving as 'report.{doc.get_file_extension()}'")
        print(f"  MIME type: {doc.get_mime_type()}")

    def export_document(self, filename: str) -> None:
        """
        Another shared workflow — demonstrates reuse across different products.

        This method also calls self.create_document() and uses only the
        Document interface. The same pattern applies: one method, all types.
        """
        doc = self.create_document()
        extension = doc.get_file_extension()
        print(f"  Exporting '{filename}.{extension}'...")
        doc.render()
        print(f"  Export complete: {filename}.{extension}")


# ---------------------------------------------------------------------------
# Step 4: Concrete Creators
# Each subclass overrides ONLY create_document(). Everything else is inherited.
# ---------------------------------------------------------------------------
# NOTE FOR BEGINNERS: 'class PDFCreator(DocumentCreator)' means PDFCreator
# INHERITS from DocumentCreator. It gets open_document() and export_document()
# for free. All it needs to do is implement create_document().

class PDFCreator(DocumentCreator):
    """
    Concrete creator that produces PDFDocument objects.

    KEY INSIGHT: This entire class is just 2 lines of real code.
    We inherit everything else from DocumentCreator. The only thing we
    define is WHICH document to create. Everything else — the full workflow
    for opening, exporting, etc. — is already handled by the parent class.
    """

    def create_document(self) -> Document:
        # This is the factory method — it creates and returns a PDFDocument.
        # The caller (open_document, export_document) never sees "PDFDocument"
        # directly — it only sees the Document interface.
        return PDFDocument()


class WordCreator(DocumentCreator):
    """Concrete creator that produces WordDocument objects."""

    def create_document(self) -> Document:
        return WordDocument()


class HTMLCreator(DocumentCreator):
    """Concrete creator that produces HTMLDocument objects."""

    def create_document(self) -> Document:
        return HTMLDocument()


# ---------------------------------------------------------------------------
# Step 5: Client code
# The client chooses a creator. After that, it only uses the DocumentCreator
# interface and never references PDF/Word/HTML directly.
# ---------------------------------------------------------------------------

def generate_monthly_report(creator: DocumentCreator) -> None:
    """
    Client function. Works with ANY DocumentCreator without knowing
    which concrete document type will be produced.

    NOTE FOR BEGINNERS: 'creator: DocumentCreator' is a type hint saying
    "this function expects a DocumentCreator (or any subclass of it)."
    Python doesn't enforce this at runtime, but it documents intent.

    KEY INSIGHT: This function was written ONCE and never changes.
    It works with PDFCreator, WordCreator, HTMLCreator, and any future
    creator you might add. That's the power of programming to an interface.
    """
    print("  Generating monthly report...")
    # creator.open_document() calls DocumentCreator.open_document(), which
    # internally calls self.create_document() — which is whichever subclass
    # version of create_document() the actual object has.
    creator.open_document()


def export_contract(creator: DocumentCreator, company_name: str) -> None:
    """Another client function using the same factory method approach."""
    # creator could be a PDFCreator, WordCreator, or anything else.
    # export_document() already knows how to handle all of them.
    creator.export_document(f"{company_name}_contract")


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("Factory Method Pattern Demo: Document Creator")
    print("=" * 60)

    # --- Scene 1: Basic usage with each creator ---
    # We build a list of (name, creator) pairs.
    # NOTE FOR BEGINNERS: This is a list of tuples. Each tuple has two items:
    # a string name and a creator object. The list() square brackets hold them.
    creators = [
        ("PDF", PDFCreator()),
        ("Word", WordCreator()),
        ("HTML", HTMLCreator()),
    ]

    # NOTE FOR BEGINNERS: 'for name, creator in creators:' is called
    # "tuple unpacking" — Python automatically splits each ("PDF", PDFCreator())
    # tuple into two variables: name = "PDF", creator = PDFCreator().
    for name, creator in creators:
        print(f"\n--- {name} Creator: open_document() ---")
        # open_document() is defined once in DocumentCreator.
        # Each creator calls it, but internally calls its OWN create_document().
        creator.open_document()

    # --- Scene 2: Client function works with any creator ---
    # generate_monthly_report was written ONCE. Watch it work with all three.
    print("\n--- Client function: generate_monthly_report ---")
    for name, creator in creators:
        print(f"\n  Using {name}Creator:")
        generate_monthly_report(creator)

    # --- Scene 3: Another shared workflow ---
    print("\n--- Client function: export_contract ---")
    export_contract(PDFCreator(), "AcmeCorp")
    print()
    export_contract(WordCreator(), "GlobalTech")

    # --- Scene 4: Adding a new creator type ---
    # KEY INSIGHT: Everything below is BRAND NEW code. We did NOT change
    # DocumentCreator, PDFCreator, open_document(), or generate_monthly_report().
    # We just added two new classes. This is the Open/Closed Principle in action.
    print("\n--- Adding a new document type (zero changes to existing code) ---")

    # A new Product class — inherits from Document, implements the 3 methods.
    class MarkdownDocument(Document):
        def render(self) -> None:
            print("  [Markdown] Writing plain text with # headers and **bold**...")
            print("  [Markdown] Document ready for static site generators.")
        def get_file_extension(self) -> str:
            return "md"
        def get_mime_type(self) -> str:
            return "text/markdown"

    # A new Creator class — inherits from DocumentCreator, overrides only create_document().
    class MarkdownCreator(DocumentCreator):
        def create_document(self) -> Document:
            return MarkdownDocument()

    # Now pass MarkdownCreator to the SAME client function that was written for
    # PDF/Word/HTML. It just works — no changes needed.
    generate_monthly_report(MarkdownCreator())

    print("\n" + "=" * 60)
    print("Key takeaway: generate_monthly_report() was written once.")
    print("It worked with PDF, Word, HTML, and Markdown without any changes.")
    print("=" * 60)
