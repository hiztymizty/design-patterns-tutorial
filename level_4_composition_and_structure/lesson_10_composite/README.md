# Lesson 10: The Composite Pattern

## 1. The Problem

Imagine you are building a restaurant menu system. A menu has categories like "Appetizers," "Main Course," and "Desserts." Each category contains individual items — a burger, a salad, a slice of cake. But "Combo Meals" is a category that contains other categories. And "Happy Meal" inside Combo Meals contains both items and a sub-category for drinks.

Now you want to calculate the total price of the whole menu, or just one category, or just one item. How do you write that code without a messy tangle of `if isinstance(thing, Category)` checks everywhere?

The same problem shows up in file systems (files inside folders inside folders), org charts (employees inside teams inside departments), and UI layouts (widgets inside panels inside windows).

The core pain: **you have a tree structure where leaf nodes and branch nodes need to be treated the same way.** Without a pattern, you end up writing two completely different code paths for the same conceptual operation.

---

## 2. The Analogy

Think about a **file system**.

- A **file** is simple. Ask it for its size and it tells you directly: "I am 2 MB."
- A **folder** is a container. Ask it for its size and it adds up the sizes of everything inside — which might include other folders, which do the same thing recursively.

From the outside, you do not care which one you are talking to. You just say "give me your size" and you get a number back. The file and the folder share the same interface even though their internal logic is completely different.

That is the Composite pattern: **treat individual objects and compositions of objects uniformly.**

---

## 3. The Pattern

The Composite pattern involves three roles:

- **Component** — the abstract base class (or interface) that both leaves and composites share
- **Leaf** — a node with no children. Does the real work directly.
- **Composite** — a node that holds children (which can be leaves or other composites). Delegates work to its children.

```
        Component (abstract)
        +-----------+
        | display() |
        | get_price()|
        +-----------+
              |
     +--------+--------+
     |                 |
  Leaf             Composite
  +----------+     +------------------+
  | name     |     | name             |
  | price    |     | children: []     |
  +----------+     +------------------+
  | display()|     | add(component)   |
  | get_price|     | display()        |
  +----------+     | get_price() ---> |
                   |  sum(children)   |
                   +------------------+

  Client code calls display() or get_price()
  on ANY node — it never checks the type.
```

The key insight: the **client only knows about Component**. It never asks "are you a leaf or a composite?" It just calls the method and trusts polymorphism to do the right thing.

---

## 4. The Code

Open `example.py`. Here is what each part does.

**MenuComponent (abstract base):** Defines `display()` and `get_total_price()`. Every item in the menu tree must implement these two methods. Using `ABC` and `@abstractmethod` forces this at the class level — Python will raise an error if a subclass forgets to implement them.

**MenuItem (Leaf):** Stores a name and a price. `display()` prints them with indentation (so nested items look nested). `get_total_price()` returns its own price — nothing to add up, it is the end of the line.

**MenuCategory (Composite):** Stores a name and a list of children. `add()` accepts any `MenuComponent` — it does not care whether you add a `MenuItem` or another `MenuCategory`. `display()` prints itself and then calls `display()` on each child. `get_total_price()` sums up `get_total_price()` on each child. The recursion happens naturally — a child that is itself a `MenuCategory` will recurse further down.

**The demo:** A full restaurant menu is built — categories within categories — and then `display()` and `get_total_price()` are called on the root. Notice that the calling code is the same whether the object is a leaf or a branch.

---

## 5. Common Mistakes

**Mistake 1: Putting `add()` and `remove()` on the Component base class.**

Beginners sometimes think "both leaves and composites are Components, so I will put every method on Component." The problem: a `MenuItem` (leaf) has no children, so `add()` makes no sense on it. If you put it on the base, you have to either raise a `NotImplementedError` or just do nothing — both of which are confusing. Keep `add()` on the Composite only. Client code that needs to build the tree already knows it is dealing with a Composite.

**Mistake 2: Checking types instead of trusting the interface.**

```python
# Wrong — defeats the whole point of the pattern
if isinstance(item, MenuCategory):
    total += item.get_total_price()
else:
    total += item.price
```

If you find yourself writing `isinstance` checks, you are not using the pattern correctly. Trust the interface. Call `get_total_price()` on everything and let polymorphism handle the rest.

**Mistake 3: Forgetting the indentation parameter in `display()`.**

When you build a tree, you want the output to look like a tree. A common beginner mistake is to call `child.display()` inside a composite's `display()` without passing `indent + 2` (or however many spaces you are using). The result is a flat list that does not show the structure. Always pass the depth along so children can indent further.

---

## 6. When NOT to Use It

**When your structure is not actually a tree.** The Composite pattern is built for recursive, hierarchical structures. If your data is a flat list or a simple two-level category/item setup, using Composite adds classes and complexity for zero benefit. A plain list and a loop is the right tool.

**When leaves and composites are fundamentally different.** If you keep needing to check "is this a leaf or a composite?" to do different things, the pattern is fighting you. That is a sign the two types do not actually share the same conceptual interface.

**When performance is critical and trees are very deep.** Recursive traversal on a 10,000-level-deep tree will hit Python's recursion limit and be slow. For extreme depths, an iterative approach with an explicit stack may be better.

---

## 7. The Exercise

Open `exercise.py`.

Your challenge is to build an **organization hierarchy**. A company has employees. Some employees are individual workers (leaves). Some are managers who have subordinates (composites). Both types must support the same three operations: `get_name()`, `get_salary()`, and `display(indent)`.

A manager's `get_salary()` must return their own salary plus the total salary of all their subordinates (recursively).

The test block at the bottom of `exercise.py` shows you exactly what the output should look like. Your code passes when running `python exercise.py` produces that output.

---

## 8. Interview Corner

**Q: What is the Composite pattern in one sentence?**

A: It lets you treat individual objects and groups of objects through the same interface, so client code does not need to distinguish between a single item and a tree of items.

**Q: What is the difference between a Leaf and a Composite in this pattern?**

A: A Leaf is an end node — it has no children and performs operations directly on its own data. A Composite holds a collection of Components (which can themselves be Leafs or Composites) and implements operations by delegating to and aggregating results from its children.

**Q: When would you choose Composite over just using a list of lists?**

A: When you need polymorphic behavior — meaning you want to call the same method on any node in the tree without knowing whether it is a leaf or a branch. A list of lists forces the caller to write recursive traversal logic. Composite buries that recursion inside the objects themselves, so the calling code stays simple and consistent regardless of how deep the tree goes.
