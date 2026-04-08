"""
================================================================================
LESSON 2: THE STRATEGY PATTERN
================================================================================

WHAT IS THE STRATEGY PATTERN?
--------------------------------
The Strategy pattern lets you define a FAMILY of algorithms (or behaviours),
put each one in its own class, and swap them in and out at runtime — without
changing the code that USES them.

REAL-WORLD ANALOGY: Google Maps Routes
----------------------------------------
When you enter a destination in Google Maps, it offers you multiple ROUTES:
  - Driving (fastest by car)
  - Walking (on foot)
  - Cycling (by bike)
  - Public transit (bus/train)

Each route is a different STRATEGY for reaching the same destination.
The maps app doesn't change — you just swap which routing strategy is active.
You can even switch mid-journey: start with "driving", then switch to "transit".

This example uses a SHOPPING CART with swappable PAYMENT STRATEGIES:
  - Credit Card
  - PayPal
  - Crypto

The ShoppingCart (like the Maps app) stays the same. You just swap which
payment strategy it uses.

WHY NOT JUST USE IF/ELIF?
--------------------------
A beginner might solve this with one big method:

    def pay(self, method, amount):
        if method == "credit_card":
            ...
        elif method == "paypal":
            ...
        elif method == "crypto":
            ...

This WORKS but has a serious problem: every time you add a new payment method
(say, Apple Pay), you have to edit the ShoppingCart class and add another elif.
Over time, this class becomes massive and fragile. The Strategy pattern solves
this by making each payment method its own self-contained class. Adding Apple
Pay just means adding a new class — you never touch ShoppingCart.

WHAT YOU WILL LEARN IN THIS FILE:
-----------------------------------
  1. What ABC and @abstractmethod are, and why they're useful
  2. What an "interface" means in Python
  3. Why each strategy lives in its own class
  4. How set_payment_strategy() lets you swap behaviour at runtime
  5. Why checkout() doesn't need to know which payment method is used
  6. What type hints (strategy: PaymentStrategy) communicate to readers
================================================================================
"""

# NOTE FOR BEGINNERS: 'from abc import ABC, abstractmethod' imports two tools
# from Python's built-in 'abc' module. 'abc' stands for "Abstract Base Class".
# We'll explain what these do in detail below.
from abc import ABC, abstractmethod


# =============================================================================
# THE STRATEGY INTERFACE: PaymentStrategy
# =============================================================================
# NOTE FOR BEGINNERS: What is an "abstract class"?
#
# Normally, a class is a blueprint you can use to create objects.
# An ABSTRACT class is a blueprint that says "here are the methods every
# subclass MUST provide" — but it intentionally doesn't provide the full
# implementation itself. You CANNOT create an object directly from an
# abstract class; it's meant to be inherited.
#
# ABC (Abstract Base Class) is the parent class you inherit from to make
# your class abstract. Think of it as a contract or a checklist:
# "Any class that inherits from PaymentStrategy MUST have a pay() method."
#
# WHY IS THIS USEFUL?
# Without ABC, you could create a "strategy" class and forget to add pay(),
# and Python wouldn't complain until you actually tried to call pay() on it —
# potentially crashing your program at a bad moment. With ABC, Python refuses
# to create an object from any subclass that is missing pay(), giving you an
# error immediately when you try to instantiate it. It catches mistakes early.
#
# ANALOGY: Think of ABC as a job application form that says "you MUST fill in
# your work experience section." If you leave it blank, you can't submit the form.
# =============================================================================
class PaymentStrategy(ABC):
    """The Strategy interface — all payment methods must implement this."""

    # -------------------------------------------------------------------------
    # @abstractmethod — THE REQUIRED METHOD DECLARATION
    # -------------------------------------------------------------------------
    # NOTE FOR BEGINNERS: The '@' symbol marks a DECORATOR — a way to add
    # extra behaviour to a function. @abstractmethod is a decorator that
    # marks pay() as "abstract" — meaning:
    #   1. This is a placeholder/promise. The body (pass) does nothing.
    #   2. Any class that inherits from PaymentStrategy MUST override pay()
    #      with a real implementation.
    #   3. If a subclass forgets to implement pay(), Python raises a
    #      TypeError when you try to create an object of that subclass.
    #
    # KEY INSIGHT: This is Python's way of defining an "interface" — a
    # guarantee that any class following this contract will have pay(amount).
    # The ShoppingCart can safely call .pay(total) on ANY strategy object,
    # knowing for certain that the method exists.
    # -------------------------------------------------------------------------
    @abstractmethod
    def pay(self, amount):
        pass


