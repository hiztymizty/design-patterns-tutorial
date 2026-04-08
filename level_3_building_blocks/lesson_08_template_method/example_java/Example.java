// =============================================================================
// Template Method Pattern — Data Mining Example
// =============================================================================
//
// In Python, you can define a base class with methods that raise
// NotImplementedError to signal "subclasses must implement this."
// Java makes that contract explicit through the type system using
// the 'abstract' keyword. If a subclass forgets to implement an
// abstract method, the code won't even compile — the error is caught
// immediately rather than at runtime.
//
// Python equivalent structure:
//   class DataMiner(ABC):
//       @abstractmethod
//       def open_file(self): ...
//
// Java equivalent:
//   abstract class DataMiner {
//       abstract void openFile();
//   }
// =============================================================================

// In Java, each public class must live in a file whose name matches the class.
// Here we use a single file with one public class (Example) and several
// package-private (no modifier) classes. This is fine for small demos.

// -----------------------------------------------------------------------------
// Abstract Base Class
// -----------------------------------------------------------------------------

// The 'abstract' keyword on the class means:
//   - You cannot do: new DataMiner()  — just like ABC in Python
//   - It may contain a mix of abstract methods AND concrete methods
abstract class DataMiner {

    // -------------------------------------------------------------------------
    // THE TEMPLATE METHOD
    //
    // 'final' means NO subclass can override this method.
    // Python has no equivalent — by convention Python uses a leading
    // underscore or a comment to say "don't override this," but nothing
    // actually stops you. Java's 'final' enforces it at compile time.
    //
    // This is the heart of the Template Method pattern: the algorithm's
    // skeleton is locked here; only the steps are swappable.
    // -------------------------------------------------------------------------
    final void mine(String filePath) {
        openFile(filePath);   // abstract — subclass decides how
        extractData();        // abstract — subclass decides how
        parseData();          // abstract — subclass decides how
        analyzeData();        // hook    — subclass may optionally override
        closeFile();          // concrete — shared logic, defined below
    }

    // -------------------------------------------------------------------------
    // ABSTRACT METHODS — subclasses MUST implement these.
    //
    // In Python you would write:
    //   @abstractmethod
    //   def open_file(self, file_path): ...
    //
    // In Java the 'abstract' keyword does the same job. There is no body {}
    // — just a semicolon. The compiler will refuse to instantiate any subclass
    // that leaves any of these unimplemented.
    // -------------------------------------------------------------------------
    abstract void openFile(String filePath);
    abstract void extractData();
    abstract void parseData();

    // -------------------------------------------------------------------------
    // HOOK METHOD — subclasses CAN override this, but don't have to.
    //
    // A "hook" has a default implementation (even if it does nothing).
    // Compare with abstract methods, which have NO implementation at all.
    //
    // Python equivalent:
    //   def analyze_data(self):          # base class provides a default
    //       print("Running default analysis...")
    //
    // Subclasses override hooks to extend behaviour; they override abstract
    // methods because they have no choice.
    // -------------------------------------------------------------------------
    void analyzeData() {
        System.out.println("  [DataMiner] Running default statistical analysis...");
    }

    // -------------------------------------------------------------------------
    // CONCRETE METHOD — fully implemented in the base class.
    // Subclasses inherit this as-is (they could override it, but typically
    // won't because it's shared, stable logic).
    // -------------------------------------------------------------------------
    void closeFile() {
        System.out.println("  [DataMiner] Closing file and freeing resources.");
    }
}

// -----------------------------------------------------------------------------
// Concrete Subclass 1 — CSV
// -----------------------------------------------------------------------------

// In Java you extend exactly one class using 'extends'.
// Python uses parentheses: class CSVMiner(DataMiner):
class CSVMiner extends DataMiner {

    // @Override is an annotation (like a decorator, but informational).
    // It tells the compiler: "I intend to override a method from the parent."
    // If you misspell the method name, the compiler catches the error.
    // In Python there is no equivalent — typos silently create a new method.
    @Override
    void openFile(String filePath) {
        System.out.println("  [CSVMiner]  Opening CSV file: " + filePath);
    }

    @Override
    void extractData() {
        System.out.println("  [CSVMiner]  Extracting rows with a CSV reader...");
    }

    @Override
    void parseData() {
        System.out.println("  [CSVMiner]  Parsing comma-separated columns into records.");
    }

    // analyzeData() is intentionally NOT overridden here.
    // The hook's default implementation from DataMiner will run instead.
}

// -----------------------------------------------------------------------------
// Concrete Subclass 2 — PDF
// -----------------------------------------------------------------------------
class PDFMiner extends DataMiner {

    @Override
    void openFile(String filePath) {
        System.out.println("  [PDFMiner]  Opening PDF file: " + filePath);
    }

    @Override
    void extractData() {
        System.out.println("  [PDFMiner]  Extracting text blocks from PDF pages...");
    }

    @Override
    void parseData() {
        System.out.println("  [PDFMiner]  Parsing unstructured text into structured records.");
    }

    // This subclass DOES override the hook to provide specialised analysis.
    @Override
    void analyzeData() {
        System.out.println("  [PDFMiner]  Running NLP-based analysis on extracted text.");
    }
}

// -----------------------------------------------------------------------------
// Entry Point
// -----------------------------------------------------------------------------

// In Java, program execution begins at a static method called main().
// 'static' means it belongs to the class itself, not to any instance —
// so Java can call it without creating an object first.
// 'String[] args' holds any command-line arguments (like sys.argv in Python).
public class Example {

    public static void main(String[] args) {

        System.out.println("=== Template Method Pattern: Data Mining ===\n");

        // We can hold either miner in a DataMiner reference because both
        // ARE DataMiners (polymorphism — same idea as Python's duck typing,
        // but checked at compile time via the class hierarchy).
        DataMiner miner;

        // --- Run the CSV miner ---
        System.out.println("--- Mining a CSV file ---");
        miner = new CSVMiner();
        miner.mine("sales_data.csv");
        // The template method mine() calls openFile → extractData → parseData
        // → analyzeData (default) → closeFile.

        System.out.println();

        // --- Run the PDF miner ---
        System.out.println("--- Mining a PDF file ---");
        miner = new PDFMiner();
        miner.mine("annual_report.pdf");
        // Same skeleton, different steps — and the hook is overridden here.

        System.out.println();
        System.out.println("Notice: the order of steps is always the same.");
        System.out.println("The 'final' keyword on mine() guarantees that.");
    }
}
