# Lesson 9: The Facade Pattern

---

## 1. The Problem

You are building a home automation app. A user presses "Movie Mode" and you need to:

1. Dim the lights to 30%
2. Close the motorised blinds
3. Power on the projector
4. Lower the projector screen
5. Turn on the sound amplifier
6. Set the amplifier input to HDMI
7. Set the volume to 50%
8. Start the DVD player

That is eight method calls across six different objects, each with its own API. Your application code ends up looking like this:

```python
lights.dim(30)
blinds.close()
projector.on()
screen.lower()
amp.on()
amp.set_input("HDMI")
amp.set_volume(50)
dvd.on()
```

Now imagine this sequence written in three different places in your codebase: the mobile app, the voice assistant integration, and the physical wall panel. Any time the sequence changes — say, you add a new device — you have to update all three places. And every developer on your team has to know all six APIs.

The Facade pattern solves this by wrapping the complexity behind one simple interface.

---

## 2. The Analogy

Think about the power button on your TV.

When you press it, the television:
- Initialises the display controller
- Warms up the backlight
- Loads the operating system
- Tunes to the last known channel
- Restores your volume level

You pressed exactly one button. You have no idea that six internal systems just coordinated. You do not need to. The button is a facade.

The same logic applies to any complex system: a car's ignition, a hotel's "Do Not Disturb" sign, a website's "Buy Now" button. All of them hide complexity behind a single, clean interface.

---

## 3. The Pattern

The Facade pattern provides a **simplified interface** to a complex subsystem. The facade does not replace the subsystem — the subsystem classes still exist and can still be used directly. The facade just provides a convenient shortcut for the most common use cases.

```
  Client
    |
    | calls one method
    v
+------------------+
|     Facade       |
|  watch_movie()   |  <-- simple, high-level interface
|  end_movie()     |
+------------------+
    |    |    |    |    |
    v    v    v    v    v
  Amp  DVD  Proj Screen Lights
  (complex subsystem classes)
```

**What the facade is NOT:**
- It is not a wrapper that prevents access to the subsystem. Advanced users can still call the subsystem directly.
- It is not a God Object. A facade should coordinate, not contain business logic.
- It is not the same as Adapter. An Adapter converts an incompatible interface. A Facade simplifies a complex one.

**Key property:** The client depends only on the Facade, not on the subsystem classes. If you swap out the amplifier brand, only the Facade needs to change — not every caller.

---

## 4. The Code

Open `example.py`. Here is a walkthrough.

**The Subsystems**

Each subsystem class is independent and knows nothing about the others:

```python
class Amplifier:
    def on(self): ...
    def set_input(self, source): ...
    def set_volume(self, level): ...

class DVDPlayer:
    def on(self): ...
    def play(self, movie): ...
```

These are normal classes. They are not modified for the pattern. This is important — the Facade wraps existing code, it does not force you to rewrite subsystems.

**The Facade**

```python
class HomeTheaterFacade:
    def __init__(self, amp, dvd, projector, screen, lights):
        self.amp       = amp
        self.dvd       = dvd
        self.projector = projector
        self.screen    = screen
        self.lights    = lights

    def watch_movie(self, movie):
        self.lights.dim(30)
        self.screen.lower()
        self.projector.on()
        self.amp.on()
        self.amp.set_input("HDMI")
        self.amp.set_volume(50)
        self.dvd.on()
        self.dvd.play(movie)
```

The facade is injected with its subsystems (via the constructor). This makes it testable and flexible — you could swap a real `Lights` object for a mock in tests. The `watch_movie()` method simply orchestrates the subsystems in the right order.

**The Client**

```python
facade = HomeTheaterFacade(amp, dvd, projector, screen, lights)
facade.watch_movie("Inception")
```

The client calls one method and the system handles the rest.

---

## 5. Common Mistakes

**Mistake 1: Turning the facade into a God Object**

Beginners sometimes start adding business logic, data validation, and feature flags into the facade until it becomes a 500-line monster that does everything. A facade should only coordinate — it delegates all real work to the subsystems. If you find yourself writing significant logic inside a facade method, something is wrong.

**Mistake 2: Making the facade the only way to access the subsystem**

The Facade is a convenience layer, not a lock-down. Some use cases require fine-grained control over individual subsystems. Enforce that clients use *only* the facade and you make the system rigid and hard to extend. The subsystems should always remain accessible.

**Mistake 3: Creating a facade too early**

If you only have two or three subsystems and one caller, a facade is probably unnecessary overhead. The pattern earns its keep when the complexity is genuinely high — multiple subsystems, multiple callers, and a stable high-level usage pattern that repeats.

---

## 6. When NOT to Use It

- **When the subsystem is already simple.** Wrapping a two-method class in a facade adds a layer for no benefit.
- **When callers always need fine-grained control.** If every caller customises the sequence differently, a one-size-fits-all facade will not fit anyone well. Leave the subsystems exposed and document them clearly instead.
- **When the interface is not stable.** If the high-level operations keep changing (new step added every sprint), the facade becomes a maintenance burden that changes as often as the code it is supposed to simplify.

---

## 7. The Exercise

Open `exercise.py`.

Your challenge is to build a `ComputerFacade`. A computer's startup sequence involves coordinating three subsystems: a CPU (which freezes, jumps to an address, and executes), Memory (which loads data), and a HardDrive (which reads sectors). Create all three subsystem classes and a `Computer` facade with a `start()` and `shutdown()` method. The test block shows the expected output structure.

---

## 8. Interview Corner

**Q: What is the difference between Facade and Adapter patterns?**

A: Both patterns wrap another object, but they solve different problems. The **Adapter** converts one interface into another so that incompatible classes can work together — it is about interface compatibility. The **Facade** does not convert anything; it simplifies a complex interface for convenience — it is about reducing complexity. An Adapter usually wraps one object; a Facade typically coordinates multiple objects.

**Q: Does using a Facade violate the Dependency Inversion Principle?**

A: Not necessarily. The facade itself should depend on abstractions (interfaces) for its subsystems rather than concrete classes. In practice, many facade implementations do use concrete classes for simplicity, which is an acceptable trade-off when the subsystems are stable. The DIP concern matters most when the subsystems are likely to change — at that point, injecting abstracted subsystem interfaces into the facade is the right approach.

**Q: How does the Facade pattern affect testability?**

A: It improves testability in two ways. First, client code that used to depend on six different subsystem classes now only depends on one — the facade. Unit tests for the client need only mock the facade. Second, if the facade receives its subsystems via constructor injection (as shown in example.py), you can pass mock subsystems into the facade for unit testing, isolating the coordination logic from the real subsystem implementations.
