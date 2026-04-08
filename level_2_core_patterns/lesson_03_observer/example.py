"""
Observer Pattern - Example
==========================
A NewsPublisher (subject) that notifies EmailSubscriber and SMSSubscriber
(observers) whenever new news is published.

Run this file directly:  python example.py

===========================================================================
WHAT IS THE OBSERVER PATTERN? (Read this first!)
===========================================================================

Imagine you subscribe to a YouTube channel. When the creator uploads a
new video, YouTube automatically notifies YOU (and every other subscriber).
You don't have to keep checking the channel — the channel reaches out to
you when something happens.

That is EXACTLY what the Observer pattern does in code:

  - The SUBJECT  = the YouTube channel (NewsPublisher here)
                   It holds a list of subscribers and broadcasts to them.

  - The OBSERVER = a subscriber (EmailSubscriber, SMSSubscriber, etc.)
                   It has an update() method that the subject calls.

  - SUBSCRIBING  = calling publisher.subscribe(you)
                   You get added to the list.

  - UNSUBSCRIBING = calling publisher.unsubscribe(you)
                   You get removed from the list.

  - NOTIFICATION = publisher calls update() on every observer in the list.
                   Each observer does whatever IT wants with the news.

WHY IS THIS USEFUL?
-------------------
Without this pattern you would write something like:

    def publish_news(news):
        send_email(alice, news)
        send_sms(bob, news)
        send_push(carol, news)   # had to edit this function to add carol!

Every time you want a new kind of notification, you edit publish_news().
That is fragile — it is easy to break something already working.

With the Observer pattern, publish_news() NEVER changes. You just create
a new observer class and subscribe it. The publisher doesn't even need to
know the new observer exists. This is called the Open/Closed Principle:
  "Open for extension, closed for modification."

THE YOUTUBE ANALOGY IN CODE:
  publisher.subscribe(alice_email)   -> Alice clicks "Subscribe"
  publisher.publish_news("Big story") -> Channel uploads a video -> everyone gets notified
  publisher.unsubscribe(bob_sms)     -> Bob clicks "Unsubscribe"
===========================================================================
"""

# We import two things from Python's 'abc' module.
# 'abc' stands for Abstract Base Class.
# NOTE FOR BEGINNERS: An abstract class is a class you are NOT supposed to
# create objects from directly. It is a TEMPLATE that other classes must follow.
# Think of it as a job description — it says "any class that calls itself an
# Observer MUST have an update() method." Python enforces this for you.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Step 1: Define the Observer interface (the "subscriber contract")
# ---------------------------------------------------------------------------

# NOTE FOR BEGINNERS: When you write 'class Observer(ABC):', you are saying
# "Observer is an abstract class." The '(ABC)' part means Observer inherits
# from ABC, which gives it the ability to have abstract methods.
class Observer(ABC):
    """
    Every observer must implement update().
    The subject calls this method when something changes.

    Think of this as the agreement every subscriber must sign:
    "I promise I have an update() method you can call."

    Because Observer inherits from ABC, Python will REFUSE to let you
    create an object from any class that forgets to implement update().
    This prevents bugs where a subscriber silently receives nothing.
    """

    # NOTE FOR BEGINNERS: The @abstractmethod decorator (the line starting
    # with @) marks this method as "required". Any class that inherits from
    # Observer MUST override update() with its own version, or Python will
    # raise a TypeError when you try to create an object from that class.
    # A decorator in Python is a function that modifies another function/method.
    @abstractmethod
    def update(self, news: str) -> None:
        """
        Receive a notification from the subject.

        'news: str' is a type hint — it tells us (and our editor) that
        the 'news' argument should be a string. Python doesn't enforce
        type hints at runtime, but they make code much easier to read.

        '-> None' means this method doesn't return anything.
        """
        # 'pass' is a placeholder. Since this is abstract, we never actually
        # run this body — subclasses replace it entirely.
        pass


# ---------------------------------------------------------------------------
# Step 2: Define the Subject (NewsPublisher)
# ---------------------------------------------------------------------------

