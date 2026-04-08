"""
Lesson 7: Command Pattern
=========================
Example: A remote control system that supports undo.

=============================================================
WHAT IS THE COMMAND PATTERN? (Read this first!)
=============================================================

Normally, when you want to make something happen in your code, you just call
a function directly:

    light.turn_on()   # direct call — no pattern needed for simple cases

But what if you want to:
  - Undo the last action?
  - Queue up a list of actions and run them later?
  - Record every action taken so you can replay them?
  - Let one button trigger many actions at once?

For all of these, you need to TURN YOUR ACTIONS INTO OBJECTS.

That is the entire point of the Command Pattern.

Instead of calling light.turn_on() directly, you create a small object
(a "Command") that knows how to call light.turn_on() when asked.
You then hand that object to whoever needs it.

THE RESTAURANT ANALOGY:
-----------------------
Think of a waiter at a restaurant:
  - The CUSTOMER (client) tells the waiter what they want
  - The WAITER (invoker) writes the order on a notepad and passes it to the kitchen
  - The CHEF (receiver) actually cooks the food (does the real work)
  - The ORDER SLIP (command) is the object that bridges the waiter and chef

The waiter doesn't know HOW to cook — and doesn't need to!
The chef doesn't take orders directly from the customer.
The order slip connects them while keeping them apart.

THE ROLES IN THIS CODE:
-----------------------
  Light              -> Receiver  (the chef — does the actual work)
  Command (ABC)      -> The "order slip" template every command must follow
  LightOnCommand,
  LightOffCommand,
  LightDimCommand    -> Concrete Commands (specific order slips)
  MacroCommand       -> A "combo order" that groups multiple commands
  RemoteControl      -> Invoker (the waiter — stores and fires commands)

WHY IS THIS USEFUL?
-------------------
  - The RemoteControl (invoker) never needs to know WHAT a command does
  - You can add new commands without changing the RemoteControl at all
  - Undo becomes easy: every command knows how to reverse itself
  - MacroCommand lets you group commands into one "super command"

Key roles:
  - Light          -> Receiver  (does the real work)
  - Command        -> Abstract interface (execute + undo)
  - LightOnCommand,
    LightOffCommand -> Concrete Commands
  - RemoteControl  -> Invoker   (stores history, fires commands)
"""

# NOTE FOR BEGINNERS: 'from abc import ABC, abstractmethod' gives us tools to
# create "abstract" classes — classes that define a structure but intentionally
# leave some methods empty, forcing subclasses to fill them in.
# ABC stands for "Abstract Base Class".
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Receiver
# The object that knows how to perform the actual work.
# In the restaurant analogy, this is the CHEF.
# It has no knowledge of commands or the invoker — it just does its job.
# ---------------------------------------------------------------------------

class Light:
    # NOTE FOR BEGINNERS: __init__ is the constructor — it runs automatically
    # when you create a new Light object with Light("Living Room").
    def __init__(self, location):
        self.location = location  # e.g. "Living Room" or "Kitchen"
        self.is_on = False        # track current state (needed for undo later)

    def turn_on(self):
        self.is_on = True
        # f-strings let us embed variables directly in a string using {braces}
        print(f"  [{self.location} Light] turned ON  (brightness: 100%)")

    def turn_off(self):
        self.is_on = False
        print(f"  [{self.location} Light] turned OFF")

    def dim(self, level):
        # Dimming also counts as "on" — light is still emitting light
        self.is_on = True
        print(f"  [{self.location} Light] dimmed to {level}%")


# ---------------------------------------------------------------------------
# Command Interface
# Every command must implement execute() and undo().
#
# Think of this as the TEMPLATE for an order slip at the restaurant.
# Every order slip must have: "what to do" (execute) and
#                             "how to cancel it" (undo).
#
# This common interface is what lets the invoker handle ANY command
# without knowing what it actually does — it just calls execute() or undo().
# ---------------------------------------------------------------------------

# NOTE FOR BEGINNERS: '(ABC)' means Command inherits from ABC, making it an
# abstract class. You can't create a Command() directly — it only exists to
# define what methods ALL commands must have.
class Command(ABC):

    # NOTE FOR BEGINNERS: @abstractmethod is a "decorator" — it tags the method
    # below it with special meaning. Here it means: "this method HAS NO BODY
    # here — every subclass MUST provide its own version or Python will raise
    # an error when you try to create an instance of that subclass."
    @abstractmethod
    def execute(self):
        """Perform the action."""

    @abstractmethod
    def undo(self):
        """Reverse the action."""


# ---------------------------------------------------------------------------
# No-Op Command (Null Object pattern)
#
# This is a special "do nothing" command used to fill empty slots.
# Without it, we'd have to write: if command is not None: command.execute()
# everywhere in RemoteControl. By using NoCommand, every slot always has
# a valid command object — we never need to check for None.
#
# This idea of "an object that does nothing instead of being absent" is called
# the Null Object pattern. It's a small but very practical trick.
# ---------------------------------------------------------------------------