# =============================================================================
# CONCRETE STRATEGY 1: Credit Card Payment
# =============================================================================
# This is a CONCRETE strategy — a real, usable implementation of PaymentStrategy.
# "Concrete" just means "not abstract" — it has actual working code.
#
# By inheriting from PaymentStrategy (writing 'class CreditCardPayment(PaymentStrategy)')
# we are saying: "CreditCardPayment is a type of PaymentStrategy."
# This means it MUST implement pay(). If we forget, Python will tell us immediately.
# =============================================================================
class CreditCardPayment(PaymentStrategy):
    def __init__(self, card_number):
        # Store the full card number when this payment strategy object is created.
        # The card number is specific to THIS strategy object, which is why it
        # lives in __init__ as a regular instance variable (self.card_number).
        self.card_number = card_number

    def pay(self, amount):
        # This is our concrete implementation of the pay() interface.
        # We only show the last 4 digits for security: self.card_number[-4:]
        #
        # NOTE FOR BEGINNERS: [-4:] is Python slice notation.
        # It means "give me the last 4 characters of this string."
        # "1234567890123456"[-4:] → "3456"
        #
        # The :.2f in the f-string formats a number to 2 decimal places.
        # 29.9 becomes "29.90", and 119.98 becomes "119.98".
        print(f"Paid ${amount:.2f} using Credit Card ending in {self.card_number[-4:]}")


# =============================================================================
# CONCRETE STRATEGY 2: PayPal Payment
# =============================================================================
# Another concrete strategy. Same interface (it has pay()), different behaviour.
# The ShoppingCart doesn't care which strategy it has — it just calls pay().
# =============================================================================
class PayPalPayment(PaymentStrategy):
    def __init__(self, email):
        # This strategy needs an email address instead of a card number.
        # Each strategy stores whatever information IT needs.
        self.email = email

    def pay(self, amount):
        # Same method signature as CreditCardPayment.pay() — same interface.
        # Completely different behaviour inside. This is the Strategy pattern:
        # same "slot" (pay), different "plug" (the actual implementation).
        print(f"Paid ${amount:.2f} using PayPal account {self.email}")


# =============================================================================
# CONCRETE STRATEGY 3: Crypto Payment
# =============================================================================
# A third concrete strategy. Notice how each strategy class is small, focused,
# and completely independent of the others. Adding a fourth strategy (e.g.,
# Apple Pay) would just mean adding a new class — zero changes to ShoppingCart.
# =============================================================================
class CryptoPayment(PaymentStrategy):
    def __init__(self, wallet_address):
        # This strategy needs a crypto wallet address.
        self.wallet_address = wallet_address

    def pay(self, amount):
        # We only show the first 8 characters of the wallet address (privacy + brevity).
        # self.wallet_address[:8] means "give me characters 0 through 7" (8 chars total).
        print(f"Paid ${amount:.2f} using Crypto wallet {self.wallet_address[:8]}...")