# NOTE FOR BEGINNERS: NewsPublisher does NOT inherit from ABC. It is a
# regular, concrete class — you CAN create objects from it. It is the
# "channel" that manages the subscriber list and sends out news.
class NewsPublisher:
    """
    The Subject. Maintains a list of observers and notifies them
    when new news is published.

    Analogy: This is the YouTube channel. It keeps track of who subscribed
    and pushes notifications when new content arrives.
    """

    # NOTE FOR BEGINNERS: __init__ is the constructor — it runs automatically
    # when you write NewsPublisher(). The 'self' parameter always refers to
    # the specific object being created. Think of 'self' as "this object."
    def __init__(self):
        # We use an underscore prefix (_subscribers) to signal that this list
        # is "private" — code outside this class should not access it directly.
        # Instead, outsiders should use subscribe() and unsubscribe() below.
        # This is called ENCAPSULATION: hiding internal details behind a clean
        # public interface.

        # 'list' with no arguments creates an empty list [].
        # The ': list' part is another type hint.
        self._subscribers: list = []

        # We also store the most recent news so observers who join late
        # could (in theory) be given the last known state.
        self._latest_news: str = ""

    def subscribe(self, observer: Observer) -> None:
        """
        Add an observer to the notification list.
        Like clicking the Subscribe button on YouTube.
        """
        # We check 'if observer not in self._subscribers' to prevent the same
        # observer from being added twice. Python's 'in' operator checks if an
        # item exists in the list by comparing with == for each element.
        if observer not in self._subscribers:
            self._subscribers.append(observer)
            # f-strings (f"...") let you embed expressions inside {} directly
            # inside a string. len(self._subscribers) counts items in the list.
            print(f"[Publisher] New subscriber added. "
                  f"Total subscribers: {len(self._subscribers)}")

    def unsubscribe(self, observer: Observer) -> None:
        """
        Remove an observer from the notification list.
        Like clicking Unsubscribe — no more notifications.
        """
        if observer in self._subscribers:
            # .remove() finds the first matching item and deletes it from the list.
            self._subscribers.remove(observer)
            print(f"[Publisher] Subscriber removed. "
                  f"Total subscribers: {len(self._subscribers)}")

    def notify_observers(self) -> None:
        """
        Call update() on every registered observer.

        KEY INSIGHT: This method loops over the subscriber list and calls
        update() on each one. The publisher has NO IDEA whether it is
        calling an EmailSubscriber, an SMSSubscriber, or a PushNotification
        subscriber — it just knows they all have an update() method (because
        they all implemented the Observer interface). This is called
        POLYMORPHISM: treating different objects the same way through a
        shared interface.

        WHY list(self._subscribers)?
        We iterate over a COPY of the list (list(...)) rather than the
        original. This is a safety measure. Imagine an observer that calls
        publisher.unsubscribe(itself) inside its own update() method.
        If we iterated over the original list while it was being modified,
        Python would raise a RuntimeError ("list changed size during iteration").
        By iterating over a snapshot copy, we avoid this bug entirely.
        """
        # list(self._subscribers) creates a NEW list with the same items.
        # We loop over this copy, not the real list, so modifications to
        # self._subscribers mid-loop won't cause errors.
        for subscriber in list(self._subscribers):
            # KEY INSIGHT: We call update() on each subscriber.
            # Because every subscriber implements the Observer interface,
            # we know for certain that update() exists on all of them.
            # The publisher never needs to know what TYPE of observer it is.
            subscriber.update(self._latest_news)

    def publish_news(self, news: str) -> None:
        """
        Store the new news item and notify all observers.
        This is the method that triggers the whole chain.

        Analogy: The YouTuber hits "Upload". This saves the video title
        (news) and then YouTube sends push notifications to all subscribers.
        """
        print(f"\n[Publisher] Breaking news: '{news}'")
        # Save the news as the latest state
        self._latest_news = news
        # Now tell every subscriber about it
        self.notify_observers()


# ---------------------------------------------------------------------------
# Step 3: Define Concrete Observers
# ---------------------------------------------------------------------------
# Each class below is a CONCRETE observer — it provides a real, working
# implementation of update(). Each one "signs the contract" that Observer
# demands (the update() method), but each does something different with it.

