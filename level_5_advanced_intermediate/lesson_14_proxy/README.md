# Lesson 14: The Proxy Pattern

## 1. The Problem

You are building an image gallery application. The gallery folder has 500 high-resolution photos. Each photo is several megabytes. If you load all 500 photos when the app opens, the user waits 30 seconds before seeing anything, and you have consumed gigabytes of RAM — most of it for photos the user never scrolls to.

The naive fix is to add loading checks everywhere in your UI code:

```python
def show_image(self, index):
    if not self.images[index].is_loaded:
        self.images[index].load_from_disk()
    self.canvas.draw(self.images[index].data)
```

Now this `is_loaded` check is sprinkled throughout your codebase. Every piece of code that touches an image must remember to check. When you later add caching or permission checks, you add more conditions to every call site. The code becomes fragile and hard to maintain.

The Proxy pattern gives you one clean solution: wrap the real object in a proxy that looks identical to it from the outside, but controls how and when the real object is accessed.

---

## 2. The Analogy

Think of a security guard at the entrance of a corporate building. The guard looks like an ordinary person standing at a desk. When you walk up and say "I need to get to the 5th floor," the guard:

1. Checks your badge (access control).
2. Logs your entry time (logging).
3. Only then lets you through to the actual office (the real object).

The guard does not do your actual job. They control *access* to whoever or whatever is on the inside. If the person you need to see is not yet in the building (lazy initialization), the guard might say "they're not in yet — come back in an hour." From your perspective, you just walked up to a desk and asked for access. You do not know or care about all the mechanics happening.

A proxy works exactly the same: it sits between you and the real object, intercepting requests and deciding what to do with them.

---

## 3. The Pattern

The Proxy pattern provides a surrogate or placeholder for another object to control access to it.

**Three common proxy types:**
- **Virtual Proxy** — delays creation of an expensive object until it is actually needed (lazy loading).
- **Protection Proxy** — checks permissions before forwarding the request.
- **Caching Proxy** — stores results of expensive operations and returns cached results on repeat calls.

```
   Client Code
       |
       | (calls display())
       v
  +--------------+          +--------------+
  |  ProxyImage  |--------> |  RealImage   |
  |--------------|  creates | -------------|
  | - _real: Img | on first | - filename   |
  | - _loaded    |  access  | + load()     |
  | + display()  |          | + display()  |
  +--------------+          +--------------+
       ^
       |
  Both implement the same
  Image interface (ABC)
```

**Key structural rule:** The proxy and the real object implement the **same interface**. The client cannot tell whether it is talking to a proxy or the real thing. This is what makes swapping them transparent.

---

## 4. The Code

Open `example.py` to follow along.

**Step 1 — The Image interface** defines `display()` as an abstract method. Both `RealImage` and every proxy must implement it.

**Step 2 — RealImage** simulates an expensive disk load in its `__init__`. The filename is stored and the data is loaded immediately upon construction. In real systems this might take seconds.

**Step 3 — VirtualProxyImage** stores only the filename. The `_real_image` attribute starts as `None`. The first time `display()` is called, it constructs the `RealImage` (triggering the expensive load), then calls its `display()`. On subsequent calls, it reuses the already-loaded real image. This is lazy initialization.

**Step 4 — ProtectionProxy** wraps any `Image` object. Before calling `display()`, it checks a `user_role` against an allowed-roles list. If the role is not permitted, it prints an access-denied message without ever touching the real image.

**Step 5 — The demo** creates a gallery of 5 proxy images, shows the load happening only when `display()` is called for the first time, and then shows the `ProtectionProxy` blocking an unauthorized user while allowing an authorized one through.

Notice that all client code calls `image.display()` — it never knows whether it is talking to a proxy or a real image.

---

## 5. Common Mistakes

**Mistake 1 — Forgetting to implement the full interface on the proxy.**
If `RealImage` has four methods and your proxy only implements two, client code that calls the other two methods bypasses all your proxy logic. Always implement the entire interface on your proxy.

**Mistake 2 — Making the proxy do too much.**
A proxy should only handle one concern: access control, or caching, or logging. When you put all three in one class you end up with a class that is hard to test and hard to understand. Use separate proxies and chain them together (as the exercise demonstrates).

**Mistake 3 — Creating the real object in the proxy's `__init__`.**
This defeats the entire purpose of a virtual proxy. If you write `self._real = RealImage(filename)` inside `ProxyImage.__init__`, the expensive load happens at construction time — you have gained nothing. The real object must be created lazily, inside the method that first needs it.

---

## 6. When NOT to Use It

**When the object is cheap to create.** If `RealImage` loads in microseconds, a lazy-loading proxy adds indirection with zero benefit. Only proxy objects whose construction or access is genuinely expensive or restricted.

**When you only have one client.** If there is exactly one place in the codebase that touches this object, putting the check directly there is simpler than building a proxy class. Proxy shines when many call sites need the same cross-cutting concern applied uniformly.

**When you control the real object's source code.** If you can modify the real object, consider whether the feature (caching, access control) should just live inside it. Proxy is most useful when you cannot or should not modify the real class — for example, it is a third-party library or a legacy component.

---

## 7. The Exercise

Open `exercise.py` for your mini-project challenge.

You will build a **CachedWebService proxy chain**. The `RealWebService.fetch(url)` simulates a slow network call. You will build a `CachingProxy` that stores responses with a configurable TTL (time-to-live), and an `AccessControlProxy` that checks whether the user has permission to access certain URL patterns. The proxies are chained: `AccessControlProxy → CachingProxy → RealWebService`. This combines the Proxy pattern with Chain of Responsibility concepts and gives you hands-on experience with cache invalidation logic.

---

## 8. Interview Corner

**Q1: What is the difference between Proxy, Decorator, and Adapter?**

A: All three wrap another object, but their intent differs. A **Decorator** adds new behavior to an object without changing its interface — both the decorator and the original have the same interface, and you stack decorators to compose features. A **Proxy** controls access to an object — it has the same interface but its purpose is gating, not adding behavior. An **Adapter** converts one interface to a different one — the adapter's interface is different from the adaptee's. A memory trick: Decorator adds, Proxy controls, Adapter converts.

**Q2: How does a virtual proxy handle thread safety?**

A: In a single-threaded program, checking `if self._real is None` before creating the real object is fine. In a multi-threaded program, two threads might both see `None` and both try to construct the real object simultaneously, potentially loading it twice or corrupting state. The solution is a lock: `with self._lock: if self._real is None: self._real = RealObject()`. This double-checked locking pattern is the standard approach.

**Q3: What is a remote proxy and where do you see it in real systems?**

A: A remote proxy represents an object that lives in a different process or on a different machine. When you call a method on it, it serializes the arguments, sends them over the network, and deserializes the response. The client code looks like it is calling a local method. You see this in Python with `xmlrpc`, in Java with RMI, and in modern systems with gRPC stubs. Every gRPC-generated client stub is essentially a remote proxy.
