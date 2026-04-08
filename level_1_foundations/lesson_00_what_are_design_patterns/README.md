# Lesson 0: What Are Design Patterns?

Welcome to the course! Before we write a single line of pattern-related code, let's answer the big question: **what exactly is a design pattern, and why should you care?**

---

## 1. What Are Design Patterns?

A design pattern is a **reusable solution to a commonly occurring problem** in software design.

Notice the word *solution* — not *code*. Patterns are **not** snippets you copy and paste into your project. They are more like blueprints or templates: a proven approach to a type of problem that you then implement in your own way.

The idea didn't start in software. Architect **Christopher Alexander** introduced the concept in the 1970s to describe recurring solutions in building design. Software engineers borrowed the idea, and in **1994**, four authors — Erich Gamma, Richard Helm, Ralph Johnson, and John Vlissides (nicknamed the **"Gang of Four"**) — published *Design Patterns: Elements of Reusable Object-Oriented Software*. That book introduced 23 patterns that are still widely used today.

---

## 2. The Cooking Recipe Analogy

Think of design patterns like **cooking recipes**.

You don't sit down each morning and invent a brand-new method for making scrambled eggs. There's already a well-known approach: crack eggs, whisk them, add heat, stir. The recipe is a proven process.

But you're not locked in. You can add cheese, swap butter for olive oil, or go low-and-slow for creamier results. The *core approach* is fixed; the *details* are yours to adjust.

Design patterns work the same way:
- The **pattern** gives you the proven approach to a problem.
- Your **implementation** is where you make it fit your specific project.

And just like recipes are grouped into categories (appetizers, mains, desserts), design patterns are organized into categories too.

---

## 3. The Three Categories

### Creational Patterns — *How objects are created*
These patterns control the way objects are instantiated. Instead of scattering `new Object()` calls everywhere, creational patterns give you smarter, more flexible ways to build things.

> **Example use case:** "My app should have exactly **one** database connection — not ten."

### Structural Patterns — *How objects are composed and connected*
These patterns deal with how classes and objects fit together to form larger structures. They help you build clean, flexible relationships between components.

> **Example use case:** "I need to make **two incompatible systems** work together without rewriting either one."

### Behavioral Patterns — *How objects communicate and interact*
These patterns focus on the responsibilities and communication between objects. They help you design clear, decoupled interactions.

> **Example use case:** "I need to **notify multiple parts of my app** automatically whenever the data changes."

---

## 4. Why Should You Learn Design Patterns?

- **Common vocabulary** — When a senior dev says "use a Singleton here," everyone on the team instantly knows what that means. Patterns give developers a shared language.
- **Proven solutions** — Smarter people have already solved these problems. Don't reinvent the wheel.
- **Better code** — Pattern-based code tends to be more maintainable, flexible, and easier to read.
- **Job interviews** — Design patterns are a standard topic in technical interviews. Knowing them gives you a real edge.

---

## 5. How This Course Works

This course covers **15 patterns across 5 levels**, ordered from beginner to advanced.

Every lesson follows the same structure:
1. **Problem** — What situation calls for this pattern?
2. **Analogy** — A real-world comparison to make it click
3. **Pattern** — The blueprint explained clearly
4. **Code** — Python implementation, with optional Java examples
5. **Common Mistakes** — What trips people up
6. **When NOT to Use** — Patterns can be overused; we'll keep it honest
7. **Exercise** — Your turn to practice
8. **Interview Corner** — How this pattern shows up in technical interviews

**Levels 1–2** include guided exercises with hints. **Levels 3–4** are open-ended challenges. **Level 5** brings everything together in mini-projects.

---

## 6. Prerequisites

You'll be well-prepared if you have:
- Basic Python knowledge — variables, functions, classes, and inheritance
- Python 3 installed and a code editor ready to go (VS Code works great)
- Curiosity and a willingness to practice — that's the most important one

---

## 7. What's Next?

Up first: **Lesson 1 — The Singleton Pattern**

> *What if you need to guarantee that only **one instance** of something ever exists in your program — no matter how many times you try to create it?*

Let's find out.
