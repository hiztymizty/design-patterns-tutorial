/**
 * Lesson 6: Adapter Pattern — Java Example
 * ==========================================
 * An OldPrinter class with printDocument(String text).
 * A PrintingSystem interface that expects printJob(String title, String content, int copies).
 * A PrinterAdapter that wraps OldPrinter to satisfy PrintingSystem.
 *
 * Neither OldPrinter nor the client code is changed.
 *
 * Compile:  javac Example.java
 * Run:      java Example
 *
 * -------------------------------------------------------------------------
 * Java notes for Python developers:
 *
 * WHY THE ADAPTER PATTERN IS MORE EXPLICIT IN JAVA THAN PYTHON
 *   In Python, duck typing means you can pass any object to a function as
 *   long as it has the right methods — the interpreter checks at runtime.
 *
 *   Java is statically typed: if a method expects a PrintingSystem, the
 *   compiler rejects anything that doesn't formally declare it implements
 *   PrintingSystem — even if it happens to have the right methods.
 *
 *   This is why the Adapter pattern is especially visible in Java:
 *   you MUST explicitly write "implements PrintingSystem" on the adapter,
 *   and you MUST implement every method in the interface. The compiler
 *   enforces the contract at build time, not at runtime.
 *
 * INTERFACE = PURE CONTRACT
 *   interface PrintingSystem { ... }
 *   - Defines what a printer can do, not how it does it.
 *   - No instance variables, no method bodies (traditionally).
 *   - Many classes can implement the same interface.
 *   - Python equivalent: an ABC where every method is @abstractmethod.
 *
 * HOW THE ADAPTER WORKS
 *   PrinterAdapter:
 *     - "implements PrintingSystem"  → IS a new-style printer (the target)
 *     - holds an OldPrinter field    → HAS the legacy printer (the adaptee)
 *     - printJob() translates the structured call → old plain-text call
 *   This IS-A + HAS-A combination is the classic object adapter.
 *
 * CONSTRUCTOR SYNTAX
 *   Python: def __init__(self, old_printer):
 *   Java:   public PrinterAdapter(OldPrinter oldPrinter) { ... }
 *   The constructor shares the class name and has no return type.
 *
 * FINAL FIELDS
 *   "private final OldPrinter oldPrinter" means the reference cannot be
 *   reassigned after construction — similar to Python's convention of not
 *   reassigning self._old_printer, but enforced by the compiler.
 * -------------------------------------------------------------------------
 */

// -------------------------------------------------------------------------
// Step 1: The Adaptee — the existing "legacy" class we cannot change
//
// This class has its own interface: printDocument(String text).
// Other systems depend on it, so modifying it is off the table.
//
// Python equivalent:
//   class OldPrinter:
//       def __init__(self, printer_name="LegacyPrinter-3000"): ...
//       def print_document(self, text: str): ...
// -------------------------------------------------------------------------

class OldPrinter {
    // Java instance variables are declared at the class level, outside methods.
    // "private" means only code inside OldPrinter can read/write this field.
    private String printerName;

    // Constructor — called when you write: new OldPrinter("LaserPrinter-1998")
    public OldPrinter(String printerName) {
        // "this.printerName" refers to the field; "printerName" is the parameter.
        // Python equivalent: self.printer_name = printer_name
        this.printerName = printerName;
    }

    // Default constructor — Java doesn't have default parameter values,
    // so we overload the constructor instead.
    // Python equivalent: def __init__(self, printer_name="LegacyPrinter-3000")
    public OldPrinter() {
        this("LegacyPrinter-3000");  // calls the other constructor
    }

    /** Prints a plain text string — the only interface this old printer knows. */
    public void printDocument(String text) {
        System.out.println("  [" + printerName + "] Printing plain text:");
        System.out.println("  >>> " + text);
    }

    /** Old printer's own utility method. */
    public String getInkLevel() {
        return "Ink level: 75%";
    }

    // A "getter" — standard Java pattern for reading private fields.
    // Python equivalent: @property def printer_name(self): return self._printer_name
    public String getPrinterName() {
        return printerName;
    }
}


