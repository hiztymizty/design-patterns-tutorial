"""
Decorator Pattern - Exercise (Guided)
=======================================
Your task: Build a TextFormatter system.

Base component: PlainText — holds a string and returns it via render()
Decorators:
  - BoldFormatter      — wraps text in **...**
  - ItalicFormatter    — wraps text in _..._
  - UnderlineFormatter — wraps text in __...__  (double underscore)

The decorators should be stackable in any order and any combination.

Work through the TODO sections in order.
Run with:  python exercise.py

Expected output (roughly):
    Plain        : Hello, World!
    Bold         : **Hello, World!**
    Italic       : _Hello, World!_
    Bold+Italic  : _**Hello, World!**_
    All three    : __**_Hello, World!_**__
    ...
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Part 1: TextFormatter Interface (Component)
# ---------------------------------------------------------------------------

class TextFormatter(ABC):
    """
    Abstract component. Both PlainText and all decorators implement this.
    """

    @abstractmethod
    def render(self) -> str:
        """Return the formatted text string."""
        # TODO 1: This is abstract — leave it as-is.
        pass


# ---------------------------------------------------------------------------
# Part 2: PlainText (Base Component)
# ---------------------------------------------------------------------------

class PlainText(TextFormatter):
    """
    The base, undecorated text. Starting point for all formatting.
    """

    def __init__(self, text: str):
        # TODO 2: Store the text as self._text
        # Hint: self._text = text
        pass  # Replace this with your code

    def render(self) -> str:
        # TODO 3: Return self._text
        # Hint: return self._text
        pass  # Replace this with your code


# ---------------------------------------------------------------------------
# Part 3: Abstract Decorator
# ---------------------------------------------------------------------------

class TextDecorator(TextFormatter):
    """
    Abstract decorator. Wraps a TextFormatter and delegates to it.

    Key structure:
      - Implements TextFormatter (IS-A formatter, so it fits anywhere)
      - Holds a TextFormatter reference (HAS-A formatter to delegate to)
    """

    def __init__(self, formatter: TextFormatter):
        # TODO 4: Store the wrapped formatter as self._formatter
        # Hint: self._formatter = formatter
        pass  # Replace this with your code

    def render(self) -> str:
        # TODO 5: By default, just delegate to the wrapped formatter.
        # Concrete decorators will call this via super() then add their
        # own wrapping on top.
        # Hint: return self._formatter.render()
        pass  # Replace this with your code


# ---------------------------------------------------------------------------
# Part 4: Concrete Decorators
# ---------------------------------------------------------------------------

class BoldFormatter(TextDecorator):
    """
    Wraps text in Markdown bold: **text**
    """

    def render(self) -> str:
        # TODO 6: Get the inner text by calling self._formatter.render(),
        # then wrap it in double asterisks.
        # Example: if inner is "Hello", return "**Hello**"
        # Hint: inner = self._formatter.render()
        #       return f"**{inner}**"
        pass  # Replace this with your code


class ItalicFormatter(TextDecorator):
    """
    Wraps text in Markdown italic: _text_
    """

    def render(self) -> str:
        # TODO 7: Get inner text and wrap it in single underscores.
        # Example: if inner is "Hello", return "_Hello_"
        # Hint: return f"_{self._formatter.render()}_"
        pass  # Replace this with your code


class UnderlineFormatter(TextDecorator):
    """
    Wraps text in a double-underscore underline marker: __text__
    """

    def render(self) -> str:
        # TODO 8: Get inner text and wrap it in double underscores.
        # Example: if inner is "Hello", return "__Hello__"
        # Hint: return f"__{self._formatter.render()}__"
        pass  # Replace this with your code


# ---------------------------------------------------------------------------
# Demo — do not modify this block, it tests your implementation
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("TextFormatter - Decorator Pattern Exercise")
    print("=" * 55)

    base_text = "Hello, World!"

    # Single layers
    print("\n--- Single formatters ---")

    plain = PlainText(base_text)
    print(f"  Plain        : {plain.render()}")

    bold = BoldFormatter(PlainText(base_text))
    print(f"  Bold         : {bold.render()}")

    italic = ItalicFormatter(PlainText(base_text))
    print(f"  Italic       : {italic.render()}")

    underline = UnderlineFormatter(PlainText(base_text))
    print(f"  Underline    : {underline.render()}")

    # Stacked layers
    print("\n--- Stacked formatters ---")

    bold_italic = ItalicFormatter(BoldFormatter(PlainText(base_text)))
    print(f"  Bold+Italic  : {bold_italic.render()}")

    all_three = UnderlineFormatter(
        BoldFormatter(
            ItalicFormatter(PlainText(base_text))
        )
    )
    print(f"  All three    : {all_three.render()}")

    # Different order — should produce different output
    reversed_order = ItalicFormatter(
        UnderlineFormatter(
            BoldFormatter(PlainText(base_text))
        )
    )
    print(f"  Bold+Under+Italic: {reversed_order.render()}")

    # Double decorator
    double_bold = BoldFormatter(BoldFormatter(PlainText(base_text)))
    print(f"  Double Bold  : {double_bold.render()}")

    print("\nDone! If render() produces wrapped text in each case,")
    print("your Decorator implementation is working correctly.")
