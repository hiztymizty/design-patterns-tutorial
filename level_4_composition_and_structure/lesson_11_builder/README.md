# Lesson 11: The Builder Pattern

## 1. The Problem

You are writing a `User` class. Simple enough at first — just `name` and `email`. Then product requirements grow: some users have a phone number, some have an address, some have a profile picture, some have a bio, some have social links, some are verified, some have notification preferences.

Before long your constructor looks like this:

```python
user = User("John", "john@email.com", None, None, "123 Main St",
            None, None, "avatar.png", None, True, False, "en-US")
```

That is twelve positional arguments. You have no idea what the seventh `None` means without counting backwards. If the order ever changes, every call site breaks. If you use keyword arguments you end up with a function signature that is a wall of text. And unit tests become a nightmare because you have to supply a dozen arguments just to test one feature.

This is the problem the Builder pattern was invented for: **constructing complex objects step by step, with a readable, flexible API.**

---

## 2. The Analogy

Think about ordering a **custom pizza**.

You do not shout your entire order at once: "One pizza, thin crust, tomato sauce, mozzarella, pepperoni, mushrooms, extra cheese, well done, cut into eight slices, no olives!" That is exactly the twelve-argument constructor problem.

Instead, you go step by step:
1. Pick a base (thin or thick crust?)
2. Choose a sauce (tomato, white, pesto?)
3. Add cheese
4. Add toppings, one at a time
5. Set how well done you want it

Each step is independent. You can skip toppings entirely. You can add extra cheese twice. When you are done configuring, you say "build it" and the pizza is made.

The Builder pattern works the same way: each method call configures one aspect of the object, and you call `build()` only at the end to get the finished product.

---

## 3. The Pattern

The Builder pattern involves three key roles:

- **Product** — the complex object being built (e.g., `House`)
- **Builder** — knows how to configure the product step by step; each method returns `self` so calls can be chained
- **Director** (optional) — knows the *recipe* for common configurations; calls builder methods in the right order to produce preset products

```
  Director                Builder               Product
  +------------------+    +------------------+  +--------------+
  | build_simple()   |--->| set_walls(2)     |  | walls: 2     |
  | build_luxury()   |    | set_roof("tile") |  | roof: "tile" |
  +------------------+    | add_garage()     |  | garage: True |
                          | build() -------> |  | pool: False  |
                          +------------------+  +--------------+

  Client can also use Builder directly, skipping the Director,
  for a fully custom configuration.
```

The **method-chaining** style (each setter returns `self`) is what makes the API feel fluent and readable:

```python
house = (HouseBuilder()
    .set_walls(4)
    .set_roof("slate")
    .add_garage()
    .build())
```

---

## 4. The Code

Open `example.py`. Here is what each part does.

**House (Product):** A simple data class. It has several optional attributes — `walls`, `roof`, `floors`, `garage`, `pool`, `garden`. Its `__init__` sets sensible defaults (no garage, no pool, etc.). The `__str__` method produces a readable summary. Crucially, `House` itself has no complex construction logic — it just holds data.

**HouseBuilder (Builder):** This is where all the construction logic lives. It creates an empty `House` internally and exposes methods like `set_walls()`, `set_roof()`, `add_garage()`, `add_pool()`, `add_garden()`. Every method modifies the house and then returns `self`, enabling chaining. The `build()` method returns the fully configured `House` object. Notice that calling `build()` a second time without reconfiguring would return the same object — production builders sometimes reset internal state in `build()` to allow reuse.

**Director (Director):** A convenience class that knows common "recipes." `build_simple_house()` sets up a minimal home. `build_luxury_house()` turns on all the extras. The Director does not construct things itself — it just calls builder methods in a predefined order, then calls `build()`.

**The demo:** Shows three usage modes — using the Director for presets, and using the Builder directly for custom configurations. The output makes it easy to see what each house has.

---

## 5. Common Mistakes

**Mistake 1: Returning the product in each setter instead of `self`.**

```python
# Wrong — breaks chaining
def set_walls(self, count):
    self._house.walls = count
    return self._house   # <-- this returns a House, not a Builder

# Correct — each setter returns the Builder so you can chain
def set_walls(self, count):
    self._house.walls = count
    return self
```

If a setter returns the product instead of the builder, the next chained call goes to the product, which has none of the builder methods. The chain breaks immediately.

**Mistake 2: Calling `build()` before you are done configuring.**

```python
house = builder.set_walls(4).build().add_garage()  # Crashes!
```

`build()` returns the product, not the builder. Any method calls after `build()` go to the product. Call `build()` only when you are completely done.

**Mistake 3: Putting construction logic in the Product class.**

Beginners sometimes add `@classmethod` factory methods directly to the product: `House.build_luxury()`. This defeats the purpose — the product class becomes bloated and you cannot mix-and-match steps. Keep the product dumb (just stores data) and put all construction intelligence in the builder.

---

## 6. When NOT to Use It

**When your object only has a few attributes.** If a class has two or three parameters, a standard constructor or a dataclass is cleaner. Adding a Builder for a three-field object is over-engineering.

**When all attributes are required.** The Builder pattern shines when many attributes are optional. If every attribute is mandatory, a constructor with clear keyword arguments works fine and is simpler.

**When immutability matters and you want to enforce it at construction time.** The Builder accumulates state piece by piece, which means the product is in a half-built state during construction. If you need strict validation that all required fields are present before the object exists, a constructor (with validation logic) or a dedicated factory function is more appropriate.

---

## 7. The Exercise

Open `exercise.py`.

Your challenge is to build a **QueryBuilder** for SQL queries. The builder must support five methods — `select()`, `from_table()`, `where()`, `order_by()`, and `limit()` — and calling `build()` must return the complete SQL string.

The test block shows exact expected output. For example:

```python
QueryBuilder()
    .select("name", "age")
    .from_table("users")
    .where("age > 18")
    .order_by("name")
    .limit(10)
    .build()
# Returns: "SELECT name, age FROM users WHERE age > 18 ORDER BY name LIMIT 10"
```

Your code passes when `python exercise.py` produces output matching the expected block.

---

## 8. Interview Corner

**Q: What problem does the Builder pattern solve?**

A: It solves the "telescoping constructor" problem — constructors with many optional parameters that are hard to read, fragile to change, and painful to test. Builder lets you construct the object one meaningful step at a time, so each line of construction code is self-documenting.

**Q: What is the difference between Builder and Factory patterns?**

A: Factory patterns create an object in a single call and hide which concrete class gets instantiated. Builder constructs a single complex object step by step — the caller controls the configuration sequence. You use Factory when you want to delegate which type to create; you use Builder when you want to delegate how to assemble it.

**Q: What is the Director, and is it required?**

A: The Director is an optional component that knows specific "recipes" — predefined sequences of builder steps that produce commonly needed configurations. It is not required; clients can use the Builder directly for custom configurations. The Director is useful when you want to provide named presets (like "simple house" or "luxury house") without forcing clients to know the steps involved.
