"""
================================================================================
SOLUTION: ConfigManager Singleton
================================================================================

This is the completed solution for the Singleton exercise.
Compare it against your own attempt — there may be more than one valid approach!

QUICK RECAP — WHY SINGLETON?
------------------------------
A ConfigManager holds your application's settings (theme, language, font size,
etc.). Every part of your app should read from and write to the SAME settings
object. If each part of your app created its own ConfigManager, one part might
set theme="dark" while another part still sees the default, causing inconsistent
behaviour. The Singleton pattern prevents this entirely.

HOW THIS DIFFERS FROM THE LOGGER EXAMPLE:
-------------------------------------------
The pattern is identical. The only difference is the PURPOSE:
  - SingletonLogger  → stores log messages, writes to a log file
  - ConfigManager    → stores key-value settings for the whole application

Both use the exact same __new__ trick to enforce "only one object ever".

WHAT TO LOOK FOR IN THIS FILE:
--------------------------------
  - _instance = None  →  class variable, shared across all calls
  - __new__(cls)      →  intercepts object creation before __init__ runs
  - super().__new__() →  delegates actual object construction to Python's base
  - _settings = {}    →  initialized ONCE inside the 'if None' guard
  - set/get/show_all  →  the useful methods — same dict no matter who calls them
================================================================================
"""


class ConfigManager:
    # -------------------------------------------------------------------------
    # CLASS VARIABLE: _instance
    # -------------------------------------------------------------------------
    # This variable is owned by the ConfigManager CLASS, not by any individual
    # object. Think of it as a sticky note attached to the blueprint (the class)
    # rather than to any house built from that blueprint (an instance).
    #
    # It is shared across every call to ConfigManager(), so it gives us one
    # reliable place to check: "does an object already exist?"
    #
    # It starts as None because at the moment Python reads this class definition,
    # no ConfigManager object has been created yet.
    # -------------------------------------------------------------------------
    _instance = None

    # -------------------------------------------------------------------------
    # __new__: CONTROLLING OBJECT CREATION
    # -------------------------------------------------------------------------
    # Every time someone writes ConfigManager() anywhere in the codebase,
    # Python calls __new__ FIRST, before __init__.
    #
    # Normal classes let __new__ run invisibly (Python's default __new__
    # just creates a fresh blank object every time). We override it here
    # so we can intercept that creation and decide: make a new one, or
    # return the one that already exists?
    #
    # 'cls' is the class itself (ConfigManager). We use 'cls' instead of
    # 'self' because at this point there is no object yet — 'self' only
    # exists once an object has been created.
    # -------------------------------------------------------------------------
    def __new__(cls):
        # Check if we have already created a ConfigManager object.
        if cls._instance is None:
            # -----------------------------------------------------------------
            # FIRST CALL ONLY: Create the actual object.
            # -----------------------------------------------------------------
            # super().__new__(cls) asks Python's built-in base class ('object')
            # to do the normal work of allocating memory and returning a fresh
            # ConfigManager object. We store it in cls._instance so all future
            # calls can find it.
            #
            # KEY INSIGHT: We are assigning to cls._instance (the class
            # variable), NOT to self._instance. There is no 'self' yet!
            # -----------------------------------------------------------------
            cls._instance = super().__new__(cls)

            # Now we set up the _settings dictionary — and we do it HERE,
            # inside the 'if _instance is None' guard.
            #
            # WHY NOT IN __init__?
            # __init__ runs every single time ConfigManager() is called.
            # If we wrote self._settings = {} inside __init__, each call
            # would WIPE OUT all the settings that were stored before!
            # By initializing here, this line runs exactly ONCE.
            cls._instance._settings = {}

        # Return the one-and-only ConfigManager object.
        # On the first call, we return the object we just created.
        # On every subsequent call, _instance already has a value, so we
        # skip the if-block entirely and return the existing object.
        return cls._instance

    def set(self, key, value):
        # Store a setting using a key-value pair.
        # Example: config.set("theme", "dark") stores "dark" under the key "theme".
        #
        # Because every call to ConfigManager() returns the SAME object,
        # self._settings is always the SAME dictionary. It doesn't matter
        # whether you call config1.set(...) or config2.set(...) — both
        # variables point to the same object, so they write to the same dict.
        #
        # NOTE FOR BEGINNERS: dict[key] = value is how you add or update
        # an entry in a Python dictionary.
        self._settings[key] = value

    def get(self, key, default=None):
        # Retrieve a setting by key. If the key doesn't exist, return the
        # default value instead of crashing with a KeyError.
        #
        # NOTE FOR BEGINNERS: dict.get(key, default) is a safe way to look
        # up a dictionary entry. It works like this:
        #   - If the key IS in the dict  → return its value
        #   - If the key is NOT in dict  → return 'default' (None if not given)
        #
        # This is better than self._settings[key] because that would raise
        # a KeyError if the key is missing, potentially crashing your program.
        #
        # Example: config.get("theme")            → "dark" (if set)
        #          config.get("missing", "N/A")   → "N/A"  (key doesn't exist)
        return self._settings.get(key, default)

    def show_all(self):
        # Print every stored setting in a readable format.
        print("\n--- All Settings ---")

        # NOTE FOR BEGINNERS: dict.items() returns all key-value pairs from
        # a dictionary as a sequence of tuples: [(key1, val1), (key2, val2), ...]
        #
        # The loop 'for key, value in ...' "unpacks" each tuple into two
        # separate variables automatically. This is called tuple unpacking.
        # It's a very common and readable Python pattern.
        for key, value in self._settings.items():
            print(f"  {key}: {value}")


# =============================================================================
# VERIFICATION
# =============================================================================
# NOTE FOR BEGINNERS: 'if __name__ == "__main__"' means this block ONLY runs
# when you execute this file directly (python solution.py). If another file
# imports ConfigManager, this demo code stays quiet. See example.py for a
# fuller explanation of this pattern.
# =============================================================================
if __name__ == "__main__":

    # Create two ConfigManager "instances" — remember, with a Singleton,
    # both variables will point to the exact same underlying object.
    config1 = ConfigManager()
    config2 = ConfigManager()

    # 'is' checks IDENTITY (same object in memory), not just equality.
    # This should print True — proof that config1 and config2 are the
    # same object, not just two objects that happen to look similar.
    print(f"Same instance? {config1 is config2}")      # Same instance? True

    # Set some settings through config1 and config2.
    # It doesn't matter which variable we use — they're the same object,
    # so all three lines below are writing to the same _settings dictionary.
    config1.set("theme", "dark")
    config1.set("language", "en")
    config2.set("font_size", 14)    # Even though we use config2, it's the same dict!

    # KEY INSIGHT: config2.get("theme") returns "dark" even though we set
    # "theme" using config1. This is the Singleton in action — there is only
    # one _settings dictionary shared between all references.
    print(f"Theme: {config2.get('theme')}")            # Theme: dark

    # get() with a default: "missing" was never set, so we get "N/A" back
    # instead of a KeyError crash.
    print(f"Missing key: {config1.get('missing', 'N/A')}")  # Missing key: N/A

    # show_all prints every setting — all three we set above, regardless
    # of which variable (config1 vs config2) was used to set them.
    config1.show_all()
    # --- All Settings ---
    #   theme: dark
    #   language: en
    #   font_size: 14
