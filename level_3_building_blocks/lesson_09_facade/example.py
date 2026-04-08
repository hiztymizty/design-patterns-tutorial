"""
Lesson 9: Facade Pattern
=========================
Example: A home theater system.

=============================================================
WHAT IS THE FACADE PATTERN? (Read this first!)
=============================================================

Imagine using a TV remote control. You press ONE button ("Watch a movie")
and magically the TV turns on, the streaming app opens, the sound bar
activates, and the lights dim. You didn't have to think about any of those
individual steps — the remote handled all the complexity for you.

That remote control IS a facade.

THE PROBLEM WITHOUT A FACADE:
------------------------------
To watch a movie on a home theater system, you'd normally have to:
  1. dim the lights to 30%
  2. lower the projector screen
  3. power on the projector
  4. switch projector to widescreen mode
  5. power on the amplifier
  6. set the amplifier input to DVD
  7. set the amplifier volume to 55
  8. power on the DVD player
  9. start playing the movie

That's 9 steps every time — and you need to know about 5 different
classes (Lights, Screen, Projector, Amplifier, DVDPlayer) to do it.

THE SOLUTION: A FACADE
-----------------------
Create a HomeTheaterFacade class with a simple watch_movie() method.
Now the client does this:   theater.watch_movie("Inception")
The facade handles all 9 steps internally.

THE TV REMOTE ANALOGY EXPANDED:
---------------------------------
  Amplifier, DVDPlayer,
  Projector, Screen, Lights  -> Subsystems (the individual components)
  HomeTheaterFacade           -> The remote control (the facade)
  You (the client)            -> Uses only the remote, not the individual components

IMPORTANT: THE SUBSYSTEMS STILL WORK INDEPENDENTLY
----------------------------------------------------
The facade does NOT replace the subsystems — it just gives you a simpler
way to use them together. If you're an expert user who wants to manually
control the projector directly (e.g. for troubleshooting), you still can!
The subsystem objects are still fully accessible.

This is shown at the bottom of the demo:
    print(f"Amplifier volume: {amp.volume}%")   # direct access to subsystem!

WHAT THE FACADE IS NOT:
------------------------
It is NOT a wrapper that hides the subsystems forever.
It is NOT the only way to use the subsystems.
It is JUST a convenient shortcut for the most common operations.

Subsystems: Amplifier, DVDPlayer, Projector, Screen, Lights
Facade:     HomeTheaterFacade  — exposes watch_movie() and end_movie()

The client interacts only with the Facade.
The subsystems remain accessible directly for advanced use.
"""


# ---------------------------------------------------------------------------
# Subsystem Classes
# These are the individual components of the home theater.
# KEY INSIGHT: Each subsystem class knows NOTHING about:
#   - the other subsystem classes
#   - the Facade
#   - how it will be used together with others
# They just do their own jobs independently. This is good design — it means
# you could use any of these classes in a completely different system without
# any changes.
# ---------------------------------------------------------------------------

class Amplifier:
    # NOTE FOR BEGINNERS: Each subsystem stores its own state independently.
    # The Amplifier doesn't know about the projector's state; the projector
    # doesn't know about the amplifier's state. They're completely separate.
    def __init__(self, name):
        self.name = name
        self.volume = 0            # current volume level (0-100)
        self.input_source = None   # which source is selected (DVD, Bluetooth, etc.)
        self.is_on = False         # is the amplifier currently powered on?

    def on(self):
        self.is_on = True
        print(f"  [Amplifier '{self.name}'] Powered ON")

    def off(self):
        self.is_on = False
        print(f"  [Amplifier '{self.name}'] Powered OFF")

    def set_volume(self, level):
        self.volume = level
        print(f"  [Amplifier '{self.name}'] Volume set to {level}%")

    def set_input(self, source):
        self.input_source = source
        print(f"  [Amplifier '{self.name}'] Input switched to {source}")


