# Lesson 2: Strategy Pattern

## 1. The Problem

Imagine you're building a checkout system for an online store. You start simple — the store only accepts credit cards, so you write the payment logic directly inside the checkout function:

```python
def checkout(cart, payment_type):
    total = cart.get_total()
    if payment_type == "credit_card":
        # ... credit card logic ...
```

A few weeks later, the business asks you to add PayPal. So you add an `elif`. Then crypto. Then bank transfer. Then gift cards. Before long your function looks like this:

```python
def checkout(cart, payment_type):
    total = cart.get_total()
    if payment_type == "credit_card":
        # 15 lines of credit card logic
    elif payment_type == "paypal":
        # 12 lines of PayPal logic
    elif payment_type == "crypto":
        # 20 lines of crypto logic
    elif payment_type == "bank_transfer":
        # 18 lines of bank transfer logic
    elif payment_type == "gift_card":
        # 10 lines of gift card logic
```

This is painful for several reasons:

- **Hard to read.** One function is doing five different jobs.
- **Risky to change.** Every time you add or fix a payment method, you're editing the same function. You might accidentally break credit cards while fixing PayPal.
- **Hard to test.** You can't test PayPal logic in isolation — it's buried inside a giant function.
- **Violates the Open/Closed Principle.** Every new payment method requires you to *modify* existing code rather than *adding* new code alongside it.

The Strategy pattern solves exactly this problem.

---

## 2. The Analogy

Think about Google Maps when you search for directions. You enter the same starting point and the same destination, but then you choose *how* to get there:

- Fastest route
- Shortest distance
- Avoid highways
- Avoid tolls
- Walking
- Cycling

Each of these is a different **strategy** for navigation. The map app doesn't care which one you pick — it just hands off the work to whichever strategy you selected, and that strategy figures out the best path.

Tomorrow, Google could add a new strategy — "most scenic route" — without touching any of the existing strategies. The rest of the app stays the same.

The Strategy pattern works exactly the same way. You define a family of interchangeable algorithms (strategies), package each one in its own class, and let the caller swap between them at will.

---

## 3. The Pattern

The Strategy pattern has three pieces:

1. **The Strategy Interface** — a contract that all strategies must follow. Every strategy implements the same method(s), so they're interchangeable.
2. **Concrete Strategies** — the actual implementations. Each one is a separate class with its own logic.
3. **The Context** — the object that *uses* a strategy. It doesn't know or care which strategy it has — it just calls the interface method.

```
+----------------+        uses        +-------------------+
|    Context     |-----------------> |  <<interface>>    |
|                |                   |  Strategy         |
| - strategy     |                   |                   |
| + do_work()    |                   | + execute()       |
+----------------+                   +-------------------+
                                              ^
                              implements     / \
                                            /   \
              +--------------------+       /     \       +--------------------+
              | ConcreteStrategyA  |------/       \------| ConcreteStrategyB  |
              |                    |                     |                    |
              | + execute()        |                     | + execute()        |
              +--------------------+                     +--------------------+
```

The key insight: the **Context** only ever talks to the **Strategy interface**. This means you can swap in any concrete strategy without changing the context at all.

---

## 4. The Code

Open `example.py` to follow along.

**The Strategy interface** is `PaymentStrategy` — an abstract base class with a single abstract method `pay(amount)`. Any class that inherits from it *must* implement `pay`. This is the contract.

```python
class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount):
        pass
```

**The concrete strategies** are `CreditCardPayment`, `PayPalPayment`, and `CryptoPayment`. Each one is its own class. Each has its own `__init__` (because each payment method needs different credentials), but they all expose the same `pay(amount)` method. That's the interface they all share.

**The context** is `ShoppingCart`. Notice that `checkout()` doesn't contain a single `if/elif`. It just does:

```python
self._payment_strategy.pay(total)
```

It doesn't know whether that's a credit card or crypto — it doesn't need to. The strategy handles it.

**Swapping strategies at runtime** is as simple as calling `set_payment_strategy()` with a different object. The cart doesn't change. The items don't change. Only the payment behaviour changes.

Adding a new payment method in the future is equally simple: create a new class that inherits from `PaymentStrategy` and implement `pay`. You don't touch `ShoppingCart` at all.

---

## 5. Common Mistakes

**Over-engineering with strategies.** If your checkout will only ever support credit cards and nothing else, a plain function is the right tool. Don't reach for Strategy (or any pattern) unless you have a real reason.

**No clear interface.** The power of Strategy comes from all strategies being interchangeable. If `CreditCardPayment.pay()` takes `(amount, currency)` but `PayPalPayment.pay()` takes `(amount)`, they are not interchangeable — you've broken the pattern. Define the interface first and stick to it.

**Logic leaking into the context.** If you find yourself writing `if isinstance(self._strategy, CryptoPayment): ...` inside the context, something has gone wrong. The whole point is that the context should be ignorant of which strategy it's using. Move that logic into the strategy itself.

---

## 6. When NOT to Use It

**You only have two options and they won't change.** A simple `if/else` is readable, direct, and perfectly fine. The Strategy pattern adds classes and indirection — only pay that cost if you need the flexibility.

```python
# This is fine. No pattern needed.
if user.prefers_dark_mode:
    apply_dark_theme()
else:
    apply_light_theme()
```

**The strategies share almost all their code.** If you find that 90% of each strategy's code is identical and only a small piece differs, the **Template Method** pattern is likely a better fit. Template Method uses inheritance to define a skeleton algorithm and lets subclasses fill in the specific steps — less duplication than separate Strategy classes.

---

## 7. The Exercise

Open `exercise.py`. Your task is to apply the Strategy pattern to sorting algorithms.

You'll implement three strategies:
- `BubbleSortStrategy` — a classic (slow) bubble sort
- `QuickSortStrategy` — a recursive quicksort
- `ReverseSortStrategy` — sort in descending order

And one context class:
- `DataSorter` — holds a strategy and delegates sorting to it

Follow the `TODO` comments step by step. When you're done, the test block at the bottom should run and print three sorted lists. Check your work against `solution.py`.

---

## 8. Interview Corner

**"What is the Strategy pattern?"**

> The Strategy pattern defines a family of algorithms, encapsulates each one in its own class, and makes them interchangeable. A context object holds a reference to a strategy and delegates work to it, without knowing the details of how the strategy works. This lets you swap behaviour at runtime and add new behaviours without modifying existing code.

**"Strategy vs. if/else — when would you use each?"**

> An `if/else` is fine when you have a small, fixed number of conditions that are unlikely to change. Strategy makes sense when you have multiple interchangeable behaviours, when those behaviours are likely to grow or change, or when you want to test each behaviour in isolation. Strategy trades simplicity for flexibility — only make that trade when you need the flexibility.

**"How does Strategy relate to the Open/Closed Principle?"**

> The Open/Closed Principle says software should be open for extension but closed for modification. Strategy embodies this directly: to add a new behaviour, you create a new strategy class (extension) rather than editing the context or existing strategies (modification). The `if/elif` chain violates this principle because every new case requires editing the same block of existing code.
