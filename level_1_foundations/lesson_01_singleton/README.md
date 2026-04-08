# Lesson 1: The Singleton Pattern

**Difficulty:** Beginner | **Time:** ~30 minutes | **Pattern type:** Creational

---

## 1. The Problem

Imagine you are building an application that logs messages to a file. You have a `Logger` class, and different parts of your code each create their own `Logger` object:

```python
# In module A
logger = Logger()
logger.log("App started")

# In module B
logger = Logger()
logger.log("User logged in")

# In module C
logger = Logger()
logger.log("Data saved")
```

At first glance, this looks fine. But here is the hidden problem: each `Logger()` call creates a **brand new, separate object**. Now you have three loggers all trying to write to the same file at the same time. The result? Duplicate entries, out-of-order messages, and potentially corrupted logs.

What you really want is **one single Logger** that every part of your code shares. If module A logs something, module B can see it. If module C changes the log file path, everyone uses the new path.

This is exactly the problem the **Singleton pattern** solves.

---

## 2. The Analogy

Think about the president of a country. No matter who you ask — a senator, a journalist, a tourist — they will all point to the same person when asked "who is the president right now?" There is only ever one president at a time.

The Singleton pattern works the same way. No matter how many times you ask Python to give you a `Logger` (or any Singleton class), you always get back the exact same object. There is only one, shared by everyone.

Another analogy: your computer's printer spooler. Every application that wants to print goes through the same single spooler. You would not want five separate spoolers fighting over the printer — you want one that coordinates everything.

---

## 3. The Pattern

**Definition:** A Singleton ensures that a class has **only one instance** and provides a **global access point** to that instance.

The key insight is that the *class itself* is responsible for controlling how it gets created. Normally, when you call `MyClass()`, Python creates a brand new object every single time. With a Singleton, the class intercepts that creation and says: "Wait — do I already exist? If yes, just return myself."

Here is a simple diagram of how it works:

```
First call:           Second call:          Third call:
Logger()              Logger()              Logger()
    |                     |                     |
    v                     v                     v
_instance is None?    _instance exists!    _instance exists!
    YES                   NO                   NO
    |                     |                     |
    v                     v                     v
Create instance       Return existing      Return existing
Store in _instance    instance             instance
Return it
    |                     |                     |
    v                     v                     v
[Object at 0x1A2B]   [Object at 0x1A2B]   [Object at 0x1A2B]
                      (same address!)      (same address!)
```

The memory address is identical every time — it is literally the same object.

The mechanism that makes this work in Python is the `__new__` method. While `__init__` sets up an object *after* it is created, `__new__` controls the *creation itself*. By overriding `__new__`, we can intercept the "birth" of an object and redirect it to return the existing instance instead of making a new one.

---

## 4. The Code

Open `example.py` to follow along. Here is a walkthrough of every important piece:

**The class variable `_instance = None`**
This is stored on the *class itself*, not on any object. It starts as `None` (no instance exists yet) and later holds the single instance once it is created. The leading underscore is a Python convention meaning "this is for internal use."

**The `__new__` method**
```python
def __new__(cls):
    if cls._instance is None:
        cls._instance = super().__new__(cls)
        cls._instance._log_file = "app.log"
        cls._instance._logs = []
    return cls._instance
```
This is the heart of the pattern. Every time someone calls `SingletonLogger()`, Python runs `__new__` first. We check: does `_instance` already have a value? If not, we create the object using `super().__new__(cls)` (the normal creation path), initialize its attributes, and store it. If it already exists, we skip all that and just return what we already have.

**Why initialize in `__new__` instead of `__init__`?**
Good question. If you put initialization in `__init__`, it would run *every time* `SingletonLogger()` is called — even on the second or third call — because `__init__` always runs after `__new__`. By initializing in `__new__`, we only set up `_logs = []` the first time.

**The demo at the bottom**
```python
logger1 = SingletonLogger()
logger2 = SingletonLogger()
print(f"logger1 is logger2: {logger1 is logger2}")  # True
```
The `is` operator checks if two variables point to the *exact same object in memory* (not just equal values, but the same object). This prints `True`, confirming there is only one instance.