class NoCommand(Command):
    # Both methods exist but do nothing (just 'pass')
    def execute(self):
        pass  # 'pass' means "do nothing here"

    def undo(self):
        pass


# ---------------------------------------------------------------------------
# Concrete Commands
# Each command wraps ONE action on ONE receiver.
#
# In the restaurant analogy, each of these is a specific type of order slip:
#   LightOnCommand  = "Please turn on the light"
#   LightOffCommand = "Please turn off the light"
#
# execute() -> do the thing
# undo()    -> reverse the thing
# ---------------------------------------------------------------------------

class LightOnCommand(Command):
    # NOTE FOR BEGINNERS: The command stores a REFERENCE to the receiver (light).
    # It doesn't copy the light — it holds the same light object.
    # This is how the command "knows" which light to control.
    def __init__(self, light):
        self.light = light  # store the receiver

    def execute(self):
        # KEY INSIGHT: The command delegates to the receiver.
        # LightOnCommand doesn't know HOW to turn on a light —
        # it just tells the Light object to do it.
        self.light.turn_on()

    def undo(self):
        # Undo a "turn on" = "turn off". Simple!
        self.light.turn_off()


class LightOffCommand(Command):
    def __init__(self, light):
        self.light = light

    def execute(self):
        self.light.turn_off()

    def undo(self):
        # Undo a "turn off" = "turn on". Also simple!
        self.light.turn_on()


class LightDimCommand(Command):
    """
    Demonstrates how undo() must capture state BEFORE execute() runs.
    We store the previous on/off state so undo can restore it exactly.

    WHY IS THIS TRICKIER THAN ON/OFF?
    ----------------------------------
    Imagine the light is already ON (brightness 100%).
    We dim it to 40%.
    Now we press undo. What should happen?
      - We can't just turn it ON again — we need it back at 100%, not dimmed.
      - We can't turn it OFF — it WAS on before.
    So we have to remember what state it was in BEFORE we dimmed it.
    That's what 'previous_state' is for.
    """
    def __init__(self, light, level):
        self.light = light
        self.level = level           # the brightness percentage to dim to
        self.previous_state = None   # will be captured at execute() time

    def execute(self):
        # KEY INSIGHT: We MUST capture state BEFORE we change anything.
        # If we captured it after, it would already be the new state!
        self.previous_state = self.light.is_on  # save True or False
        self.light.dim(self.level)

    def undo(self):
        # Restore whatever state the light was in before we dimmed it
        if self.previous_state:
            # It was ON before we dimmed it — so restore to ON (full brightness)
            self.light.turn_on()
        else:
            # It was OFF before we dimmed it — so turn it off again
            self.light.turn_off()


# ---------------------------------------------------------------------------
# Macro Command
# A command that contains a LIST of other commands.
#
# KEY INSIGHT: Because MacroCommand itself IS a Command (it inherits from
# Command and implements execute/undo), the invoker treats it EXACTLY like
# any other command. It doesn't know or care that it contains many commands.
#
# This is a real-world example of COMPOSITION — building complex things by
# combining simpler things. Think of it as a "combo order" at the restaurant:
# "Party Mode = turn on ALL lights at once."
# ---------------------------------------------------------------------------

class MacroCommand(Command):
    # NOTE FOR BEGINNERS: 'commands' here is a list of Command objects.
    # For example: MacroCommand([LightOnCommand(light1), LightOnCommand(light2)])
    def __init__(self, commands):
        self.commands = commands   # store the list of commands

    def execute(self):
        # Run each command one by one, in order
        for command in self.commands:
            command.execute()

    def undo(self):
        # KEY INSIGHT: Undo in REVERSE order!
        # If execute() ran A then B then C, then undo should run C-undo,
        # B-undo, A-undo — like peeling back layers in reverse.
        #
        # NOTE FOR BEGINNERS: reversed() is a built-in Python function that
        # returns the items of a list in reverse order without modifying the
        # original list.
        # Example: list([1, 2, 3]) reversed -> 3, 2, 1
        for command in reversed(self.commands):
            command.undo()


# ---------------------------------------------------------------------------
# Invoker
# Stores commands and executes them. Maintains a history stack for undo.
#
# In the restaurant analogy, this is the WAITER.
# The waiter takes orders (commands), passes them to the kitchen (receiver),
# and keeps a notepad (history) of what was ordered.
#
# KEY INSIGHT: The invoker has NO knowledge of Light or any specific action.
# It only knows about the Command interface (execute and undo).
# This is what makes the pattern so flexible — you could wire up ANY commands
# to this remote without changing the RemoteControl class at all.
# ---------------------------------------------------------------------------

