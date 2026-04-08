"""
Decorator Pattern - Solution
==============================
Complete solution for the TextFormatter exercise.

Run with:  python solution.py

===========================================================================
WHAT IS HAPPENING IN THIS FILE? (Big Picture)
===========================================================================

This file applies the Decorator pattern to a text formatting scenario.
Instead of coffee and toppings, we have text and formatting layers.

Real-world analogy: Imagine text in a word processor. You start with
plain text: "Hello, World!" Then you apply Bold. Then Italic. Each
formatting step WRAPS the previous result, producing a richer output.

In Markdown:
  Plain text:         Hello, World!
  Bold:               **Hello, World!**
  Bold + Italic:      _**Hello, World!**_
  Bold + Under + Ital:__**Hello, World!**__   (italics wraps the whole thing)

The Decorator pattern creates this by chaining objects:
  ItalicFormatter( BoldFormatter( PlainText("Hello, World!") ) )
  When render() is called:
    ItalicFormatter.render() calls BoldFormatter.render()
    BoldFormatter.render() calls PlainText.render()
    PlainText.render() returns "Hello, World!"
    BoldFormatter wraps it: "**Hello, World!**"
    ItalicFormatter wraps it: "_**Hello, World!**_"

KEY LEARNING from this file:
  - The ORDER you stack decorators changes the result.
  - You can apply the same decorator multiple times (double bold).
  - New formatters (UpperCase, Code) added with zero changes to existing code.
===========================================================================
"""

# ABC and abstractmethod: for defining abstract interface classes.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# TextFormatter Interface (Component)
# ---------------------------------------------------------------------------

class TextFormatter(ABC):
    """
    Abstract component — implemented by PlainText and all decorators.

    This is the "one interface to rule them all." Both the raw text holder
    (PlainText) AND all the formatting decorators implement this interface.
    That's what lets them be stacked: each decorator IS a TextFormatter AND
    HOLDS a TextFormatter.

    NOTE FOR BEGINNERS: Having a single interface for both the base and
    all decorators is what makes them composable (stackable). If they had
    different interfaces, you couldn't wrap one inside another.
    """

    @abstractmethod
    def render(self) -> str:
        """
        Return the fully formatted text string.
        '-> str' means this method must return a string.
        """
        pass


# ---------------------------------------------------------------------------
# PlainText (Base Component)
# ---------------------------------------------------------------------------

class PlainText(TextFormatter):
    """
    The undecorated base. Holds the raw text and returns it unchanged.

    This is the innermost layer — the starting point of any decorated text.
    Every chain starts here: PlainText("some text").

    Analogy: This is the plain scoop of ice cream before any toppings,
    or the plain espresso before any milk or sugar.
    """

    def __init__(self, text: str):
        # We store the original text string in _text.
        # NOTE FOR BEGINNERS: __init__ runs when you write PlainText("Hello!").
        # 'self._text = text' saves the "Hello!" string on this object.
        self._text = text

    def render(self) -> str:
        # The base case: just return the raw text, unchanged.
        # All other decorators will eventually call down to THIS render().
        return self._text


# ---------------------------------------------------------------------------
# Abstract Decorator
# ---------------------------------------------------------------------------

class TextDecorator(TextFormatter):
    """
    Abstract decorator. Implements TextFormatter and holds a TextFormatter.
    Default render() delegates to the wrapped formatter.
    Concrete decorators override render() to add their wrapping.

    KEY INSIGHT: This class is the structural heart of the pattern.
    It does two things at once:
      1. IS a TextFormatter (class TextDecorator(TextFormatter))
         So it can be used anywhere a TextFormatter is expected.
         A decorated text IS still a TextFormatter.
      2. HAS a TextFormatter (self._formatter = formatter)
         It HOLDS the formatter it wraps, allowing infinite layering.

    Concrete decorators inherit from TextDecorator and get __init__ for
    free (no need to rewrite it). They only need to override render().
    """

    def __init__(self, formatter: TextFormatter):
        # Store the wrapped formatter. This could be a PlainText or
        # another decorator — it doesn't matter, they're all TextFormatters.
        # NOTE FOR BEGINNERS: 'formatter: TextFormatter' is a type hint
        # saying "formatter should be a TextFormatter object."
        self._formatter = formatter

    def render(self) -> str:
        # Default: just pass through to the inner formatter.
        # Concrete subclasses will call this and then add their own wrapping.
        return self._formatter.render()


