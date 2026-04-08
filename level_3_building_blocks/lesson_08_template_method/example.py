"""
Lesson 8: Template Method Pattern
==================================
Example: A data mining pipeline.

=============================================================
WHAT IS THE TEMPLATE METHOD PATTERN? (Read this first!)
=============================================================

Imagine you need to fill out three different tax forms: one for a sole
proprietor, one for a corporation, and one for a non-profit.

Each form is DIFFERENT, but they all follow the SAME GENERAL PROCESS:
  1. Gather your income information
  2. Calculate deductions
  3. Compute the tax owed
  4. Sign and submit

The PROCESS is fixed (you always do those steps in that order).
The DETAILS of each step differ (a corporation calculates deductions
differently than a sole proprietor).

That is the Template Method Pattern in a nutshell:
  - Define a fixed SKELETON (sequence of steps) in a base class
  - Let subclasses fill in the DETAILS of each step

THE TAX FORM ANALOGY APPLIED TO THIS CODE:
-------------------------------------------
  DataMiner (base class) = the tax form template
  mine() method          = the skeleton: "always do steps 1-2-3-4-5 in order"
  PDFMiner / CSVMiner    = specific form types that fill in the blanks

THE THREE TYPES OF METHODS:
----------------------------
1. ABSTRACT methods (must override):
   - open_file(), extract_data(), parse_data()
   - These steps are DIFFERENT for every file type — so we leave them blank
     in the base class and REQUIRE subclasses to implement them.
   - If a subclass forgets, Python will raise a TypeError when you try
     to create an instance of that subclass.

2. CONCRETE methods (don't override):
   - analyze_data()
   - This step is IDENTICAL for all file types — the analysis logic doesn't
     care if the data came from a PDF or a CSV.
   - We implement it once in the base class so it's automatically shared.

3. HOOK methods (can override, but don't have to):
   - send_report()
   - The base class provides a default implementation (print to console).
   - Subclasses CAN override it for custom behaviour (e.g. send an email),
     but they don't HAVE to — the default will work fine.

WHY SHOULDN'T YOU OVERRIDE THE TEMPLATE METHOD (mine()) ITSELF?
----------------------------------------------------------------
The template method IS the algorithm. If subclasses could override it,
they could change the order of steps or skip steps entirely — breaking
the guarantee that the algorithm always runs in the correct sequence.

This is a KEY design principle: the parent class controls the algorithm's
STRUCTURE; subclasses control only the DETAILS.

Steps:
  open_file()    -> abstract  (file format differs)
  extract_data() -> abstract  (extraction logic differs)
  parse_data()   -> abstract  (parsing differs)
  analyze_data() -> concrete  (identical for all miners — stays in base)
  send_report()  -> hook      (default: print; subclasses may override)
"""

# NOTE FOR BEGINNERS: ABC (Abstract Base Class) and abstractmethod let us
# create the "template" — a class with some methods intentionally left blank,
# forcing subclasses to fill them in before they can be used.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Abstract Base Class — defines the template
# This is the "tax form template" — it has the structure, but some sections
# must be filled in by whoever uses the form.
# ---------------------------------------------------------------------------