class DVDPlayer:
    def __init__(self, name):
        self.name = name
        self.current_movie = None   # the title currently loaded/playing
        self.is_on = False

    def on(self):
        self.is_on = True
        print(f"  [DVD Player '{self.name}'] Powered ON")

    def off(self):
        self.is_on = False
        print(f"  [DVD Player '{self.name}'] Powered OFF")

    def play(self, movie):
        self.current_movie = movie
        print(f"  [DVD Player '{self.name}'] Playing '{movie}'")

    def stop(self):
        print(f"  [DVD Player '{self.name}'] Stopped '{self.current_movie}'")
        self.current_movie = None   # clear the current movie after stopping

    def eject(self):
        print(f"  [DVD Player '{self.name}'] Disc ejected")


class Projector:
    def __init__(self, name):
        self.name = name
        self.is_on = False

    def on(self):
        self.is_on = True
        print(f"  [Projector '{self.name}'] Powered ON (warming up...)")

    def off(self):
        self.is_on = False
        print(f"  [Projector '{self.name}'] Powered OFF")

    def wide_screen_mode(self):
        # Widescreen = 16:9 ratio (modern cinema / TV standard)
        print(f"  [Projector '{self.name}'] Mode: WideScreen 16x9")

    def tv_mode(self):
        # TV mode = 4:3 ratio (older square-ish format)
        print(f"  [Projector '{self.name}'] Mode: TV 4x3")


class Screen:
    def __init__(self, name):
        self.name = name
        # Note: Screen doesn't track state (up/down) — it just acts when asked

    def lower(self):
        print(f"  [Screen '{self.name}'] Lowering... done")

    def raise_screen(self):
        # Named raise_screen (not raise) because 'raise' is a Python keyword
        # (used for raising exceptions). We can't use reserved words as method names.
        print(f"  [Screen '{self.name}'] Raising... done")


class Lights:
    def __init__(self, location):
        self.location = location
        self.brightness = 100   # default: full brightness

    def on(self):
        self.brightness = 100
        print(f"  [Lights '{self.location}'] ON (100%)")

    def off(self):
        self.brightness = 0
        print(f"  [Lights '{self.location}'] OFF")

    def dim(self, level):
        self.brightness = level
        print(f"  [Lights '{self.location}'] Dimmed to {level}%")


# ---------------------------------------------------------------------------
# Facade
# The HomeTheaterFacade is the "remote control" for the whole system.
# It knows about all the subsystems, but the client only needs to know
# about the facade.
#
# KEY DESIGN DECISION — Dependency Injection:
# Notice that the facade RECEIVES the subsystem objects via its constructor
# (__init__), rather than creating them itself inside.
# This is called "dependency injection" — passing dependencies in from outside.
#
# WHY IS THIS BETTER THAN CREATING THEM INSIDE?
#   - The client can create and configure the subsystems first
#   - You could swap in a different amplifier model without changing the facade
#   - The subsystems remain accessible to the client for direct use
#   - Easier to test (you could pass in fake/mock objects)
# ---------------------------------------------------------------------------

