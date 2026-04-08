# Lesson 3: Observer Pattern

## 1. The Problem

Imagine you're building a weather station application. The station reads the temperature
every few seconds. You have three displays that need to show the current temperature:

- A phone app
- A desktop widget
- A web dashboard

Without a smart design, your weather station code might look like this:

```python
class WeatherStation:
    def set_temperature(self, temp):
        self.temperature = temp
        phone_app.update(temp)       # WeatherStation knows about PhoneApp
        desktop_widget.update(temp)  # WeatherStation knows about DesktopWidget
        web_dashboard.update(temp)   # WeatherStation knows about WebDashboard
```

This is tightly coupled. The weather station has to know about every single display.
When you add a fourth display (say, a smart TV), you have to modify the WeatherStation
class. When you remove a display, you modify WeatherStation again. The station has no
business knowing about displays at all — its job is just to measure temperature.

The Observer Pattern solves this by flipping the relationship: displays register
themselves with the station. The station just says "something changed" — it doesn't
care who's listening.

---

## 2. The Analogy

Think about subscribing to a YouTube channel.

When a creator uploads a new video, every subscriber gets a notification automatically.
The creator does not have a personal list of every subscriber's phone number and send
individual messages. YouTube manages the subscriber list, and when a video is posted,
the platform notifies everyone who opted in.

You (the subscriber) chose to subscribe. You can unsubscribe any time. The creator
(the subject) doesn't change what they do based on who's watching.

That's the Observer Pattern:
- The **YouTube channel** is the Subject (also called Observable or Publisher)
- The **subscribers** are the Observers
- Uploading a video is the **event** that triggers notification
- Getting a notification is the **update** each observer receives

---

## 3. The Pattern

The Observer Pattern defines a one-to-many dependency between objects. When one object
(the Subject) changes state, all its dependents (Observers) are notified and updated
automatically.

```
              SUBJECT (Observable)
         ┌─────────────────────────┐
         │  observers = []         │
         │                         │
         │  subscribe(observer)    │◄──── ObserverA registers itself
         │  unsubscribe(observer)  │
         │  notify_observers()     │────► calls update() on each observer
         │  set_state(new_state)   │
         └─────────────────────────┘
                     │
          notify_observers() calls...
                     │
         ┌───────────┼───────────┐
         ▼           ▼           ▼
    ObserverA    ObserverB    ObserverC
   ┌─────────┐  ┌─────────┐  ┌─────────┐
   │update() │  │update() │  │update() │
   └─────────┘  └─────────┘  └─────────┘
```

Key components:
- **Subject**: holds a list of observers, provides subscribe/unsubscribe, calls notify
- **Observer (interface)**: defines the `update()` method every observer must have
- **Concrete Observers**: actual classes that implement `update()` and react to changes

The Subject knows nothing about what the observers do with the data. It just says
"here's the new value" and moves on.

---

## 4. The Code

Open `example.py` to follow along. Here's the walkthrough:

### The Observer Interface

```python
class Observer(ABC):
    @abstractmethod
    def update(self, news: str) -> None:
        pass
```

Every observer must implement `update()`. This is a contract. The Subject will call
this method, so it must exist on every observer. Using `ABC` and `@abstractmethod`
forces any subclass to implement it — Python will raise an error if they forget.

### The Subject (NewsPublisher)

```python
class NewsPublisher:
    def __init__(self):
        self._subscribers: list = []
        self._latest_news: str = ""

    def subscribe(self, observer: Observer) -> None:
        self._subscribers.append(observer)

    def unsubscribe(self, observer: Observer) -> None:
        self._subscribers.remove(observer)

    def notify_observers(self) -> None:
        for subscriber in self._subscribers:
            subscriber.update(self._latest_news)

    def publish_news(self, news: str) -> None:
        self._latest_news = news
        self.notify_observers()
```

Notice: the publisher holds a `list` of observers. It doesn't know if they're email
subscribers, SMS subscribers, or anything else. It just loops through the list and
calls `update()` on each one.

### Concrete Observers

```python
class EmailSubscriber(Observer):
    def update(self, news: str) -> None:
        print(f"[EMAIL] Sending email: {news}")

class SMSSubscriber(Observer):
    def update(self, news: str) -> None:
        print(f"[SMS] Sending text message: {news}")
```

Each observer decides for itself what to do with the news. The publisher doesn't care.

### Putting It Together