class DataMiner(ABC):
    """
    Base class for all data miners.
    The `mine()` method is the Template Method — it defines the algorithm
    structure and must not be overridden by subclasses.
    """

    def mine(self, path):
        """
        Template Method.
        Defines the INVARIANT (never-changing) algorithm.
        Calls each step in the correct order.
        Subclasses inherit this behaviour automatically — they never touch it.

        NOTE FOR BEGINNERS: 'invariant' just means "this never changes".
        No matter which subclass calls mine(), these exact 5 steps always
        run in this exact order. That's the guarantee this pattern provides.
        """
        # NOTE FOR BEGINNERS: self.__class__.__name__ gives us the name of the
        # ACTUAL class being used (e.g. "PDFMiner" or "CSVMiner"), even when
        # called from the base class. This is called "polymorphism" — the same
        # code behaves differently depending on the actual object type.
        print(f"\n[{self.__class__.__name__}] Starting mining: {path}")
        print("-" * 50)

        # Step 1: Open the file and get its raw content (abstract — must override)
        raw_content  = self.open_file(path)

        # Step 2: Extract the relevant data from the raw content (abstract)
        raw_data     = self.extract_data(raw_content)

        # Step 3: Parse the extracted data into structured records (abstract)
        parsed_data  = self.parse_data(raw_data)

        # Step 4: Analyze the parsed data — compute summary stats (concrete)
        # KEY INSIGHT: analyze_data() is defined in THIS base class and is
        # the SAME for all miners. Subclasses don't need to (and shouldn't)
        # override it — they get it for free.
        analysis     = self.analyze_data(parsed_data)

        # Step 5: Send the report (hook — default is print, can be overridden)
        self.send_report(analysis)

        print("-" * 50)
        print(f"[{self.__class__.__name__}] Mining complete.\n")

    # -----------------------------------------------------------------------
    # Abstract steps: subclasses MUST implement these
    # The @abstractmethod decorator enforces this — Python will raise an error
    # if a subclass forgets to implement any of these.
    # -----------------------------------------------------------------------

    @abstractmethod
    def open_file(self, path):
        """Open the file and return its raw content as a string."""
        # NOTE FOR BEGINNERS: There's no code here — no 'return', no logic.
        # That's intentional! The base class says "this step exists, but I
        # don't know how to do it — the subclass must figure it out."

    @abstractmethod
    def extract_data(self, raw_content):
        """Extract the relevant portion of raw content."""

    @abstractmethod
    def parse_data(self, raw_data):
        """Parse extracted data into a list of records (dicts)."""

    # -----------------------------------------------------------------------
    # Concrete step: identical for all miners, so fully implemented here
    # Subclasses should NOT override this — they inherit it for free.
    # -----------------------------------------------------------------------

    def analyze_data(self, records):
        """
        Compute a simple summary of the parsed records.
        This step is the same regardless of file format, so we implement it
        once here and all subclasses automatically get it.
        """
        if not records:
            return {"count": 0, "fields": []}

        # list(records[0].keys()) gets the field names from the first record
        # NOTE FOR BEGINNERS: .keys() on a dict returns all its key names.
        # e.g. {"Name": "Alice", "Age": 30}.keys() -> ["Name", "Age"]
        # We wrap it in list() to convert it from a dict_keys view to a list.
        field_names = list(records[0].keys())

        summary = {
            "count":  len(records),    # total number of records
            "fields": field_names,     # list of field/column names
            "sample": records[0],      # the first record as an example
        }
        print(f"  [analyze] {len(records)} record(s), fields: {field_names}")
        return summary

    # -----------------------------------------------------------------------
    # Hook method: has a working default, but subclasses MAY override it
    # A "hook" is an optional customisation point.
    # The base class provides sensible default behaviour, but if a subclass
    # has a special need (like emailing the report instead of printing it),
    # it can override this without affecting any other step.
    # -----------------------------------------------------------------------

    def send_report(self, analysis):
        """
        Default report delivery: print to console.
        Override this to send an email, write to a database, etc.
        """
        print(f"  [report]  Count={analysis['count']}, "
              f"Fields={analysis['fields']}")
        # .get("sample") safely retrieves "sample" — returns None if missing
        # (instead of crashing with a KeyError like analysis["sample"] would)
        if analysis.get("sample"):
            print(f"  [report]  First record: {analysis['sample']}")


# ---------------------------------------------------------------------------
# Concrete Subclass 1: PDF Miner (simulated)
# This is one specific "version" of the form — it fills in the abstract steps
# with PDF-specific logic, and also overrides the send_report hook.
# ---------------------------------------------------------------------------

class PDFMiner(DataMiner):
    """
    Mines data from a (simulated) PDF file.
    Overrides the three abstract steps with PDF-specific logic.
    Also overrides the send_report hook to demonstrate customisation.

    NOTE: We do NOT override mine() — that stays in the base class.
    PDFMiner only fills in the blanks; it doesn't change the algorithm.
    """

    def open_file(self, path):
        # In a real system this would use a library like PyPDF2.
        # Here we simulate reading a PDF by returning mock content.
        # The rest of the algorithm doesn't care — it just gets a string back.
        print(f"  [open]    Opening PDF file: {path}")
        return (
            "%%PDF-1.4\n"                               # PDF header line
            "Name: Alice | Age: 30 | City: New York\n"  # data lines
            "Name: Bob   | Age: 25 | City: London\n"
            "Name: Carol | Age: 35 | City: Paris\n"
            "%%EOF"                                     # PDF footer line
        )

    def extract_data(self, raw_content):
        print("  [extract] Stripping PDF headers/footers")
        # NOTE FOR BEGINNERS: .splitlines() breaks a multi-line string into
        # a list of individual lines.
        # e.g. "a\nb\nc".splitlines() -> ["a", "b", "c"]
        lines = raw_content.splitlines()
        # List comprehension: keep only lines that contain the "|" character
        # (those are the actual data lines; header/footer don't have "|")
        # NOTE FOR BEGINNERS: [expr for item in list if condition] is a
        # compact way to filter a list. Equivalent to:
        #   data_lines = []
        #   for line in lines:
        #       if "|" in line:
        #           data_lines.append(line)
        data_lines = [line for line in lines if "|" in line]
        return "\n".join(data_lines)   # rejoin the kept lines into one string

    def parse_data(self, raw_data):
        print("  [parse]   Parsing pipe-delimited PDF data")
        records = []
        for line in raw_data.splitlines():
            # Split each line by "|" to get individual "key: value" parts
            # .strip() removes surrounding whitespace from each part
            parts = [p.strip() for p in line.split("|")]
            record = {}
            for part in parts:
                if ":" in part:
                    # split(":", 1) splits on the FIRST colon only
                    # (the '1' means "max 1 split") — important if values
                    # could also contain colons
                    key, value = part.split(":", 1)
                    record[key.strip()] = value.strip()
            if record:  # only add non-empty records
                records.append(record)
        return records

    def send_report(self, analysis):
        # KEY INSIGHT: By overriding this HOOK method, PDFMiner changes the
        # presentation of the report without touching any other step.
        # The mine() template still calls send_report() the same way —
        # but now it calls THIS version instead of the base class version.
        print(f"  [report]  *** PDF Mining Report ***")
        print(f"  [report]  Records found : {analysis['count']}")
        # ", ".join(list) creates a comma-separated string from a list
        # e.g. ", ".join(["Name", "Age"]) -> "Name, Age"
        print(f"  [report]  Fields        : {', '.join(analysis['fields'])}")