# =============================================================================
# THE CONTEXT: ShoppingCart
# =============================================================================
# In Strategy pattern terminology, the "Context" is the class that USES
# a strategy. ShoppingCart doesn't know or care HOW payment happens — it
# just knows that at checkout time, it will call strategy.pay(total).
#
# KEY INSIGHT: ShoppingCart is completely unaware of CreditCardPayment,
# PayPalPayment, or CryptoPayment. It only knows about PaymentStrategy
# (the abstract interface). This means:
#   - You can add new payment methods WITHOUT changing ShoppingCart at all.
#   - You can change the payment method at ANY point, even between checkouts.
#   - ShoppingCart is simpler, easier to read, and easier to test.
# =============================================================================
class ShoppingCart:
    """The Context — uses a payment strategy without knowing the details."""

    def __init__(self):
        # items holds the list of products added to the cart.
        # Each item is a dictionary with "name" and "price" keys.
        self.items = []

        # _payment_strategy holds a reference to whichever PaymentStrategy
        # object is currently active. It starts as None (no payment method
        # selected yet). The underscore prefix signals it's "private" —
        # outside code should use set_payment_strategy() instead of
        # setting this directly.
        self._payment_strategy = None

    def add_item(self, name, price):
        # Add a product to the cart as a dictionary.
        # NOTE FOR BEGINNERS: {"name": name, "price": price} creates a
        # dictionary (key-value pairs). We append it to the self.items list.
        self.items.append({"name": name, "price": price})

    def set_payment_strategy(self, strategy: PaymentStrategy):
        # Swap in a new payment strategy. This is the key method that makes
        # Strategy pattern so powerful: you can call this at any time to
        # change HOW checkout will work, without changing the cart itself.
        #
        # NOTE FOR BEGINNERS: 'strategy: PaymentStrategy' is a TYPE HINT.
        # It's a note to human readers (and code editors) saying "this
        # parameter should be an object of type PaymentStrategy."
        # Python does NOT enforce type hints at runtime — they're for
        # documentation and tooling (like autocomplete in your editor).
        #
        # ANALOGY: This is like pressing "Select Route" in Google Maps.
        # You're telling the app which strategy to use next.
        self._payment_strategy = strategy

    def checkout(self):
        # Calculate the total price of all items in the cart.
        # NOTE FOR BEGINNERS: This line uses a "generator expression":
        #   sum(item["price"] for item in self.items)
        # It loops through every item, picks out its "price", and sums them all.
        # It's a compact way of writing a for-loop that adds up values.
        total = sum(item["price"] for item in self.items)

        # Print the names of all items, joined by ", ".
        # NOTE FOR BEGINNERS: "', '.join(...)" takes a sequence of strings
        # and concatenates them with ", " between each one.
        # ["Python Book", "Mechanical Keyboard"] → "Python Book, Mechanical Keyboard"
        print(f"\nItems: {', '.join(item['name'] for item in self.items)}")
        print(f"Total: ${total:.2f}")

        # KEY INSIGHT: This single line is the entire point of the pattern.
        # checkout() has NO idea whether _payment_strategy is a CreditCard,
        # PayPal, or Crypto object. It just calls .pay(total) and trusts that
        # the strategy knows what to do.
        #
        # Because ALL strategies inherit from PaymentStrategy and ALL of them
        # implement pay(), this call is guaranteed to work — no if/elif needed!
        #
        # ANALOGY: Google Maps saying "start navigation" — it doesn't care
        # whether the route is driving, walking, or cycling. It just starts.
        self._payment_strategy.pay(total)


# =============================================================================
# DEMO
# =============================================================================
if __name__ == "__main__":

    # Create the shopping cart (the Context) and add some items.
    cart = ShoppingCart()
    cart.add_item("Python Book", 29.99)
    cart.add_item("Mechanical Keyboard", 89.99)

    # -------------------------------------------------------------------------
    # RUNTIME STRATEGY SWAPPING — the key demonstration
    # -------------------------------------------------------------------------
    # The cart object never changes. We just swap which strategy it uses.
    # This is exactly like changing routes in Google Maps without changing
    # your destination.
    # -------------------------------------------------------------------------

    # Set the strategy to Credit Card, then checkout.
    # The cart calls CreditCardPayment.pay(119.98) internally.
    cart.set_payment_strategy(CreditCardPayment("1234567890123456"))
    cart.checkout()

    # Same cart, same items — but now we switch to PayPal.
    # The cart calls PayPalPayment.pay(119.98) internally.
    # Notice: we didn't change ANYTHING inside ShoppingCart to make this work.
    cart.set_payment_strategy(PayPalPayment("user@email.com"))
    cart.checkout()

    # Switch again, this time to Crypto.
    # The cart calls CryptoPayment.pay(119.98) internally.
    # Adding this third option required ZERO changes to ShoppingCart.
    cart.set_payment_strategy(CryptoPayment("0xABCDEF1234567890"))
    cart.checkout()
