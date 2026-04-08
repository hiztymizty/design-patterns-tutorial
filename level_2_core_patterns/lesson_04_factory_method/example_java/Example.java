/**
 * Lesson 4: Factory Method Pattern — Java Example
 * ================================================
 * A document creation system. DocumentCreator is the abstract creator with a
 * createDocument() factory method. PDFCreator, WordCreator, and HTMLCreator
 * are concrete subclasses that each return a different Document type.
 *
 * Compile:  javac Example.java
 * Run:      java Example
 *
 * -------------------------------------------------------------------------
 * Java notes for Python developers:
 *
 * INTERFACES vs ABSTRACT CLASSES
 *   Python uses ABC (Abstract Base Class) for both roles. Java splits them:
 *
 *   interface Document { ... }
 *     - A pure contract. No fields, no implemented methods (before Java 8).
 *     - Like a Python ABC where every method is @abstractmethod.
 *     - A class "implements" an interface (can implement many at once).
 *
 *   abstract class DocumentCreator { ... }
 *     - Can have both implemented methods AND abstract methods.
 *     - Like a Python ABC where some methods have real bodies.
 *     - A class "extends" an abstract class (only one at a time).
 *
 * WHY TWO KEYWORDS?
 *   Use interface  → you're defining a shared capability/contract.
 *   Use abstract class → you're sharing code + enforcing a template method.
 *   This example uses both: Document (interface) + DocumentCreator (abstract class).
 *
 * @Override ANNOTATION
 *   Like Python's explicit override — it's optional but recommended.
 *   If you spell a method name wrong, the compiler will catch it.
 *
 * ACCESS MODIFIERS (public, private, protected)
 *   Python has no enforcement; Java enforces them at compile time.
 *   - public    → accessible from anywhere (like Python's normal attributes)
 *   - private   → accessible only within this class (like Python's __name)
 *   - protected → accessible within this class and subclasses
 *   - (none)    → package-private, accessible within the same folder/package
 *
 * TYPES ARE EXPLICIT
 *   Python: def create_document(self)    — return type is implied
 *   Java:   public abstract Document createDocument()  — return type required
 * -------------------------------------------------------------------------
 */

// -------------------------------------------------------------------------
// Step 1: The Product Interface
// All documents share this contract. The creator only ever uses this
// interface — it never knows the concrete type (PDF, Word, HTML).
//
// Python equivalent:
//   class Document(ABC):
//       @abstractmethod
//       def render(self): pass
// -------------------------------------------------------------------------

interface Document {
    /**
     * Display / output the document content.
     * Every class that "implements Document" must provide this method.
     */
    String render();

    /** Return the appropriate file extension (e.g. "pdf", "docx", "html"). */
    String getFileExtension();

    /** Return the MIME type for this document format. */
    String getMimeType();
}


// -------------------------------------------------------------------------
// Step 2: Concrete Products
// Each class "implements Document", meaning it fulfills every method in the
// interface. The keyword "implements" replaces Python's class Foo(Document).
// -------------------------------------------------------------------------

class PDFDocument implements Document {
    @Override
    public String render() {
        return "[PDF] Rendering vector graphics and embedded fonts...\n" +
               "  [PDF] Applying compression...\n" +
               "  [PDF] Document ready for print/share.";
    }

    @Override
    public String getFileExtension() { return "pdf"; }

    @Override
    public String getMimeType() { return "application/pdf"; }
}


class WordDocument implements Document {
    @Override
    public String render() {
        return "[Word] Applying paragraph styles...\n" +
               "  [Word] Generating .docx XML structure...\n" +
               "  [Word] Document ready for editing.";
    }

    @Override
    public String getFileExtension() { return "docx"; }

    @Override
    public String getMimeType() {
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
    }
}


class HTMLDocument implements Document {
    @Override
    public String render() {
        return "[HTML] Building DOM structure...\n" +
               "  [HTML] Applying CSS styles...\n" +
               "  [HTML] Document ready for browser display.";
    }

    @Override
    public String getFileExtension() { return "html"; }

    @Override
    public String getMimeType() { return "text/html"; }
}


// -------------------------------------------------------------------------
// Step 3: The Abstract Creator — defines the Factory Method
//
// "abstract class" is used here (not interface) because we want:
//   a) One abstract method: createDocument() — subclasses must override this.
//   b) Shared implemented methods: openDocument(), exportDocument() — code
//      that uses the factory method and is inherited for free.
//
// Python equivalent:
//   class DocumentCreator(ABC):
//       @abstractmethod
//       def create_document(self): pass
//
//       def open_document(self): ...  # shared logic
// -------------------------------------------------------------------------

abstract class DocumentCreator {

    /**
     * THE FACTORY METHOD.
     * Subclasses decide which Document type to create.
     * This is the one place where a concrete class name appears.
     *
     * "abstract" means this class cannot implement it — subclasses must.
     */
    public abstract Document createDocument();

