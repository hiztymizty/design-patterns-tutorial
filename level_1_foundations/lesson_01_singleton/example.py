"""
================================================================================
LESSON 1: THE SINGLETON PATTERN
================================================================================

WHAT IS THE SINGLETON PATTERN?
--------------------------------
The Singleton pattern ensures that a class can only ever create ONE object,
no matter how many times you try to create it. Every time you ask for a new
object, you get back the exact same one that already exists.

REAL-WORLD ANALOGY: The President
-----------------------------------
Think about the President of a country. There is only ONE president at a time.
If someone asks "who is the president?" twice, they both get the same person —
Python doesn't create a second president. The Singleton pattern works the same
way for objects in your code.

WHY WOULD YOU WANT ONLY ONE OBJECT?
-------------------------------------
Some things in a program should be shared and consistent everywhere:
  - A LOG FILE: If every part of your program creates its own logger,
    messages get scattered across different files. One shared logger keeps
    everything in one place.
  - A DATABASE CONNECTION: Opening a new connection every time is slow
    and wastes resources. One shared connection is more efficient.
  - SETTINGS/CONFIG: Your app's settings should be the same everywhere.
    You don't want one part reading "dark mode = on" while another reads
    "dark mode = off" from a different object.

WHAT YOU WILL LEARN IN THIS FILE:
-----------------------------------
  1. What a class variable is (vs an instance variable)
  2. What __new__ is and how it differs from __init__
  3. What 'cls' means vs 'self'
  4. What super().__new__(cls) does
  5. How to prove two variables point to the SAME object with 'is'
================================================================================
"""


class SingletonLogger:
    # -------------------------------------------------------------------------
    # CLASS VARIABLE: _instance
    # -------------------------------------------------------------------------
    # NOTE FOR BEGINNERS: There are two kinds of variables in a class:
    #
    #   INSTANCE variables: belong to ONE specific object. Each object has
    #   its own copy. Example: if you have two Dog objects, each has its
    #   own self.name.
    #
    #   CLASS variables: belong to the CLASS ITSELF, and are SHARED across
    #   ALL objects of that class (and across all calls to create objects).
    #   You define them at the class level, outside any method.
    #
    # Here, _instance is a CLASS variable. It is shared across every single
    # call to SingletonLogger(), which is exactly what we need — we want ONE
    # place to remember "have we made an object yet?"
    #
    # It starts as None, meaning: "no object has been created yet."
    # The underscore prefix (_instance) is a Python convention that means
    # "this is private — code outside this class shouldn't touch it directly."
    # -------------------------------------------------------------------------
    _instance = None

    # -------------------------------------------------------------------------
    # __new__: THE OBJECT CREATION METHOD
    # -------------------------------------------------------------------------
    # NOTE FOR BEGINNERS: You probably know __init__ as "the constructor" —
    # the method that runs when you create an object. But Python actually has
    # TWO steps when you write MyClass():
    #
    #   STEP 1 — __new__: Creates and RETURNS the actual object in memory.
    #                      This is where the object is "born".
    #   STEP 2 — __init__: Receives that newly created object (as 'self') and
    #                       sets up its attributes (like self.name = name).
    #
    # Normally you never write __new__ — Python handles it invisibly.
    # But for the Singleton pattern, we NEED to intercept Step 1, because
    # that's where we can say "wait, don't create a new one — return the old one."
    #
    # WHY 'cls' instead of 'self'?
    # 'self' refers to a specific OBJECT (an instance).
    # 'cls' refers to the CLASS ITSELF (SingletonLogger as a blueprint, not
    # any particular object made from it). We use 'cls' in __new__ because
    # at this point, we don't have an object yet — we're deciding WHETHER
    # to create one!
    # -------------------------------------------------------------------------
    def __new__(cls):
        # Every single time someone writes SingletonLogger() in their code,
        # Python calls this __new__ method first. Let's check if we already
        # made one:

        if cls._instance is None:
            # -----------------------------------------------------------------
            # FIRST TIME ONLY: No instance exists yet, so create one.
            # -----------------------------------------------------------------
            # KEY INSIGHT: This block only runs ONCE — the very first time
            # SingletonLogger() is called. After that, _instance is no longer
            # None, so we skip straight to the return statement below.
            #
            # 'super().__new__(cls)' means:
            #   - super() = "the parent class" (in this case, Python's built-in
            #     'object' class, which every class inherits from by default)
            #   - .__new__(cls) = "use the parent's normal __new__ method to
            #     actually build the object for class 'cls'"
            #
            # Think of it like: "OK, we've confirmed there's no president yet.
            # Use the normal election process to create one."
            # -----------------------------------------------------------------
            cls._instance = super().__new__(cls)

            # Now that the object exists, we set up its attributes.
            # We do this HERE in __new__ instead of __init__ on purpose!
            #
            # KEY INSIGHT: If we put self._logs = [] in __init__, it would run
            # EVERY time SingletonLogger() is called — resetting the list each
            # time! By putting it here (inside the 'if _instance is None' block),
            # it only runs ONCE when the object is first created.
            cls._instance._log_file = "app.log"
            cls._instance._logs = []

        # -----------------------------------------------------------------
        # EVERY TIME: Return the one-and-only instance.
        # -----------------------------------------------------------------
        # Whether we just created it (first call) or it already existed
        # (every subsequent call), we return the SAME object.
        # This is the heart of the Singleton: always hand back the same one.
        #
        # Analogy: "Who is the president?" — you always get the same answer,
        # regardless of how many times you ask.
        # -----------------------------------------------------------------
        return cls._instance

    def log(self, message):
        # Append the message to our shared log list, then print it.
        # Because ALL callers share the same SingletonLogger object,
        # self._logs is the SAME list for everyone — all log entries
        # end up in one place.
        #
        # NOTE FOR BEGINNERS: f-strings (the f"..." syntax) let you embed
        # variables directly inside a string using curly braces {}.
        # f"[LOG] {message}" produces something like "[LOG] App started"
        self._logs.append(message)
        print(f"[LOG] {message}")

    def show_logs(self):
        # Print every message that has been logged so far.
        print("\n--- All Logs ---")

        # 'for entry in self._logs' loops through the list one item at a time.
        # Each iteration, 'entry' holds the current message string.
        for entry in self._logs:
            print(f"  {entry}")