// -------------------------------------------------------------------------
// Step 2: The Target Interface — what the new client code expects
//
// All new printing code is written against this interface.
// It accepts structured parameters instead of a raw string.
//
// Python equivalent:
//   class NewPrintingSystem(ABC):
//       @abstractmethod
//       def print_job(self, title, content, copies): pass
//       @abstractmethod
//       def get_status(self): pass
// -------------------------------------------------------------------------

interface PrintingSystem {
    /**
     * Submit a structured print job.
     *
     * @param title   the document title
     * @param content the body text
     * @param copies  number of copies to print
     */
    void printJob(String title, String content, int copies);

    /** Return a human-readable status string for this printer. */
    String getStatus();
}


// -------------------------------------------------------------------------
// Step 3: A native implementation of PrintingSystem (for comparison)
//
// Shown so you can see how the adapter and the real printer look identical
// from the outside — the client code can't tell them apart.
// -------------------------------------------------------------------------

class ModernPrinter implements PrintingSystem {
    private String model;

    public ModernPrinter(String model) {
        this.model = model;
    }

    @Override
    public void printJob(String title, String content, int copies) {
        System.out.println("  [" + model + "] Rendering job:");
        System.out.println("    Title  : " + title);
        System.out.println("    Content: " + content);
        System.out.println("    Copies : " + copies);
    }

    @Override
    public String getStatus() {
        return model + ": Online (native)";
    }
}


// -------------------------------------------------------------------------
// Step 4: The Adapter
//
// PrinterAdapter bridges OldPrinter and PrintingSystem.
//
// It:
//   1. "implements PrintingSystem" — so it IS a PrintingSystem in Java's eyes.
//      The compiler will verify it provides printJob() and getStatus().
//   2. Stores an OldPrinter — delegation, not inheritance.
//      HAS-A is preferred over IS-A when wrapping unrelated classes.
//   3. Translates the new-style call into what OldPrinter understands.
//
// Python equivalent:
//   class PrinterAdapter(NewPrintingSystem):
//       def __init__(self, old_printer: OldPrinter): ...
//       def print_job(self, data: dict): ...
// -------------------------------------------------------------------------

class PrinterAdapter implements PrintingSystem {

    // "final" means this field can only be assigned once (in the constructor).
    // It's the Java way of signalling "this reference won't change".
    private final OldPrinter oldPrinter;

    /**
     * Constructor wraps the legacy printer.
     * The adapter owns the old printer — it calls it on every job.
     */
    public PrinterAdapter(OldPrinter oldPrinter) {
        this.oldPrinter = oldPrinter;
    }

    /**
     * TRANSLATION LOGIC — this is the heart of the adapter.
     *
     * The client calls printJob(title, content, copies) using the new interface.
     * We convert those structured arguments into a single plain-text string
     * that OldPrinter.printDocument(String) can accept.
     *
     * Neither the client nor OldPrinter changes — only this method exists
     * to bridge the gap.
     */
    @Override
    public void printJob(String title, String content, int copies) {
        // Build a plain-text representation the old printer understands.
        // Java's String.format() is like Python's f-strings or str.format().
        String text = String.format(
            "DOCUMENT: %s | Content: %s | Copies: %d",
            title, content, copies
        );

        // Delegate the actual printing to the wrapped OldPrinter.
        oldPrinter.printDocument(text);
    }

    /**
     * Adapts OldPrinter's getInkLevel() to satisfy the getStatus() contract.
     * The client expects getStatus(); the old printer only has getInkLevel().
     */
    @Override
    public String getStatus() {
        String ink = oldPrinter.getInkLevel();
        return oldPrinter.getPrinterName() + ": Online via adapter (" + ink + ")";
    }
}


// -------------------------------------------------------------------------
// Step 5: Client code
//
// These methods accept a PrintingSystem — they have no idea whether they're
// talking to a ModernPrinter or a PrinterAdapter wrapping an OldPrinter.
// That's the point: the adapter makes the old printer look like a new one.
//
// "static" methods belong to the class itself, not to an instance.
// We call them as ClientCode.submitReport(...) without creating a ClientCode.
// -------------------------------------------------------------------------

class ClientCode {