    /**
     * Shared workflow that uses the factory method.
     * This method never names PDFDocument, WordDocument, etc.
     * It only uses the Document interface — that's the whole point.
     */
    public void openDocument() {
        System.out.println("  Creating document via factory method...");
        Document doc = createDocument();   // <-- the factory method call
        System.out.println("  " + doc.render());
        System.out.println("  Saving as 'report." + doc.getFileExtension() + "'");
        System.out.println("  MIME type: " + doc.getMimeType());
    }

    /**
     * Another shared workflow — demonstrates reuse across different products.
     * Works for PDF, Word, HTML, and any future type without changes here.
     */
    public void exportDocument(String filename) {
        Document doc = createDocument();
        String extension = doc.getFileExtension();
        System.out.println("  Exporting '" + filename + "." + extension + "'...");
        System.out.println("  " + doc.render());
        System.out.println("  Export complete: " + filename + "." + extension);
    }
}


// -------------------------------------------------------------------------
// Step 4: Concrete Creators
// Each subclass overrides ONLY createDocument(). All other behavior —
// openDocument(), exportDocument() — is inherited unchanged.
//
// "extends" is Java's keyword for subclassing (Python uses parentheses).
//   Python: class PDFCreator(DocumentCreator):
//   Java:   class PDFCreator extends DocumentCreator { ... }
// -------------------------------------------------------------------------

class PDFCreator extends DocumentCreator {
    @Override
    public Document createDocument() {
        return new PDFDocument();   // "new" creates an instance, like Python's PDFDocument()
    }
}


class WordCreator extends DocumentCreator {
    @Override
    public Document createDocument() {
        return new WordDocument();
    }
}


class HTMLCreator extends DocumentCreator {
    @Override
    public Document createDocument() {
        return new HTMLDocument();
    }
}


// -------------------------------------------------------------------------
// Step 5: Client code
//
// These methods accept a DocumentCreator and never reference PDF/Word/HTML.
// They work with any current or future creator without modification.
//
// Note: In Java, standalone functions don't exist — everything is a method.
// "static" here means the method belongs to the class itself, not an instance.
// We call it as ClientCode.generateMonthlyReport(...), not new ClientCode()...
// -------------------------------------------------------------------------

class ClientCode {

    /**
     * Works with ANY DocumentCreator without knowing the concrete type.
     * Python equivalent: def generate_monthly_report(creator: DocumentCreator)
     */
    public static void generateMonthlyReport(DocumentCreator creator) {
        System.out.println("  Generating monthly report...");
        creator.openDocument();
    }

    public static void exportContract(DocumentCreator creator, String companyName) {
        creator.exportDocument(companyName + "_contract");
    }
}


// -------------------------------------------------------------------------
// Demo — the main entry point
//
// In Java, execution always starts at:
//   public static void main(String[] args)
//
// Unlike Python's:  if __name__ == "__main__":
// Java always has exactly one main() and the JVM calls it directly.
//
// The class containing main() must match the filename.
// This file is Example.java, so the public class is "Example".
// -------------------------------------------------------------------------

public class Example {

    public static void main(String[] args) {

        System.out.println("=".repeat(60));
        System.out.println("Factory Method Pattern Demo: Document Creator");
        System.out.println("=".repeat(60));

        // In Java, arrays are typed and fixed-size.
        // DocumentCreator[] means "array of DocumentCreator references".
        // Each slot holds a PDFCreator, WordCreator, or HTMLCreator —
        // this works because they all extend DocumentCreator (polymorphism).
        DocumentCreator[] creators = {
            new PDFCreator(),
            new WordCreator(),
            new HTMLCreator()
        };

        // --- Scene 1: Basic usage with each creator ---
        // Java's enhanced for-loop:  for (Type var : collection)
        // Python equivalent:         for creator in creators:
        String[] names = { "PDF", "Word", "HTML" };
        for (int i = 0; i < creators.length; i++) {
            System.out.println("\n--- " + names[i] + " Creator: openDocument() ---");
            creators[i].openDocument();
        }

        // --- Scene 2: Client function works with any creator ---
        System.out.println("\n--- Client function: generateMonthlyReport ---");
        for (int i = 0; i < creators.length; i++) {
            System.out.println("\n  Using " + names[i] + "Creator:");
            ClientCode.generateMonthlyReport(creators[i]);
        }

        // --- Scene 3: Another shared workflow ---
        System.out.println("\n--- Client function: exportContract ---");
        ClientCode.exportContract(new PDFCreator(), "AcmeCorp");
        System.out.println();
        ClientCode.exportContract(new WordCreator(), "GlobalTech");

        System.out.println("\n" + "=".repeat(60));
        System.out.println("Key takeaway: generateMonthlyReport() was written once.");
        System.out.println("It works with PDF, Word, and HTML without any changes.");
        System.out.println("=".repeat(60));
    }
}
