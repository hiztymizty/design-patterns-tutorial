"""
Exercise: Build a ConfigManager Singleton

Your task: Complete the ConfigManager class so that:
1. Only ONE instance can ever exist
2. It stores configuration as key-value pairs
3. Any part of the code that creates a ConfigManager gets the SAME instance

Follow the TODO comments below!
"""


class ConfigManager:
    # TODO 1: Add a class variable to store the single instance
    #         (hint: _instance = None)

    def __new__(cls):
        # TODO 2: Check if an instance already exists.
        #   - If not, create one and initialize an empty dict called _settings
        #   - If yes, return the existing one
        # Hint: Look at how SingletonLogger does it in example.py
        pass

    def set(self, key, value):
        # TODO 3: Store the key-value pair in self._settings
        pass

    def get(self, key, default=None):
        # TODO 4: Return the value for the key, or default if not found
        # Hint: Python dicts have a .get() method
        pass

    def show_all(self):
        # TODO 5: Print all settings
        # Hint: Loop through self._settings.items()
        pass


# Test your implementation:
if __name__ == "__main__":
    # These should be the SAME instance
    config1 = ConfigManager()
    config2 = ConfigManager()
    print(f"Same instance? {config1 is config2}")  # Should print: True

    # Setting from one should be visible from the other
    config1.set("theme", "dark")
    config1.set("language", "en")
    config2.set("font_size", 14)

    print(f"Theme: {config2.get('theme')}")           # Should print: dark
    print(f"Missing key: {config1.get('missing', 'N/A')}")  # Should print: N/A

    config1.show_all()