    /**
     * Accepts ANY PrintingSystem. Works with ModernPrinter and PrinterAdapter
     * without any modification — they're interchangeable from here.
     */
    public static void submitReport(PrintingSystem printer, String title,
                                    String content, int copies) {
        System.out.println("  Status : " + printer.getStatus());
        printer.printJob(title, content, copies);
    }

    /**
     * Prints a batch of jobs. Each job is a String array: [title, content].
     * (Java doesn't have built-in dict literals; a small String[] is simpler here.)
     */
    public static void printBatch(PrintingSystem printer, String[][] jobs, int copies) {
        System.out.println("  Submitting " + jobs.length + " job(s) to: " + printer.getStatus());
        for (int i = 0; i < jobs.length; i++) {
            System.out.println("  Job " + (i + 1) + ":");
            printer.printJob(jobs[i][0], jobs[i][1], copies);
        }
    }
}


// -------------------------------------------------------------------------
// Demo entry point
//
// public static void main(String[] args) is always where Java starts.
// The class name must match the filename: Example.java → public class Example
// -------------------------------------------------------------------------

public class Example {

    public static void main(String[] args) {

        System.out.println("=".repeat(65));
        System.out.println("Adapter Pattern Demo: Printing System");
        System.out.println("=".repeat(65));

        // --- Scene 1: Using the modern printer natively ---
        System.out.println("\n--- Scene 1: ModernPrinter (native) ---");
        ModernPrinter modern = new ModernPrinter("ModernPrinter-X1");
        ClientCode.submitReport(
            modern,
            "Invoice #1042",
            "Amount due: $1,500.00 - due by 2026-04-30",
            2
        );

        // --- Scene 2: Using OldPrinter through the adapter ---
        // The client calls PrintingSystem.printJob() — it has no idea an
        // OldPrinter is underneath. The adapter handles the translation.
        System.out.println("\n--- Scene 2: OldPrinter via PrinterAdapter ---");
        OldPrinter legacy = new OldPrinter("LaserPrinter-1998");
        PrintingSystem adapter = new PrinterAdapter(legacy);  // adapter IS-A PrintingSystem
        ClientCode.submitReport(
            adapter,
            "Invoice #1042",
            "Amount due: $1,500.00 - due by 2026-04-30",
            2
        );

        // --- Scene 3: Same client function, different printer types ---
        // Java's polymorphism: the array type is PrintingSystem[], so it can
        // hold both ModernPrinter and PrinterAdapter instances.
        System.out.println("\n--- Scene 3: Same client function, different printers ---");
        PrintingSystem[] printers = {
            new ModernPrinter("Office-Printer-A"),
            new PrinterAdapter(new OldPrinter("Basement-Printer-B"))
        };

        for (PrintingSystem printer : printers) {
            System.out.println("\n  Printer: " + printer.getStatus());
            printer.printJob(
                "Service Contract",
                "This agreement is entered into by both parties...",
                1
            );
        }

        // --- Scene 4: Batch printing through the adapter ---
        System.out.println("\n--- Scene 4: Batch printing through adapter ---");
        PrintingSystem batchAdapter = new PrinterAdapter(new OldPrinter("BatchPrinter-Classic"));
        String[][] jobs = {
            { "Invoice #1042",    "Amount due: $1,500.00" },
            { "Service Contract", "This agreement is entered into by both parties..." }
        };
        ClientCode.printBatch(batchAdapter, jobs, 1);

        // --- Scene 5: OldPrinter still works via its original interface ---
        // The adapter doesn't break the original — it just adds a new path.
        System.out.println("\n--- Scene 5: OldPrinter still works via its original interface ---");
        OldPrinter original = new OldPrinter("OriginalPrinter");
        original.printDocument("This is old-style plain text output.");
        System.out.println("  " + original.getInkLevel());

        System.out.println("\n" + "=".repeat(65));
        System.out.println("Key takeaway: OldPrinter was never modified.");
        System.out.println("submitReport() was written once and works with both printers.");
        System.out.println("PrinterAdapter is the only new code - all bridging is contained there.");
        System.out.println("=".repeat(65));
    }
}