# =============================================================================
# RUNNING THE DEMO
# =============================================================================
# NOTE FOR BEGINNERS: This block — 'if __name__ == "__main__"' — is a very
# common Python pattern. Here's what it means:
#
# Every Python file has a special built-in variable called __name__.
#   - When you RUN a file directly (e.g., python example.py), Python sets
#     __name__ to the string "__main__".
#   - When a file is IMPORTED by another file, Python sets __name__ to
#     the module's filename instead (e.g., "example").
#
# So this 'if' block only runs when you execute THIS file directly.
# If someone imports this file to use SingletonLogger in their own project,
# the demo code below won't run automatically. This is considered good practice.
# =============================================================================
if __name__ == "__main__":

    # We create two variables that both "ask for" a SingletonLogger.
    # In a normal class, this would create two SEPARATE objects.
    # With our Singleton, both variables will point to the EXACT SAME object.
    logger1 = SingletonLogger()
    logger2 = SingletonLogger()

    # -------------------------------------------------------------------------
    # PROVING THEY ARE THE SAME OBJECT: 'is' vs '=='
    # -------------------------------------------------------------------------
    # NOTE FOR BEGINNERS: Python has two ways to compare things:
    #
    #   '==' checks if two values are EQUAL (same content).
    #       Example: [1, 2] == [1, 2] is True (same contents, different lists)
    #
    #   'is' checks if two variables point to the EXACT SAME OBJECT in memory
    #       (same identity, same address). It's a much stricter check.
    #       Example: [1, 2] is [1, 2] is False (same content, but two objects)
    #
    # KEY INSIGHT: 'logger1 is logger2' being True PROVES that both variables
    # are pointing to the very same object in memory — not just two objects
    # that happen to look the same, but literally the same one.
    # -------------------------------------------------------------------------
    print(f"logger1 is logger2: {logger1 is logger2}")  # True

    # Even though we're calling .log() on logger1 for some messages and
    # logger2 for others, all messages go to the same _logs list — because
    # logger1 and logger2 ARE the same object. It doesn't matter which
    # variable name you use; you're always talking to the one president.
    logger1.log("App started")
    logger2.log("User logged in")
    logger1.log("Data saved")

    # Call show_logs on logger1 — but since logger2 IS logger1, calling
    # logger2.show_logs() would give the exact same result.
    logger1.show_logs()
