# Lesson 5: Decorator Pattern

## 1. The Problem

You have a `Notifier` class that sends email alerts. The product team asks: can we
also send SMS? Sure — you add `SMSNotifier`. Then: Slack too? You add `SlackNotifier`.
Then: "Some users want email AND SMS." Now you need `EmailSMSNotifier`. Then email AND
Slack. Then all three. Then just SMS and Slack.

The combinations multiply geometrically:

```
EmailNotifier
SMSNotifier
SlackNotifier
EmailSMSNotifier
EmailSlackNotifier
SMSSlackNotifier
EmailSMSSlackNotifier
```

That's 7 classes for 3 channels. Add a fourth channel (push notifications) and you
need 15. A fifth gives you 31. This is called a **class explosion** — and subclassing
is the cause.

The real problem: you're using inheritance to add behaviour, but these behaviours are
independent and combinable. Inheritance creates a rigid tree. What you need is a way
to stack behaviours like building blocks, at runtime, in any combination.

The Decorator Pattern solves this. Instead of subclassing, you wrap objects. Each
wrapper adds one behaviour and delegates the rest to what it's wrapping.

---

## 2. The Analogy

Think about building an ice cream order.

You start with a scoop of vanilla ice cream (the base). You want chocolate sauce — you
add it on top. Now you want sprinkles — add those on top of the chocolate sauce. Now
whipped cream on top of everything.

The vanilla ice cream didn't change. Chocolate sauce is its own thing. Sprinkles are
their own thing. You can skip any topping. You can double up. The base and each topping
have a cost and a description, and the total is just the sum of all layers.

- **Vanilla scoop** = the base component (your `Notifier` or `BaseCoffee`)
- **Chocolate sauce** = a decorator that wraps the base
- **Sprinkles** = another decorator that wraps the previous decorator
- **The final sundae** = a chain of wrapped objects, each adding something

Every layer has the same interface (`describe()`, `cost()`). From the outside, the
wrapped stack looks just like the original object.

---

## 3. The Pattern

The Decorator Pattern attaches additional responsibilities to an object dynamically.
Decorators provide a flexible alternative to subclassing for extending functionality.

```
       <<interface>>
       Component
      ┌──────────────┐
      │  description()│
      │  cost()       │
      └──────────────┘
             ▲
     ┌────────┴──────────┐
     │                   │
 BaseCoffee         Decorator (abstract)
 ┌──────────┐       ┌──────────────────────┐
 │description│      │  _component          │◄─── holds a reference to
 │cost()     │      │  description()       │     another Component
 └──────────┘       │  cost()              │
                    └──────────────────────┘
                             ▲
              ┌──────────────┼──────────────┐
              │              │              │
        MilkDecorator  SugarDecorator  WhipCreamDecorator
        ┌───────────┐  ┌───────────┐   ┌───────────┐
        │description│  │description│   │description│
        │  = super  │  │  = super  │   │  = super  │
        │  + " milk"│  │ + " sugar"│   │ + " whip" │
        │cost()     │  │cost()     │   │cost()     │
        │ = super + │  │ = super + │   │ = super + │
        │   0.30    │  │   0.20    │   │   0.50    │
        └───────────┘  └───────────┘   └───────────┘
```

Key insight: each decorator holds a reference to the component it wraps. When you call
`cost()` on the outermost decorator, it calls `cost()` on the thing it wraps, which
calls `cost()` on the thing IT wraps, and so on down to the base. Like a chain of
responsibility, but for augmenting return values.

---

## 4. The Code

Open `example.py` to follow along.

### The Component Interface

```python
class Coffee(ABC):
    @abstractmethod
    def get_description(self) -> str:
        pass

    @abstractmethod
    def get_cost(self) -> float:
        pass
```

Both the base object and all decorators implement this. The client code can hold a
`Coffee` reference and call `get_description()` / `get_cost()` without knowing how
many decorators are wrapped around it.

### The Base Component

```python
class BaseCoffee(Coffee):
    def get_description(self) -> str:
        return "House Blend Coffee"

    def get_cost(self) -> float:
        return 1.00
```

The plain, undecorated starting point.

### The Abstract Decorator

```python
class CoffeeDecorator(Coffee):
    def __init__(self, coffee: Coffee):
        self._coffee = coffee  # holds a reference to what it wraps

    def get_description(self) -> str:
        return self._coffee.get_description()  # delegate by default

    def get_cost(self) -> float:
        return self._coffee.get_cost()         # delegate by default
```

This is the important structural piece. It implements `Coffee` (so it IS a coffee from
the outside) and holds a `Coffee` (so it HAS a coffee inside). Concrete decorators
extend this and call `super()` plus add their own contribution.

### A Concrete Decorator

```python
class MilkDecorator(CoffeeDecorator):
    def get_description(self) -> str:
        return self._coffee.get_description() + ", Milk"

    def get_cost(self) -> float:
        return self._coffee.get_cost() + 0.30
```

