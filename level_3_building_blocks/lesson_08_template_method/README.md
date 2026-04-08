# Lesson 8: The Template Method Pattern

---

## 1. The Problem

Imagine you are building a data processing pipeline for a company. You need to handle three file formats: CSV, JSON, and XML. You write your first class, `CSVProcessor`:

```
read file -> parse rows -> validate data -> transform -> save results
```

It works great. Then you write `JSONProcessor` and notice you are copying most of the code. Then `XMLProcessor` and you copy it again. Now you have three classes where 80% of the code is identical, and bugs fixed in one class never make it into the others.

A month later, your team adds logging to the pipeline. You have to update all three classes in exactly the same place. Someone forgets to update `XMLProcessor`. You have a subtle bug in production.

This is the copy-paste inheritance anti-pattern, and the Template Method pattern is the direct solution.

---

## 2. The Analogy

Think about filing your taxes. No matter who you are — employee, freelancer, business owner — the tax form has the same structure:

1. Enter your income
2. List your deductions
3. Calculate what you owe
4. Sign and submit

The **structure** (the template) is fixed by law. Everyone follows the same steps in the same order. But the **content** of each step differs: an employee has W-2 income while a freelancer has 1099 income. Both fill in step 1, but they fill it in differently.

The tax form is the template. You provide the specific numbers.

---

## 3. The Pattern

The Template Method pattern defines the **skeleton of an algorithm** in a base class method and defers certain steps to subclasses. Subclasses can override specific steps without changing the overall algorithm's structure.

**Key rule:** The template method in the base class calls the steps. Subclasses override the steps, never the template itself.

```
  AbstractClass (base)
  +----------------------------+
  | template_method()          |  <-- THE ALGORITHM SKELETON (final, not overridden)
  |   step_one()               |      calls the steps in order
  |   step_two()               |
  |   step_three()             |
  |                            |
  | step_one()    <- abstract  |  <-- subclasses MUST implement these
  | step_two()    <- abstract  |
  | step_three()  <- concrete  |  <-- optional: subclasses MAY override (hook)
  +----------------------------+
           ^              ^
           |              |
   ConcreteA          ConcreteB
   (overrides         (overrides
    step_one,          step_one,
    step_two)          step_two,
                       step_three)
```

Two types of methods in the base class:
- **Abstract steps** — subclasses *must* implement these (different for each type)
- **Hook methods** — concrete methods with a default (subclasses *may* override)

---

## 4. The Code

Open `example.py`. Here is the walkthrough.

**The Base Class — `DataMiner`**

```python
class DataMiner(ABC):
    def mine(self, path):          # <-- template method
        raw      = self.open_file(path)
        data     = self.extract_data(raw)
        parsed   = self.parse_data(data)
        analysis = self.analyze_data(parsed)
        self.send_report(analysis)
```

`mine()` is the template method. It defines the five steps and calls them in order. Notice it is a regular (non-abstract) method — subclasses should not override `mine()` itself.

**Abstract Steps**

```python
    @abstractmethod
    def open_file(self, path): ...

    @abstractmethod
    def extract_data(self, raw): ...

    @abstractmethod
    def parse_data(self, data): ...
```

These are declared abstract because they differ between CSV and PDF files. The base class cannot provide a sensible default.

**Hook Method**

```python
    def send_report(self, analysis):
        print(f"Report: {analysis}")
```

`send_report()` has a default implementation (print to console). Subclasses may override it — for example, `PDFMiner` might send an email instead — but they do not have to.

**Concrete Subclasses**

`PDFMiner` and `CSVMiner` only implement the steps that differ. The algorithm order (`mine()`) is locked in the base class. Subclasses cannot accidentally reorder the steps — they can only vary the content of each step.

---

## 5. Common Mistakes

**Mistake 1: Overriding the template method itself**

The whole point of the pattern is that the template method is the invariant part. If a subclass overrides `mine()`, it breaks the contract. The algorithm structure must be defined once and once only. If you find yourself overriding it, the class hierarchy is wrong.

**Mistake 2: Making every step abstract**

If all steps are abstract, the base class provides no value — it is just an interface. The power of Template Method is that the base class handles the common steps, removing duplication. Steps that are truly identical across all subclasses should have a concrete implementation in the base class.

**Mistake 3: Confusing hooks with abstract methods**

A hook is a concrete method with a default (often a no-op). It gives subclasses an *option* to extend. An abstract method is a *requirement*. Misclassifying these leads to either broken subclasses (forgot to implement an abstract method) or unnecessary overrides (re-implementing something the base class already handles).

---

## 6. When NOT to Use It

- **When you only have one concrete implementation.** Creating an abstract base class for a single subclass is over-engineering. Wait until you actually have duplication before introducing the pattern.
- **When the algorithm steps vary wildly between subclasses.** If every step is different for every subclass, there is nothing to share in the base class. The Strategy pattern is often a better fit here — it composes behaviours instead of inheriting them.
- **When you need runtime flexibility.** Template Method uses inheritance, which is a compile-time (class-design-time) decision. If you need to swap algorithms dynamically at runtime, use the Strategy pattern instead.

---

## 7. The Exercise

Open `exercise.py`.

Your challenge is to build a game initialization system using the Template Method pattern. All games share the same startup sequence: load assets, initialize players, start the game loop, and end the game. You need to create an abstract `GameTemplate` base class and two concrete games (`Chess` and `Soccer`) with different implementations for each step. The file contains empty class stubs and a test block showing the expected structure.

---

## 8. Interview Corner

**Q: What is the difference between Template Method and Strategy pattern?**

A: Both patterns deal with varying algorithms. Template Method uses **inheritance** — the invariant steps live in the base class, and subclasses override specific steps. The algorithm structure is fixed at class-design time. Strategy uses **composition** — the varying algorithm is injected as an object at runtime. Template Method is simpler when the structure is truly fixed; Strategy is more flexible when you need to swap behaviour dynamically or avoid deep inheritance hierarchies.

**Q: What is the Hollywood Principle, and how does Template Method illustrate it?**

A: The Hollywood Principle states: "Don't call us, we'll call you." In Template Method, the base class (the "Hollywood director") controls the flow. It calls the subclass methods (`step_one()`, `step_two()`) at the right moments. The subclass never calls the base class template method — it just waits to be called. This inversion of control prevents circular dependencies and keeps the algorithm structure centralised.

**Q: When would you use a hook method instead of an abstract method in a template?**

A: Use an abstract method when the step **must** be implemented because there is no sensible default — for example, parsing a CSV file versus parsing JSON. Use a hook when the step is **optional** or has a reasonable default. For instance, `send_report()` might default to printing to the console, which works for most cases. Subclasses that need email notifications can override it. Hooks give subclasses the choice to extend without being forced to implement boilerplate.
