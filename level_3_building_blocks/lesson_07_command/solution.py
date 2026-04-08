"""
Lesson 7: Command Pattern — Exercise Solution
=============================================
Full undo/redo text editor implementation.

=============================================================
HOW THIS SOLUTION EXTENDS THE PATTERN (Read this first!)
=============================================================

The example.py file showed commands being managed OUTSIDE the receiver
(the RemoteControl/invoker held the history stack).

This solution shows a different, equally valid approach: the RECEIVER
(TextEditor) manages its own undo/redo stacks internally. The editor
exposes a clean public API (type, delete, undo, redo) and hides the
Command machinery inside.

WHY IS THIS APPROACH DIFFERENT?
--------------------------------
In example.py:    remote.press_on_button(0)   <- invoker fires commands
In this file:     editor.type("Hello")         <- receiver fires commands

The editor is smarter — it creates the command, executes it, AND pushes
it to the history stack, all in one step. This is a common real-world
approach when the "receiver" is a complex object (like a text editor)
that should control its own history.

THE TWO STACKS (undo + redo):
------------------------------
Imagine you type A, B, C:
  undo_stack: [A, B, C]    redo_stack: []

Press undo:
  undo_stack: [A, B]       redo_stack: [C]

Press undo again:
  undo_stack: [A]          redo_stack: [C, B]

Press redo:
  undo_stack: [A, B]       redo_stack: [C]

Now type D (new action):
  undo_stack: [A, B, D]    redo_stack: []   <- redo stack WIPED
  (You can't redo into an alternate future — that branch is gone)

KEY INSIGHT: The redo stack is cleared whenever you perform a NEW action.
This matches how every real text editor works (Ctrl+Z / Ctrl+Y in Word, etc.)

SNAPSHOT STRATEGY:
-------------------
Each command takes a "snapshot" (a copy of the text) BEFORE making changes.
To undo, it simply restores that snapshot.
This is simpler and safer than trying to compute the exact inverse operation.
"""

# NOTE FOR BEGINNERS: We need ABC and abstractmethod to define the Command
# interface (the template that TypeCommand and DeleteCommand must follow).
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Command Interface
# The same pattern as example.py: every command MUST have execute() and undo().
# This lets the TextEditor store different command types in the same list
# and call execute()/undo() on them without knowing which type they are.
# ---------------------------------------------------------------------------

class Command(ABC):
    @abstractmethod
    def execute(self):
        """Perform the action."""

    @abstractmethod
    def undo(self):
        """Reverse the action."""


# ---------------------------------------------------------------------------
# Receiver: TextEditor
# Holds the text content and provides low-level mutation methods.
#
# NOTICE THE SPLIT BETWEEN PUBLIC AND PRIVATE METHODS:
# Public methods (type, delete, undo, redo) — these are what you call
# Private methods (_append, _remove_last, _restore) — only commands call these
#
# The underscore prefix (_) is a Python convention meaning "internal use only".
# It's not enforced by Python, but it signals to other developers:
# "don't call these directly from outside the class."
#
# The editor itself does NOT manage history — that is the Command layer's job.
# ---------------------------------------------------------------------------

class TextEditor:
    def __init__(self):
        self._content    = ""   # the actual text being edited
        self._undo_stack = []   # commands that have been executed (can be undone)
        self._redo_stack = []   # commands that have been undone (can be redone)

    # --- Public read-only property ---

    # NOTE FOR BEGINNERS: @property turns a method into a "computed attribute".
    # Instead of calling editor.content(), you just write editor.content
    # (no parentheses). It looks like accessing a variable, but it's actually
    # calling this function behind the scenes.
    # This is useful for protecting _content — callers can READ it but
    # they go through this property, which could add validation if needed.
    @property
    def content(self):
        return self._content

    # --- Public command methods (the clean API) ---

    def type(self, text):
        """Append text and push a TypeCommand onto the undo stack."""
        # Create the command object, passing 'self' (the editor) and the text
        cmd = TypeCommand(self, text)
        cmd.execute()              # execute it immediately
        self._undo_stack.append(cmd)   # remember it for potential undo
        # KEY INSIGHT: Clear the redo stack — a new action means the old
        # "redo future" no longer makes sense (we went a different direction)
        self._redo_stack.clear()

    def delete(self, n):
        """Delete the last n characters and push a DeleteCommand."""
        cmd = DeleteCommand(self, n)
        cmd.execute()
        self._undo_stack.append(cmd)
        self._redo_stack.clear()   # new action wipes the redo future

    def undo(self):
        """Undo the most recent action."""
        if not self._undo_stack:
            print("  [Editor] Nothing to undo.")
            return
        # pop() removes the LAST command (the most recent one)
        cmd = self._undo_stack.pop()
        cmd.undo()                       # reverse the action
        # Move it to the redo stack so it can be re-applied
        self._redo_stack.append(cmd)

    def redo(self):
        """Redo the most recently undone action."""
        if not self._redo_stack:
            print("  [Editor] Nothing to redo.")
            return
        cmd = self._redo_stack.pop()
        cmd.execute()                    # re-apply the action
        # Move it back to the undo stack (it can be undone again)
        self._undo_stack.append(cmd)

    # --- Internal mutation helpers (called by commands only) ---
    # NOTE FOR BEGINNERS: The underscore prefix _ signals "internal use only".
    # These methods are the "low-level" operations — they just change the data
    # without any history tracking. History tracking happens in type()/delete().

    def _append(self, text):
        """Add text to the end of the current content."""
        self._content += text   # += on strings means "concatenate and assign"

    def _remove_last(self, n):
        """Remove the last n characters from the content."""
        # NOTE FOR BEGINNERS: String slicing syntax is string[start:end]
        # ':-n' means "everything except the last n characters"
        # e.g. "Hello"[:-2] == "Hel"
        # The 'if n <= len(self._content)' guard prevents removing more than exists
        self._content = self._content[:-n] if n <= len(self._content) else ""

    def _restore(self, snapshot):
        """Restore content from a snapshot string (used by undo)."""
        # Simply replace current content with the saved snapshot.
        # This is the heart of the snapshot undo strategy.
        self._content = snapshot