Run the file to see it in action:
```
logger1 is logger2: True
[LOG] App started
[LOG] User logged in
[LOG] Data saved

--- All Logs ---
  App started
  User logged in
  Data saved
```

---

## 5. Common Mistakes

**Mistake 1: Overusing the Singleton (this is the big one)**
New developers who learn Singleton often start using it everywhere — a Singleton for settings, a Singleton for the database, a Singleton for the user session, a Singleton for... everything. Resist this urge. Each Singleton you create is essentially a hidden global variable. Global state makes code harder to understand, harder to test, and harder to maintain. Only reach for Singleton when you have a genuine need for exactly one shared instance.

**Mistake 2: Not thinking about thread safety**
The code in `example.py` works perfectly in a normal single-threaded program. But in a multi-threaded application (where multiple threads run at the same time), two threads could both reach the `if cls._instance is None` check at the exact same moment — both see `None`, both try to create the instance, and now you have two. The solution involves using a threading lock, which is covered in the Interview Corner below.

**Mistake 3: Making tests harder**
Because a Singleton carries its state between uses, tests can interfere with each other. If test A logs some messages, and then test B runs, the logger from test A is still around with all its old messages. You need to reset Singletons between tests, which adds complexity. Many experienced developers avoid Singletons specifically because of this testing pain.

---

## 6. When NOT to Use It

**When a module-level variable would do the job**
Here is a Python secret: Python modules are *already* singletons. When you import a module, Python runs it once and caches it. Every subsequent import just returns the cached version. So if you need a single shared logger, you can often just do this:

```python
# logger.py
_logs = []

def log(message):
    _logs.append(message)
    print(f"[LOG] {message}")
```

Any file that does `import logger` gets the same module with the same `_logs` list. No class needed.

**When it makes testing harder**
If you find yourself writing a lot of test setup and teardown code just to manage a Singleton's state, that is a sign the Singleton is causing more harm than good. Consider using dependency injection instead — pass the shared object as a parameter rather than having classes reach out and grab it globally.

**When you just want convenient global access**
"I want to access this from anywhere without passing it around" is not a good enough reason on its own. That convenience comes at a real cost in code quality. If the only benefit is avoiding a parameter, reconsider.

---

## 7. The Exercise

Open `exercise.py`. Your task is to build a `ConfigManager` singleton — a class that stores application configuration settings as key-value pairs. Any part of the code that creates a `ConfigManager` should get the same instance.

The file has `TODO` comments guiding you through each step. Try to complete it without looking at the solution first. When you are done (or if you get stuck), check `solution.py` to compare.

**What you will practice:**
- Adding the `_instance` class variable
- Implementing `__new__` to control instantiation
- Storing and retrieving data from the singleton's internal dictionary

---

## 8. Interview Corner

These are real questions that come up in technical interviews about design patterns.

---

**"What is the Singleton pattern?"**

"The Singleton pattern is a creational design pattern that restricts a class to having only one instance and provides a global point of access to it. It is used when exactly one object is needed to coordinate actions across the system — for example, a logging service, a configuration manager, or a connection pool. In Python, it is typically implemented by overriding `__new__` to check if an instance already exists before creating a new one."

---

**"What are the drawbacks of Singleton?"**

"There are a few important ones. First, Singletons introduce hidden global state, which makes it harder to reason about your code — any part of the system can modify the Singleton, and that change is visible everywhere. Second, they make unit testing difficult because the state persists between tests. Third, they can cause problems in multi-threaded applications if not implemented carefully. And fourth, they are often overused as a convenient way to share data globally, when better alternatives like dependency injection would be cleaner."

---

**"How would you implement a thread-safe Singleton in Python?"**

"You can use a threading lock to ensure only one thread can execute the creation logic at a time. Here is the pattern:"

```python
import threading

class ThreadSafeSingleton:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:           # First check (no lock)
            with cls._lock:                  # Acquire lock
                if cls._instance is None:    # Second check (with lock)
                    cls._instance = super().__new__(cls)
        return cls._instance
```

"The double-checked locking pattern (checking `_instance` twice) avoids the overhead of acquiring the lock on every call. The lock is only acquired when there is a chance the instance does not exist yet."

---

**Next Lesson:** Lesson 2 — The Factory Method Pattern
