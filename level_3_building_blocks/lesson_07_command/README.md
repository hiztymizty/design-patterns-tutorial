# Lesson 7: The Command Pattern

---

## 1. The Problem

You are building a text editor. Users can type text, delete characters, make text bold, and change fonts. Each of these is currently a direct method call on your editor object:

```python
editor.type("Hello")
editor.delete(3)
editor.bold()
```

This works fine — until your manager says: "We need undo and redo."

Suddenly you have a serious problem. When `editor.type("Hello")` runs, the text is added and the moment is gone. There is nothing left to reverse it. You have no record of what happened, no way to replay or roll back anything.

You could add an `undo_type()`, `undo_delete()`, `undo_bold()` method for every action — but now every new feature needs *two* implementations. You also have no way to queue actions, log them, or replay them later. The code becomes a tangled mess.

This is exactly the problem the Command pattern solves.

---

## 2. The Analogy

Think about a waiter at a restaurant.

When you order a meal, you do not walk into the kitchen and start cooking. You tell the waiter what you want. The waiter writes it on an order slip (the **command object**) and hands it to the kitchen (the **receiver**).

Now consider what that slip of paper gives you:
- The kitchen can process orders one at a time, in sequence.
- The manager can review all orders placed tonight (a **history**).
- If the kitchen made a mistake, the waiter can cancel the order (an **undo**).
- The waiter can re-submit the same order if needed (a **redo**).

The key insight: **the request is turned into an object.** Once it is an object, it can be stored, passed around, queued, logged, and reversed.

---

## 3. The Pattern

The Command pattern turns a request into a standalone object that contains all information about the request.

**Participants:**

- **Command** — the abstract interface, always has `execute()` and `undo()`
- **ConcreteCommand** — implements the interface, holds a reference to the receiver
- **Receiver** — the object that actually does the work (e.g., a `Light`)
- **Invoker** — stores and fires commands, manages history (e.g., a `RemoteControl`)
- **Client** — creates command objects and links them to the invoker

```
  Client
    |
    | creates
    v
ConcreteCommand  ----[holds ref to]---->  Receiver
    |                                     (does real work)
    |
    | passed to
    v
  Invoker
  (stores history, calls execute/undo)
```

**Flow:**
```
Client --> creates LightOnCommand(light)
Client --> remote.set_command(light_on_command)
User   --> remote.press_button()
               |
               v
         command.execute()
               |
               v
         light.turn_on()    <-- actual work happens here
```

---

## 4. The Code

Open `example.py`. Here is a walkthrough of each piece.

**The Receiver — `Light`**

```python
class Light:
    def turn_on(self):  ...
    def turn_off(self): ...
```

The `Light` has no idea about commands. It just knows how to turn on and off. This is intentional — the receiver does the real work, but stays completely decoupled from the control logic.

**The Command Interface**

```python
class Command(ABC):
    @abstractmethod
    def execute(self): ...

    @abstractmethod
    def undo(self): ...
```

Every command must implement both `execute()` and `undo()`. This contract is what makes the pattern work — the invoker can call either method without knowing anything about the specific command.

**The Concrete Commands**

```python
class LightOnCommand(Command):
    def __init__(self, light):
        self.light = light

    def execute(self):
        self.light.turn_on()

    def undo(self):
        self.light.turn_off()
```

Notice what `LightOnCommand` does: it holds a reference to the `Light`, and when `execute()` is called, it delegates to `light.turn_on()`. The `undo()` simply does the opposite.

**The Invoker — `RemoteControl`**

```python
class RemoteControl:
    def __init__(self):
        self.history = []

    def press_button(self, command):
        command.execute()
        self.history.append(command)

    def press_undo(self):
        if self.history:
            command = self.history.pop()
            command.undo()
```

The `RemoteControl` stores every executed command in a history list. To undo, it pops the last command and calls `undo()`. Notice that `RemoteControl` never imports `Light` or knows what any command actually does — it just calls `execute()` and `undo()`.

---

## 5. Common Mistakes

**Mistake 1: Putting business logic in the invoker**

Beginners sometimes write the actual action logic inside `RemoteControl` instead of inside the command. The invoker should only call `execute()` — it must never contain `if command == "light_on": light.turn_on()`. That defeats the entire pattern.

**Mistake 2: Forgetting that undo must store state**

If your command changes something that cannot simply be reversed (for example, appending text to a string), the `undo()` method needs to store the previous state *before* `execute()` runs. A common bug is implementing `undo()` without capturing that snapshot first.

**Mistake 3: Making commands too coarse-grained**

New developers often make one giant `EditCommand` that handles all editing actions. This makes undo nearly impossible because you cannot reverse part of the command. Each atomic action should be its own command object.

---

## 6. When NOT to Use It

- **Simple scripts with no undo requirement.** If users never need to undo anything and actions are one-shot, the overhead of command objects is unnecessary complexity.
- **High-frequency operations.** If your system executes thousands of commands per second and stores each one, you will exhaust memory quickly. Consider batching or limiting history size.
- **When a callback function is sufficient.** Sometimes you just need to pass a function around. Python's first-class functions already handle that case well. The Command pattern shines when you need state, undo/redo, queuing, or logging alongside the action.

---

## 7. The Exercise

Open `exercise.py`.

Your challenge is to build an undo/redo system for a simple text editor from scratch. The editor should support typing text, deleting the last N characters, and full undo/redo. The file contains empty class stubs and a test block showing the exact expected behavior. No hints are provided — use what you learned here to design the solution yourself.

---

## 8. Interview Corner

**Q: What problem does the Command pattern solve that a simple function call cannot?**

A: A function call is fire-and-forget — once it runs, there is no record of it. The Command pattern turns the call into an object that can be stored, queued, logged, and reversed. This enables undo/redo, macro recording, transaction logs, and deferred execution. None of these are possible with a bare function call unless you build all that infrastructure yourself, which is essentially re-inventing the pattern.

**Q: How does Command relate to the Open/Closed Principle?**

A: The invoker (e.g., `RemoteControl`) is closed for modification. To add a new action — say, a `FanOnCommand` — you create a new class that implements the `Command` interface. You never touch the invoker. The system is open for extension without modifying existing code. This is the Open/Closed Principle in practice.

**Q: What is a macro command, and how does Command enable it?**

A: A macro command is a command that contains a list of other commands and executes them all in sequence. Because every command shares the same `execute()`/`undo()` interface, a `MacroCommand` can iterate its list and call `execute()` on each one. Undo works the same way in reverse. This composability is a direct benefit of treating commands as objects — you can build complex sequences from simple parts.