# ---------------------------------------------------------------------------
# Concrete Commands
# These are the "order slips" — they each know how to do ONE thing and
# how to undo that ONE thing, by remembering a snapshot of the text.
# ---------------------------------------------------------------------------

class TypeCommand(Command):
    """
    Appends `text` to the editor.
    Undo: restores the snapshot taken before the text was added.

    WHY USE A SNAPSHOT INSTEAD OF JUST REMOVING THE CHARACTERS?
    -----------------------------------------------------------
    We COULD implement undo as: self.editor._remove_last(len(self.text))
    That would work here, but snapshots are safer in general because:
    1. They work even if the content has changed in unexpected ways
    2. They're simpler to reason about ("just restore what it was before")
    3. They handle edge cases automatically (e.g. empty string)
    """
    def __init__(self, editor, text):
        self.editor   = editor   # reference to the TextEditor (receiver)
        self.text     = text     # the text that will be (or was) added
        self.snapshot = None     # will hold the content BEFORE execute() runs

    def execute(self):
        # MUST save snapshot BEFORE changing anything — order matters!
        self.snapshot = self.editor.content   # grab a copy of current text
        self.editor._append(self.text)        # then make the change

    def undo(self):
        # Restore the text to exactly what it was before we typed
        self.editor._restore(self.snapshot)


class DeleteCommand(Command):
    """
    Removes the last `n` characters from the editor.
    Undo: restores the snapshot taken before deletion.

    Same snapshot strategy as TypeCommand — once we delete characters,
    undo just restores the full text from the saved snapshot.
    """
    def __init__(self, editor, n):
        self.editor   = editor   # reference to the TextEditor
        self.n        = n        # number of characters to delete
        self.snapshot = None     # content snapshot taken before deleting

    def execute(self):
        # Save current content before we delete anything
        self.snapshot = self.editor.content
        self.editor._remove_last(self.n)   # perform the deletion

    def undo(self):
        # Restore the text to what it was before the deletion
        self.editor._restore(self.snapshot)


# ---------------------------------------------------------------------------
# Demo (mirrors the exercise test block exactly)
# Watch how undo/redo behave — especially after a new action clears redo.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # NOTE FOR BEGINNERS: This block only runs when you execute this file
    # directly (python solution.py), not when you import it from another file.

    editor = TextEditor()

    print("=== Text Editor Undo/Redo Demo ===\n")

    # --- Type three things one after another ---
    editor.type("Hello")
    print(f"After typing 'Hello'        : '{editor.content}'")
    # Expected: 'Hello'

    editor.type(" World")
    print(f"After typing ' World'       : '{editor.content}'")
    # Expected: 'Hello World'

    editor.type("!!!")
    print(f"After typing '!!!'          : '{editor.content}'")
    # Expected: 'Hello World!!!'
    # undo_stack: [TypeCommand("Hello"), TypeCommand(" World"), TypeCommand("!!!")]
    # redo_stack: []

    # --- Undo twice, going backwards through history ---
    editor.undo()
    print(f"After undo                  : '{editor.content}'")
    # Expected: 'Hello World'
    # undo_stack: [TypeCommand("Hello"), TypeCommand(" World")]
    # redo_stack: [TypeCommand("!!!")]

    editor.undo()
    print(f"After undo                  : '{editor.content}'")
    # Expected: 'Hello'
    # undo_stack: [TypeCommand("Hello")]
    # redo_stack: [TypeCommand("!!!"), TypeCommand(" World")]

    # --- Redo brings back " World" ---
    editor.redo()
    print(f"After redo                  : '{editor.content}'")
    # Expected: 'Hello World'
    # undo_stack: [TypeCommand("Hello"), TypeCommand(" World")]
    # redo_stack: [TypeCommand("!!!")]

    # --- Delete 6 characters (" World") ---
    editor.delete(6)
    print(f"After delete(6)             : '{editor.content}'")
    # Expected: 'Hello'
    # KEY INSIGHT: delete() is a new action — it CLEARS the redo stack!
    # undo_stack: [TypeCommand("Hello"), TypeCommand(" World"), DeleteCommand(6)]
    # redo_stack: []   <- "!!!" redo is now GONE

    # --- Undo the deletion (restores " World") ---
    editor.undo()
    print(f"After undo                  : '{editor.content}'")
    # Expected: 'Hello World'

    # --- Type " Python" (new action will clear redo again) ---
    editor.type(" Python")
    print(f"After typing ' Python'      : '{editor.content}'")
    # Expected: 'Hello World Python'

    # --- Try redo — nothing to redo because we just made a new action ---
    editor.redo()
    print(f"After redo (stack cleared)  : '{editor.content}'")
    # Expected: 'Hello World Python'  (redo stack was empty, nothing happened)

    # --- Two more undos ---
    editor.undo()
    editor.undo()
    print(f"After two undos             : '{editor.content}'")
    # Expected: 'Hello'
    # First undo removes " Python", second undo removes " World"