### Stacking Decorators

```python
coffee = BaseCoffee()                    # $1.00 — plain
coffee = MilkDecorator(coffee)           # $1.30 — with milk
coffee = SugarDecorator(coffee)          # $1.50 — with milk and sugar
coffee = WhipCreamDecorator(coffee)      # $2.00 — with milk, sugar, whip

print(coffee.get_description())  # House Blend Coffee, Milk, Sugar, Whip Cream
print(coffee.get_cost())         # 2.00
```

Each line wraps the previous result. The variable `coffee` always holds a `Coffee`
object, no matter how many layers are around it.

---

## 5. Common Mistakes

**Mistake 1: Confusing the Decorator Pattern with Python's @decorator syntax**

Python's `@decorator` syntax (used with functions and classes) is a different concept.
It's a language feature for wrapping functions. The Decorator *design pattern* applies
to objects and is about wrapping instances, not modifying function definitions. They
share the word "decorator" and the general idea of wrapping, but they're not the same
thing. Don't confuse them in an interview.

**Mistake 2: Forgetting to delegate in the abstract decorator**

A common mistake is forgetting to call `self._coffee.get_cost()` and instead starting
from scratch:

```python
# Wrong: ignores what's already been wrapped
class MilkDecorator(CoffeeDecorator):
    def get_cost(self) -> float:
        return 1.00 + 0.30   # hard-codes base price — breaks the chain!

# Right: adds to whatever came before
class MilkDecorator(CoffeeDecorator):
    def get_cost(self) -> float:
        return self._coffee.get_cost() + 0.30
```

The whole point is that each decorator adds to the previous total. Breaking the chain
destroys the pattern.

**Mistake 3: Creating a deep stack for simple, non-combinable behaviour**

If you only ever use behaviours one at a time and never combine them, Decorator is
overkill. Just use simple subclassing. Decorator shines when you need arbitrary
combinations — don't use it when a handful of fixed subclasses would suffice.

---

## 6. When NOT to Use It

**When the number of combinations is actually small and fixed**

If you truly only need EmailNotifier and SMSNotifier and will never combine them or add
more, two subclasses is cleaner and more readable than a decorator hierarchy.

**When the order of decoration matters in a complex way**

Decorators are stacked in a specific order, and changing the order can change the
result. If the semantics of your system depend heavily on decoration order and that
order is hard to reason about, you may end up with bugs that are difficult to trace.

**When you need to remove a specific decorator from the middle of the stack**

Once a decorator is stacked, you can't easily "pluck out" a specific layer without
rebuilding the whole chain. If you need to toggle individual behaviours on and off
at runtime, a strategy-based approach or a component with a list of behaviours may be
more appropriate.

**When all the behaviours actually belong on one class**

Sometimes the right answer is just adding methods to a class. Not everything needs to
be a pattern. If `Notifier` genuinely does email and SMS, consider whether it simply
should have both methods.

---

## 7. The Exercise

Open `exercise.py`. You will build a `TextFormatter` system with three decorators:
`BoldFormatter`, `ItalicFormatter`, and `UnderlineFormatter`.

The file has TODO markers guiding you through:
1. Implement the `PlainText` base component with `render()` returning the raw text
2. Implement the abstract `TextDecorator` that holds a reference to another formatter
3. Implement `BoldFormatter` wrapping text in `**...**`
4. Implement `ItalicFormatter` wrapping text in `_..._`
5. Implement `UnderlineFormatter` wrapping text in `__...__`
6. Stack decorators to combine formatting

Run with `python exercise.py`. Check `solution.py` if you get stuck.

---

## 8. Interview Corner

**Q: What is the Decorator Pattern and when would you use it?**

A: The Decorator Pattern lets you add behaviour to individual objects dynamically,
without affecting other objects of the same class. You'd use it when you need to add
responsibilities to objects in a flexible, combinable way — the classic example being
notification channels (email, SMS, Slack) where any combination should be possible.
It's preferred over subclassing when the number of possible combinations would cause a
class explosion.

**Q: What is the difference between a Decorator and a Proxy?**

A: Both patterns wrap an object and implement the same interface. The difference is
intent. A Proxy controls access to the wrapped object — it might add caching, access
control, or logging, but it doesn't change the behaviour from the client's perspective.
A Decorator adds new behaviour — it genuinely changes or extends what the wrapped
object does. A logging proxy intercepts calls; a logging decorator adds log output
that the caller sees as part of the result.

**Q: Does Python's built-in functools.wraps or @property relate to the Decorator Pattern?**

A: Python's `@property`, `@staticmethod`, `@classmethod`, and `@functools.wraps` are
function decorators at the language level — they wrap functions to modify their
behaviour. They share the wrapping concept with the Decorator design pattern, but
operate on functions/methods rather than objects. The design pattern applies to object
instances at runtime; Python's decorator syntax is applied at class definition time.
In practice, you can implement the Decorator design pattern USING Python's decorator
syntax, but one doesn't require the other.