# ---------------------------------------------------------------------------
# Concrete Decorators
# ---------------------------------------------------------------------------
# Each class below is a concrete decorator. It:
#   1. Inherits __init__ from TextDecorator (no need to rewrite it)
#   2. Overrides render() to add its specific formatting
#   3. Always calls self._formatter.render() to get the inner text first,
#      then wraps it

class BoldFormatter(TextDecorator):
    """
    Wraps text in Markdown bold markers: **text**

    Chain example: BoldFormatter(PlainText("Hi"))
      render() calls self._formatter.render() -> "Hi"
      Then wraps: "**Hi**"
    """

    def render(self) -> str:
        # Step 1: Ask the inner object for its text.
        # 'inner' could be "Hello, World!" (from PlainText) or
        # "_Hello, World!_" (from ItalicFormatter) — we don't care.
        inner = self._formatter.render()
        # Step 2: Wrap our contribution around it.
        # f"**{inner}**" puts ** before and after the inner text.
        return f"**{inner}**"


class ItalicFormatter(TextDecorator):
    """
    Wraps text in Markdown italic markers: _text_

    Note that ORDER MATTERS. Compare:
      ItalicFormatter(BoldFormatter(PlainText("Hi")))  -> _**Hi**_
      BoldFormatter(ItalicFormatter(PlainText("Hi")))  -> **_Hi_**
    The innermost decorator is applied first (closest to PlainText).
    """

    def render(self) -> str:
        inner = self._formatter.render()
        return f"_{inner}_"


class UnderlineFormatter(TextDecorator):
    """Wraps text in double-underscore underline markers: __text__"""

    def render(self) -> str:
        inner = self._formatter.render()
        return f"__{inner}__"


# ---------------------------------------------------------------------------
# Bonus: Additional decorators showing extensibility
# ---------------------------------------------------------------------------

class UpperCaseFormatter(TextDecorator):
    """
    Converts the entire text to upper case.

    KEY INSIGHT: This decorator doesn't add wrapping characters — it
    TRANSFORMS the text instead. The pattern is flexible enough to support
    both "wrapping" and "transforming" decorators. The only requirement is
    that render() returns a string.
    """

    def render(self) -> str:
        # .upper() is a built-in Python string method that returns a new
        # string with all letters converted to upper case.
        # "Hello" -> "HELLO"
        return self._formatter.render().upper()