class RemoteControl:
    SLOTS = 3  # This remote has 3 slots (0, 1, 2)
               # Each slot gets one ON command and one OFF command

    def __init__(self):
        # Initialize all slots with NoCommand (not None!) so we never crash
        # when pressing a button on an unconfigured slot.
        # NOTE FOR BEGINNERS: [NoCommand()] * 3 creates a list of 3 NoCommand
        # objects: [NoCommand(), NoCommand(), NoCommand()]
        self.on_commands  = [NoCommand()] * self.SLOTS
        self.off_commands = [NoCommand()] * self.SLOTS

        # history is a STACK — we push commands on with append(), and
        # pop them off from the end with pop(). LIFO = Last In, First Out.
        # This is exactly what enables undo: the most recent command is on top.
        self.history = []   # stack of executed commands (newest at the end)

    def set_command(self, slot, on_command, off_command):
        """Assign a command to a slot. Like programming a physical remote."""
        self.on_commands[slot]  = on_command
        self.off_commands[slot] = off_command

    def press_on_button(self, slot):
        print(f"[Remote] ON  button pressed (slot {slot})")
        command = self.on_commands[slot]
        command.execute()
        # KEY INSIGHT: After executing, push to history so we can undo it.
        # The invoker stores the command OBJECT — that same object remembers
        # its own state (like previous_state in LightDimCommand).
        self.history.append(command)

    def press_off_button(self, slot):
        print(f"[Remote] OFF button pressed (slot {slot})")
        command = self.off_commands[slot]
        command.execute()
        self.history.append(command)  # also track OFF presses for undo

    def press_undo(self):
        # Can't undo if nothing has been done yet
        if not self.history:
            print("[Remote] Nothing to undo.")
            return
        print("[Remote] UNDO pressed")
        # pop() removes AND returns the LAST item in the list — the most
        # recent command. This is the stack behaviour.
        command = self.history.pop()
        command.undo()  # tell the command to reverse itself

    def show_history(self):
        """Display all commands still in the history stack."""
        print(f"[Remote] Command history ({len(self.history)} item(s)):")
        # NOTE FOR BEGINNERS: enumerate(iterable, start=1) gives you
        # both the index AND the value as you loop.
        # e.g. enumerate(['a', 'b'], 1) -> (1, 'a'), (2, 'b')
        for i, cmd in enumerate(self.history, 1):
            # __class__.__name__ gives us the class name as a string.
            # e.g. for a LightOnCommand object, it returns "LightOnCommand"
            print(f"  {i}. {cmd.__class__.__name__}")


# ---------------------------------------------------------------------------
# Demo
# Here we wire everything together and watch the pattern in action.
# Notice how clean the client code is — it just creates objects and calls
# simple methods. All the complexity lives inside the command objects.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # NOTE FOR BEGINNERS: 'if __name__ == "__main__":' means "only run this
    # code if this file is run directly (not imported by another file)."
    # It's the standard way to write demo/test code in Python.

    print("=" * 55)
    print("  Command Pattern — Remote Control Demo")
    print("=" * 55)

    # Step 1: Create the RECEIVERS (the objects that do the real work)
    living_room_light = Light("Living Room")
    kitchen_light     = Light("Kitchen")

    # Step 2: Create CONCRETE COMMANDS, wrapping each receiver + action
    # Notice: the commands know WHICH light to control (passed in constructor)
    living_room_on  = LightOnCommand(living_room_light)
    living_room_off = LightOffCommand(living_room_light)
    kitchen_dim     = LightDimCommand(kitchen_light, 40)  # dim to 40%
    kitchen_on      = LightOnCommand(kitchen_light)

    # Step 3: Create the INVOKER and wire commands into slots
    remote = RemoteControl()
    # Slot 0 controls the living room light
    remote.set_command(0, living_room_on,  living_room_off)
    # Slot 1 controls the kitchen light (on/off)
    remote.set_command(1, kitchen_on,      LightOffCommand(kitchen_light))
    # Slot 2 dims the kitchen light
    remote.set_command(2, kitchen_dim,     LightOffCommand(kitchen_light))

    print("\n--- Basic on/off ---")
    remote.press_on_button(0)    # living room ON
    remote.press_on_button(1)    # kitchen ON
    remote.press_off_button(1)   # kitchen OFF

    print("\n--- Undo last action (kitchen off -> back on) ---")
    remote.press_undo()          # reverses the kitchen OFF -> kitchen ON

    print("\n--- Dimming with undo ---")
    remote.press_on_button(0)    # living room on (already on, so no real change)
    remote.press_on_button(2)    # kitchen dim to 40%
    remote.press_undo()          # undo the dim -> kitchen back to previous state

    print("\n--- Macro Command (party mode: all lights on) ---")
    # Create a MacroCommand that groups two commands into ONE
    party_on = MacroCommand([
        LightOnCommand(living_room_light),
        LightOnCommand(kitchen_light),
    ])
    party_off = MacroCommand([
        LightOffCommand(living_room_light),
        LightOffCommand(kitchen_light),
    ])
    # Reassign slot 0 to the macro — the remote doesn't care that it's a macro!
    remote.set_command(0, party_on, party_off)
    remote.press_on_button(0)    # fires BOTH lights on with one button press

    print("\n--- Undo party mode ---")
    # Undoing a MacroCommand undoes ALL its sub-commands in reverse order
    remote.press_undo()

    print("\n--- Command history ---")
    remote.show_history()