```python
publisher = NewsPublisher()
email_sub = EmailSubscriber("alice@example.com")
sms_sub = SMSSubscriber("+1-555-0100")

publisher.subscribe(email_sub)
publisher.subscribe(sms_sub)
publisher.publish_news("Python 4.0 released!")
# Both email_sub and sms_sub get notified

publisher.unsubscribe(sms_sub)
publisher.publish_news("New tutorial available!")
# Only email_sub gets notified now
```

---

## 5. Common Mistakes

**Mistake 1: Forgetting to unsubscribe (memory leaks)**

If an observer is no longer needed but is never removed from the subject's list, Python
keeps a reference to it and it can never be garbage collected. In long-running programs,
this causes memory to grow over time. Always call `unsubscribe()` when an observer is
done.

```python
# Bad: observer goes out of scope but is still referenced by publisher
temp_display = TemporaryDisplay()
publisher.subscribe(temp_display)
# ... temp_display is "done" but never unsubscribed

# Good:
publisher.unsubscribe(temp_display)
```

**Mistake 2: Modifying the observer list during notification**

If an observer calls `unsubscribe()` inside its own `update()` method, you're modifying
the list while iterating over it. This can skip observers or raise a RuntimeError.

```python
# Dangerous: modifying the list while notify_observers() is looping over it
def update(self, news):
    if "boring" in news:
        publisher.unsubscribe(self)  # modifies list mid-loop!
```

Fix: iterate over a copy of the list in `notify_observers()`:
```python
for subscriber in list(self._subscribers):  # iterate over a copy
    subscriber.update(self._latest_news)
```

**Mistake 3: The observer doing too much work in update()**

The `update()` method is called synchronously — the subject waits for each observer
to finish before calling the next one. If one observer does something slow (network
request, file write), all subsequent observers are delayed. Keep `update()` fast, or
schedule heavy work in a background thread/queue.

---

## 6. When NOT to Use It

**When you have only one or two observers that never change**

If there's genuinely only ever one display and it will never be swapped out, the extra
abstraction of Observer adds complexity without benefit. Just call the method directly.

**When the update order matters and must be guaranteed**

Observer pattern doesn't guarantee the order of notification in most implementations.
If ObserverB *must* receive the update only after ObserverA has fully processed it, you
need a different approach (like a chain of responsibility or explicit sequencing).

**When observers need to communicate back to the subject during update**

If an observer's `update()` needs to call back into the subject and trigger another
`publish_news()`, you can get into infinite loops. Be careful with bidirectional
communication between subjects and observers.

**Simple scripts and one-off programs**

Design patterns add structure. Structure costs lines of code and mental overhead.
For a 50-line script that runs once, use the simple approach.

---

## 7. The Exercise

Open `exercise.py`. You will build a `WeatherStation` (subject) with two observers:
`TemperatureDisplay` and `HistoryLogger`.

The file has TODO markers with hints guiding you through each step:
1. Add the observer list to `WeatherStation.__init__`
2. Implement `subscribe()` and `unsubscribe()` methods
3. Implement `notify_observers()` to loop and call `update()`
4. Implement `set_temperature()` to store the value and notify
5. Implement `update()` on each observer

Run your solution with `python exercise.py`. If the output shows temperature updates
and a log history, you've got it!

Check `solution.py` if you get stuck.

---

## 8. Interview Corner

**Q: What is the Observer Pattern and what problem does it solve?**

A: The Observer Pattern defines a one-to-many relationship where a Subject maintains a
list of Observers and notifies them automatically when its state changes. It solves the
tight coupling problem: without it, the subject would need to know about and directly
call every dependent object. With Observer, the subject only knows about the Observer
interface, and new observers can be added without modifying the subject.

**Q: What's the difference between Observer and Pub/Sub (Publish-Subscribe)?**

A: In the Observer Pattern, observers register directly with the subject — they know
about each other (loosely, through the interface). In Pub/Sub, there's a message broker
or event bus in between. Publishers post messages to a topic; subscribers listen to
topics. Publishers and subscribers never know each other exists. Pub/Sub is more
decoupled but also more complex. Observer is simpler and works well for in-process
communication.

**Q: How does Python's built-in event system relate to Observer?**

A: Python frameworks often implement Observer under different names. Django signals, for
example, are an Observer system: you connect a receiver function to a signal (subscribe),
and when the signal fires (notify), all connected receivers are called. GUI frameworks
like Tkinter use `.bind()` which is the same concept — you register a callback (observer)
for an event (state change). The pattern is everywhere, just with different vocabulary.