class HomeTheaterFacade:
    """
    Simplifies controlling a home theater system.

    Complex multi-step sequences are hidden behind single method calls.
    Clients no longer need to know about or depend on the five subsystem classes.
    """

    def __init__(self, amp, dvd, projector, screen, lights):
        # Store references to all subsystems
        # NOTE FOR BEGINNERS: We store them as instance variables so all
        # methods in this class can access them via self.amp, self.dvd, etc.
        self.amp       = amp           # the Amplifier subsystem
        self.dvd       = dvd           # the DVDPlayer subsystem
        self.projector = projector     # the Projector subsystem
        self.screen    = screen        # the Screen subsystem
        self.lights    = lights        # the Lights subsystem

    def watch_movie(self, movie):
        """
        Activate 'Movie Mode':
        dim lights, lower screen, start projector, configure amp, play disc.

        KEY INSIGHT: This single method call replaces 9 separate subsystem
        calls that the client would otherwise have to make themselves.
        The complexity is HIDDEN inside the facade — the client doesn't need
        to know the correct order or which settings to use.
        """
        print("\n[HomeTheater] Preparing Movie Mode...")
        # The ORDER of these calls matters — e.g. lower the screen BEFORE
        # turning on the projector, set the input BEFORE setting volume.
        # The facade knows the correct order so the client doesn't have to.
        self.lights.dim(30)                   # dim to 30% for cinema atmosphere
        self.screen.lower()                   # lower the projection screen
        self.projector.on()                   # power on projector (it warms up)
        self.projector.wide_screen_mode()     # switch to widescreen for movies
        self.amp.on()                         # power on the amplifier
        self.amp.set_input("DVD")             # tell amp to use DVD as audio source
        self.amp.set_volume(55)               # set a good movie-watching volume
        self.dvd.on()                         # power on the DVD player
        self.dvd.play(movie)                  # start playing the movie
        print(f"[HomeTheater] Enjoy '{movie}'!")

    def end_movie(self):
        """
        Deactivate Movie Mode:
        stop disc, power down all devices, raise screen, restore lights.

        Again, the client just calls one method instead of 7 separate calls.
        """
        print("\n[HomeTheater] Shutting down Movie Mode...")
        self.dvd.stop()             # stop the currently playing movie
        self.dvd.eject()            # eject the disc
        self.dvd.off()              # power off the DVD player
        self.amp.off()              # power off the amplifier
        self.projector.off()        # power off the projector
        self.screen.raise_screen()  # retract the projection screen
        self.lights.on()            # restore lights to full brightness
        print("[HomeTheater] All systems off. Goodnight!")

    def listen_to_music(self, source="Bluetooth"):
        """
        Another convenient high-level operation — audio-only mode.

        NOTE FOR BEGINNERS: source="Bluetooth" is a DEFAULT PARAMETER.
        If you call theater.listen_to_music(), source will be "Bluetooth".
        If you call theater.listen_to_music("Spotify"), source will be "Spotify".
        Default parameters make methods more flexible and user-friendly.

        Notice this mode doesn't touch the projector or screen — the facade
        is smart enough to only activate what's needed for each scenario.
        """
        print(f"\n[HomeTheater] Music mode ({source})...")
        self.lights.dim(60)          # dim slightly — still need to see the room
        self.amp.on()                # need the amplifier for sound
        self.amp.set_input(source)   # set the correct audio source
        self.amp.set_volume(35)      # lower volume than movie mode
        print("[HomeTheater] Music is playing.")


# ---------------------------------------------------------------------------
# Demo
# Watch how the client code is beautifully simple — it just calls three
# methods on the facade and doesn't interact with any subsystem directly.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("  Facade Pattern — Home Theater Demo")
    print("=" * 55)

    # Step 1: Build the SUBSYSTEMS (each one is an independent object)
    # In a real app this might happen at startup or be loaded from a config file
    amp       = Amplifier("Sony STR-DN1080")
    dvd       = DVDPlayer("Blu-ray Elite")
    projector = Projector("Epson 4K Pro")
    screen    = Screen("120-inch Electric")
    lights    = Lights("Theater Room")

    # Step 2: Create the FACADE and inject the subsystems into it
    # After this, the client only needs to keep the 'theater' variable —
    # they don't need to hold onto amp, dvd, projector, screen, lights separately
    # (though they CAN if they want direct access, as shown at the end)
    theater = HomeTheaterFacade(amp, dvd, projector, screen, lights)

    # ---- Client code is now beautifully simple ----
    # One method call triggers 9 subsystem operations behind the scenes
    theater.watch_movie("Inception (2010)")

    print("\n" + "~" * 55)
    print("  Two hours later...")
    print("~" * 55)

    # One method call triggers 7 subsystem operations behind the scenes
    theater.end_movie()

    print("\n" + "=" * 55)
    print("  Later that evening — music mode")
    print("=" * 55)

    theater.listen_to_music("Bluetooth")

    print()
    # KEY INSIGHT: The subsystems are still fully accessible if needed.
    # The facade doesn't lock you out — it just provides a convenient shortcut.
    # Expert users (or troubleshooting scenarios) can still access components directly.
    print("Note: subsystems are still accessible directly if needed.")
    # We kept the original 'amp' and 'lights' variables from step 1 —
    # we can use them to check state or perform operations the facade doesn't expose
    print(f"Amplifier volume right now: {amp.volume}%")
    print(f"Lights brightness         : {lights.brightness}%")