class CodeFormatter(TextDecorator):
    """
    Wraps text in backticks for inline code: `text`

    Added AFTER all other formatters were written. Zero changes to
    TextDecorator, BoldFormatter, ItalicFormatter, or UnderlineFormatter.
    This is the Open/Closed Principle — we extended the system with a
    new class, not by modifying existing code.
    """

    def render(self) -> str:
        inner = self._formatter.render()
        return f"`{inner}`"


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("TextFormatter - Decorator Pattern Solution")
    print("=" * 60)

    base_text = "Hello, World!"

    # --- Single layer formatters ---
    # Each of these is PlainText wrapped in exactly ONE decorator.
    print("\n--- Single formatters ---")

    # No decorator — just the plain base.
    plain = PlainText(base_text)
    print(f"  Plain        : {plain.render()}")
    # render() -> "Hello, World!"

    # PlainText wrapped in BoldFormatter.
    bold = BoldFormatter(PlainText(base_text))
    print(f"  Bold         : {bold.render()}")
    # render() chain: BoldFormatter -> PlainText
    # PlainText returns "Hello, World!"
    # BoldFormatter wraps it: "**Hello, World!**"

    italic = ItalicFormatter(PlainText(base_text))
    print(f"  Italic       : {italic.render()}")
    # "_Hello, World!_"

    underline = UnderlineFormatter(PlainText(base_text))
    print(f"  Underline    : {underline.render()}")
    # "__Hello, World!__"

    # --- Stacked formatters ---
    # Now we wrap decorators inside other decorators. The innermost runs first.
    print("\n--- Stacked formatters ---")

    # ItalicFormatter wraps BoldFormatter wraps PlainText.
    # Chain (outermost to innermost): Italic -> Bold -> Plain
    # render() resolves innermost first:
    #   PlainText.render()        -> "Hello, World!"
    #   BoldFormatter.render()    -> "**Hello, World!**"
    #   ItalicFormatter.render()  -> "_**Hello, World!**_"
    bold_italic = ItalicFormatter(BoldFormatter(PlainText(base_text)))
    print(f"  Bold+Italic        : {bold_italic.render()}")

    # Three levels deep: Underline wraps Bold wraps Italic wraps Plain.
    # Chain: Under -> Bold -> Italic -> Plain
    # Result: __**_Hello, World!_**__
    all_three = UnderlineFormatter(
        BoldFormatter(
            ItalicFormatter(PlainText(base_text))
        )
    )
    print(f"  Italic+Bold+Under  : {all_three.render()}")

    # Same three formatters but in a different order — different result!
    # Chain: Italic -> Under -> Bold -> Plain
    # Result: _**__Hello, World!__**_  (underline is the innermost of the three)
    reversed_order = ItalicFormatter(
        UnderlineFormatter(
            BoldFormatter(PlainText(base_text))
        )
    )
    print(f"  Bold+Under+Italic  : {reversed_order.render()}")

    # Apply the SAME decorator twice — perfectly valid.
    # Chain: Bold -> Bold -> Plain
    # Result: "****Hello, World!****"
    double_bold = BoldFormatter(BoldFormatter(PlainText(base_text)))
    print(f"  Double Bold        : {double_bold.render()}")

    # --- Bonus decorators ---
    print("\n--- Bonus formatters ---")

    # UpperCaseFormatter transforms rather than wrapping.
    upper = UpperCaseFormatter(PlainText(base_text))
    print(f"  UpperCase          : {upper.render()}")
    # "HELLO, WORLD!"

    code = CodeFormatter(PlainText(base_text))
    print(f"  Code               : {code.render()}")
    # "`Hello, World!`"

    # Chain: Bold wraps UpperCase wraps Plain.
    # PlainText.render() -> "Hello, World!"
    # UpperCaseFormatter.render() -> "HELLO, WORLD!"
    # BoldFormatter.render() -> "**HELLO, WORLD!**"
    upper_bold = BoldFormatter(UpperCaseFormatter(PlainText(base_text)))
    print(f"  UpperCase + Bold   : {upper_bold.render()}")

    # --- Real-world style example ---
    # This shows how you'd use these in a real document formatter.
    print("\n--- A realistic document snippet ---")

    # Title: underlined and bold
    title = UnderlineFormatter(BoldFormatter(PlainText("Chapter 1: Introduction")))

    # Emphasis: just italic
    emphasis = ItalicFormatter(PlainText("very important"))

    # Inline code snippet
    code_snippet = CodeFormatter(PlainText("print('hello')"))

    print(f"  Title    : {title.render()}")
    print(f"  Emphasis : {emphasis.render()}")
    print(f"  Code     : {code_snippet.render()}")

    # --- Show the chain clearly ---
    # This section makes the chaining process explicit for learning purposes.
    print("\n--- How the chain works for BoldFormatter(ItalicFormatter(PlainText)) ---")
    print("  PlainText.render()      -> 'Hello, World!'")
    print("  ItalicFormatter.render()  -> '_Hello, World!_'")
    print("  BoldFormatter.render()    -> '**_Hello, World!_**'")
    result = BoldFormatter(ItalicFormatter(PlainText(base_text)))
    print(f"  Actual result           : {result.render()}")
    # This confirms the description above matches the real output.

    print("\n" + "=" * 60)
    print("Pattern summary:")
    print("  - 3 decorator classes handle ALL possible combinations.")
    print("  - No class explosion (no BoldItalicUnderlineFormatter).")
    print("  - New formatters (UpperCase, Code) added with zero changes.")
    print("  - Decorators stack in any order — order affects output.")
    print("=" * 60)
