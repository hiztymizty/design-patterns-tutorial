# Design Patterns Course: From Zero to Confident

## Overview

A structured, self-paced design patterns course for a beginner programmer with basic Python knowledge. The course progresses from foundational concepts to intermediate-level patterns, using a difficulty-first ordering (not traditional category-first) with each lesson motivated by a real-world problem.

**Goals:** Job preparation (interviews) and better code quality in real projects.

**Language:** Python (primary), with optional Java examples where instructive.

---

## Per-Lesson Structure

Every lesson follows this 8-part structure:

1. **The Problem** — A real scenario where you'd struggle without the pattern
2. **The Analogy** — A simple real-world metaphor to build intuition
3. **The Pattern** — Explanation of the concept with a diagram
4. **The Code** — Working Python example (with optional Java)
5. **Common Mistakes** — Pitfalls beginners fall into with this pattern
6. **When NOT to Use It** — Over-engineering traps and misapplications
7. **The Exercise** — Guided (Levels 1-2) or challenge-based (Levels 3-5)
8. **Interview Corner** — Common interview questions about this pattern

---

## Level Breakdown

### Level 1: Foundations (3 lessons)

**Goal:** Understand what design patterns are and learn the easiest ones.
**Exercise style:** Guided (step-by-step with TODO comments and hints).

| Lesson | Pattern | Analogy |
|--------|---------|---------|
| 0 | What Are Design Patterns? (intro, no pattern) | Patterns are like cooking recipes |
| 1 | Singleton | Only one president of a country at a time |
| 2 | Strategy | Google Maps route options: fastest, shortest, no tolls |

### Level 2: Core Patterns (4 lessons)

**Goal:** Learn the most commonly used patterns in real codebases.
**Exercise style:** Guided (step-by-step with TODO comments and hints).

| Lesson | Pattern | Analogy |
|--------|---------|---------|
| 3 | Observer | Subscribing to a YouTube channel |
| 4 | Factory Method | A restaurant menu — order "a burger", kitchen decides how |
| 5 | Decorator | Adding toppings to ice cream |
| 6 | Adapter | A power plug adapter when traveling abroad |

### Level 3: Building Blocks (3 lessons)

**Goal:** Patterns that help you structure larger programs.
**Exercise style:** Challenge-based (problem description, you design the solution).

| Lesson | Pattern | Analogy |
|--------|---------|---------|
| 7 | Command | A waiter writing down your order |
| 8 | Template Method | A tax form — same structure, different numbers |
| 9 | Facade | A TV remote — one button, many internal operations |

### Level 4: Composition & Structure (3 lessons)

**Goal:** Patterns for building complex object structures.
**Exercise style:** Challenge-based.

| Lesson | Pattern | Analogy |
|--------|---------|---------|
| 10 | Composite | A file system — files and folders are both "items" |
| 11 | Builder | Ordering a custom pizza step by step |
| 12 | Abstract Factory | An IKEA furniture set — everything matches a style |

### Level 5: Advanced Intermediate (3 lessons)

**Goal:** Patterns that show up in professional codebases and interviews.
**Exercise style:** Mini-project challenges combining multiple patterns.

| Lesson | Pattern | Analogy |
|--------|---------|---------|
| 13 | State | A vending machine — behavior changes with state |
| 14 | Proxy | A security guard checking your badge |
| 15 | Chain of Responsibility | Customer support escalation: agent, supervisor, manager |

---

## Exercise Design

### Levels 1-2: Guided Exercises
- Starter code with `# TODO` comments marking where to fill in
- Hints available if stuck
- Complete reference solution to compare against
- Example: "Implement a Singleton Logger class that writes to a file"

### Levels 3-4: Challenge Exercises
- Problem description only — no starter code
- You decide which pattern to apply and design the solution
- Reference solution with explanation provided afterward
- Example: "Build an undo/redo system for a text editor" (Command pattern)

### Level 5: Mini-Project Challenges
- Combine multiple patterns in a realistic scenario
- Example: "Build a notification system" — Observer + Strategy + Factory
- Reference architecture provided for comparison
- Interview-caliber complexity

---

## Folder Structure

```
DesignPatterns/
  level_1_foundations/
    lesson_00_what_are_design_patterns/
      README.md          # Intro only — no exercise/solution files
    lesson_01_singleton/
      README.md          # Full lesson content (8 sections)
      example.py         # Working example code
      exercise.py        # Exercise starter/challenge
      solution.py        # Reference solution
      example_java/      # Optional Java examples
        Example.java
    lesson_02_strategy/
      README.md
      example.py
      exercise.py
      solution.py
  level_2_core_patterns/
    lesson_03_observer/
      ...
    lesson_04_factory_method/
      ...
    lesson_05_decorator/
      ...
    lesson_06_adapter/
      ...
  level_3_building_blocks/
    lesson_07_command/
      ...
    lesson_08_template_method/
      ...
    lesson_09_facade/
      ...
  level_4_composition_and_structure/
    lesson_10_composite/
      ...
    lesson_11_builder/
      ...
    lesson_12_abstract_factory/
      ...
  level_5_advanced_intermediate/
    lesson_13_state/
      ...
    lesson_14_proxy/
      ...
    lesson_15_chain_of_responsibility/
      ...
```

---

## Key Design Decisions

1. **Difficulty-first ordering** over traditional category-first — prevents early frustration, concepts build naturally
2. **Python primary, Java optional** — learn in a familiar language, get exposure to Java where it adds value (interfaces, abstract classes)
3. **Bite-sized lessons** — one pattern per lesson prevents overwhelm
4. **Problem-motivated** — every lesson starts with "why would you need this?" before "how does it work?"
5. **Progressive exercise difficulty** — guided (L1-2) to challenge (L3-4) to mini-project (L5)
6. **Interview readiness** — each lesson includes an Interview Corner with common questions
7. **Anti-pattern awareness** — Common Mistakes and When NOT to Use sections prevent cargo-cult pattern usage

---

## Verification

To verify the course is working as intended:
1. Each lesson's `example.py` should run without errors: `python example.py`
2. Each `exercise.py` should have clear TODO markers and run (with incomplete output) before the student fills it in
3. Each `solution.py` should produce the expected output when run
4. Java examples (where included) should compile and run: `javac Example.java && java Example`
5. README.md files should render correctly as Markdown