# ---------------------------------------------------------------------------
# Concrete Subclass 2: CSV Miner
# This subclass fills in the three abstract steps but does NOT override the
# send_report hook — it's happy with the default "print to console" behaviour.
# ---------------------------------------------------------------------------

class CSVMiner(DataMiner):
    """
    Mines data from a CSV file (simulated).
    Overrides only the abstract steps — uses the default send_report hook.

    This shows that hooks are OPTIONAL: you only override a hook when you
    need different behaviour. Otherwise the base class default is used.
    """

    def open_file(self, path):
        print(f"  [open]    Opening CSV file: {path}")
        # Simulated CSV content — first line is header, rest are data rows
        return (
            "id,product,price,stock\n"
            "1,Widget A,9.99,100\n"
            "2,Widget B,14.50,45\n"
            "3,Gadget X,29.99,12\n"
        )

    def extract_data(self, raw_content):
        print("  [extract] Reading CSV rows")
        # CSV doesn't need complex extraction — just remove leading/trailing
        # whitespace and newlines. .strip() handles that.
        return raw_content.strip()

    def parse_data(self, raw_data):
        print("  [parse]   Parsing CSV into records")
        lines = raw_data.splitlines()
        if not lines:
            return []
        # First line of CSV is the header row — split by comma to get names
        headers = [h.strip() for h in lines[0].split(",")]
        records = []
        # NOTE FOR BEGINNERS: lines[1:] is LIST SLICING — it gives us all
        # items from index 1 onwards, skipping the header row at index 0.
        # e.g. ["header", "row1", "row2"][1:] -> ["row1", "row2"]
        for line in lines[1:]:
            values = [v.strip() for v in line.split(",")]
            # zip() pairs each header with its corresponding value
            # e.g. zip(["id","name"], ["1","Alice"]) -> [("id","1"),("name","Alice")]
            # dict() turns those pairs into a dictionary: {"id":"1", "name":"Alice"}
            records.append(dict(zip(headers, values)))
        return records
        # send_report is NOT defined here — CSVMiner uses the base class default


# ---------------------------------------------------------------------------
# Demo
# Both miners share the exact same mine() algorithm.
# Only their open/extract/parse steps differ.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("  Template Method Pattern — Data Mining Demo")
    print("=" * 55)

    # Create instances of each concrete miner and run them
    # Notice: we call .mine() on both — same method, different behaviour
    # because the abstract steps are implemented differently in each class
    pdf_miner = PDFMiner()
    pdf_miner.mine("report_2024.pdf")

    csv_miner = CSVMiner()
    csv_miner.mine("inventory.csv")

    # --- POLYMORPHISM DEMO ---
    # KEY INSIGHT: Because both PDFMiner and CSVMiner share the same interface
    # (they both have a mine() method inherited from DataMiner), we can store
    # them in a list and call mine() on each one in a loop.
    # Python figures out at runtime which version of mine() to call
    # (actually mine() is the same — but the abstract steps it calls differ).
    print("=" * 55)
    print("  Polymorphic usage: run all miners from a list")
    print("=" * 55)

    # NOTE FOR BEGINNERS: zip(list1, list2) pairs items by position.
    # zip([miner1, miner2], ["file1", "file2"]) -> (miner1, "file1"), (miner2, "file2")
    miners = [PDFMiner(), CSVMiner()]
    files  = ["data.pdf", "data.csv"]

    for miner, file in zip(miners, files):
        miner.mine(file)