class EmailSubscriber(Observer):
    """
    An observer that simulates sending an email notification.

    This is like a person whose YouTube notification goes to their email inbox.
    """

    # NOTE FOR BEGINNERS: This __init__ takes an email_address argument.
    # When you write EmailSubscriber("alice@example.com"), Python calls
    # __init__(self, "alice@example.com") and stores it as self.email_address.
    def __init__(self, email_address: str):
        self.email_address = email_address

    # This overrides the abstract update() from Observer.
    # Python sees the method has the same name and replaces the abstract one.
    def update(self, news: str) -> None:
        # When the publisher calls subscriber.update(news), execution comes
        # here for EmailSubscriber objects. It prints an email-style message.
        print(f"  [EMAIL -> {self.email_address}] "
              f"Subject: News Alert | Body: {news}")


class SMSSubscriber(Observer):
    """
    An observer that simulates sending an SMS notification.

    Same idea as EmailSubscriber but it "sends a text" instead.
    """

    def __init__(self, phone_number: str):
        self.phone_number = phone_number

    def update(self, news: str) -> None:
        print(f"  [SMS -> {self.phone_number}] Text: {news}")


class PushNotificationSubscriber(Observer):
    """
    A third observer type — added WITHOUT changing NewsPublisher at all.

    KEY INSIGHT — Open/Closed Principle:
    We added an entirely new kind of notification (push notifications)
    without touching a single line of NewsPublisher. We just wrote a new
    class that implements Observer and subscribed it. NewsPublisher is
    "closed for modification" (we never edited it) but "open for extension"
    (we can always add new observer types). This is a hallmark of good design.
    """

    def __init__(self, device_id: str):
        self.device_id = device_id

    def update(self, news: str) -> None:
        print(f"  [PUSH -> device:{self.device_id}] Notification: {news}")


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

# NOTE FOR BEGINNERS: 'if __name__ == "__main__":' is a Python idiom that
# means "only run the code below when this file is executed directly."
# If another file imports this file, the demo code will NOT run automatically.
# It's a way to keep demo/test code separate from reusable library code.
if __name__ == "__main__":
    print("=" * 60)
    print("Observer Pattern Demo: News Publisher")
    print("=" * 60)

    # Create the subject (the "channel")
    publisher = NewsPublisher()

    # Create three observers (the "subscribers")
    # Each object is a concrete Observer — they all have update() defined.
    alice_email = EmailSubscriber("alice@example.com")
    bob_sms = SMSSubscriber("+1-555-0100")
    carol_push = PushNotificationSubscriber("device-abc-123")

    # --- Scene 1: Two subscribers ---
    # At this point, publisher._subscribers = []  (empty list)
    print("\n--- Scene 1: Alice and Bob subscribe ---")
    publisher.subscribe(alice_email)   # list now: [alice_email]
    publisher.subscribe(bob_sms)       # list now: [alice_email, bob_sms]

    publisher.publish_news("Python 4.0 officially announced!")
    # What happens under the hood:
    #   1. publisher stores the news
    #   2. publisher calls notify_observers()
    #   3. notify_observers() loops: calls alice_email.update(news)
    #                                then calls bob_sms.update(news)
    # Expected: both Alice (email) and Bob (SMS) are notified

    # --- Scene 2: Third subscriber joins mid-stream ---
    # This shows that subscribe/unsubscribe can happen at ANY time.
    print("\n--- Scene 2: Carol also subscribes ---")
    publisher.subscribe(carol_push)    # list now: [alice_email, bob_sms, carol_push]

    publisher.publish_news("New AI framework released!")
    # Expected: all three are notified — publisher didn't need to change!

    # --- Scene 3: Bob unsubscribes ---
    print("\n--- Scene 3: Bob unsubscribes ---")
    publisher.unsubscribe(bob_sms)     # list now: [alice_email, carol_push]

    publisher.publish_news("Design Patterns course updated!")
    # Expected: only Alice and Carol are notified

    # --- Scene 4: Trying to add the same subscriber twice ---
    # The subscribe() method guards against duplicates with 'if not in' check.
    print("\n--- Scene 4: Duplicate subscription attempt ---")
    publisher.subscribe(alice_email)  # Should NOT add a second time — already in list
    publisher.publish_news("Final test story!")
    # Expected: Alice is still notified only once, not twice

    print("\n" + "=" * 60)
    print("Key takeaway: The publisher never imported EmailSubscriber,")
    print("SMSSubscriber, or PushNotificationSubscriber directly.")
    print("It only knows about the Observer interface.")
    print("=" * 60)
