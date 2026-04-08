"""
CHALLENGE: Undo/Redo Text Editor
=================================
Build an undo/redo system for a simple text editor.

The editor holds a single string of text. It must support three operations:
  - Typing text (appending a string to the current content)
  - Deleting the last N characters from the current content
  - Undoing the most recent operation
  - Redoing an operation that was undone

Rules:
  - Every operation that changes the text must be undoable and redoable.
  - Performing a new operation after an undo must clear the redo stack.
  - The editor's current content should be readable at any time.

Expected behaviour (matches the test block at the bottom of this file):
  - After typing "Hello" then " World", content is "Hello World".
  - After undo, content is "Hello".
  - After redo, content is "Hello World".
  - After deleting 6 characters, content is "Hello".
  - After two undos, content is "Hello World" then "Hello World" ->
    actually trace through the test block yourself to verify.

No hints. No TODOs. Design the classes from scratch.
"""

from abc import ABC, abstractmethod


class TextEditor:
    pass


class Command(ABC):
    pass


class TypeCommand(Command):
    pass


class DeleteCommand(Command):
    pass


# ---------------------------------------------------------------------------
# Test block — do not modify
# Your implementation must produce the output shown in the comments.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    editor = TextEditor()

    print("=== Text Editor Undo/Redo Demo ===\n")

    editor.type("Hello")
    print(f"After typing 'Hello'        : '{editor.content}'")
    # Expected: 'Hello'

    editor.type(" World")
    print(f"After typing ' World'       : '{editor.content}'")
    # Expected: 'Hello World'

    editor.type("!!!")
    print(f"After typing '!!!'          : '{editor.content}'")
    # Expected: 'Hello World!!!'

    editor.undo()
    print(f"After undo                  : '{editor.content}'")
    # Expected: 'Hello World'

    editor.undo()
    print(f"After undo                  : '{editor.content}'")
    # Expected: 'Hello'

    editor.redo()
    print(f"After redo                  : '{editor.content}'")
    # Expected: 'Hello World'

    editor.delete(6)
    print(f"After delete(6)             : '{editor.content}'")
    # Expected: 'Hello'

    editor.undo()
    print(f"After undo                  : '{editor.content}'")
    # Expected: 'Hello World'

    editor.type(" Python")
    print(f"After typing ' Python'      : '{editor.content}'")
    # Expected: 'Hello World Python'

    # Redo stack should now be cleared by the new type operation
    editor.redo()
    print(f"After redo (stack cleared)  : '{editor.content}'")
    # Expected: 'Hello World Python'  (no change — redo stack was empty)

    editor.undo()
    editor.undo()
    print(f"After two undos             : '{editor.content}'")
    # Expected: 'Hello'
