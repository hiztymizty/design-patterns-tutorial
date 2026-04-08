"""
Adapter Pattern - Solution
============================
Complete solution for the MediaPlayerAdapter exercise.

Run with:  python solution.py

===========================================================================
WHAT IS HAPPENING IN THIS FILE? (Big Picture)
===========================================================================

This file applies the Adapter pattern to a media player scenario.

The Problem:
  You have OldAudioPlayer — a legacy class that only plays MP3 files
  using a play_mp3(filename) method. It works fine for MP3s.

  Your new system expects all media players to implement the
  ModernMediaPlayer interface:
    play(file_path, format)      <- takes a format string like "mp3" or "flac"
    get_supported_formats()      <- returns a list of supported formats

  OldAudioPlayer uses a different method (play_mp3) and doesn't have
  get_supported_formats() at all. The interfaces are INCOMPATIBLE.

The Solution:
  Write a MediaPlayerAdapter that:
    - Implements ModernMediaPlayer (looks like a modern player from outside)
    - Holds an OldAudioPlayer inside (delegates MP3 work to it)
    - Translates play("song.mp3", "mp3") -> old_player.play_mp3("song.mp3")
    - Handles unsupported formats gracefully with a clear message

Real-world analogy: Think of a USB-C to USB-A adapter. Your new laptop
only has USB-C ports (ModernMediaPlayer). Your old USB-A flash drive
(OldAudioPlayer) still works — you just plug in the adapter.

KEY LEARNING from this file:
  - The adapter handles format compatibility too (only MP3 passes through)
  - OldAudioPlayer is never modified — it still works directly as well
  - Client code (play_playlist) is written once and works with both the
    adapter and the native modern player
===========================================================================
"""

# ABC and abstractmethod: standard Python tools for creating interfaces.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# The Existing System (Adaptee) — unchanged
# ---------------------------------------------------------------------------

class OldAudioPlayer:
    """
    Legacy audio player. Only plays MP3 files.
    This class is unchanged — the adapter works around it.

    This is the "old USB-A flash drive" — it works, but it uses an
    interface (play_mp3) that the new system doesn't understand.

    KEY RULE: We are NOT allowed to modify this class. In real projects,
    this could be a vendor library with no source access, or code shared
    with other teams who depend on its current interface.
    """

    def play_mp3(self, filename: str) -> None:
        """
        Play an MP3 file by filename.

        This is the OLD interface: takes just a filename string,
        and only supports MP3. No format parameter, no format list.
        """
        print(f"  [OldAudioPlayer] Playing MP3: {filename}")

    def get_player_info(self) -> str:
        """
        Return a description of this player.

        This is another "old" method. The new interface doesn't have this
        exact method — but the adapter can expose it in a translated form.
        """
        return "OldAudioPlayer v1.0 — MP3 support only"


# ---------------------------------------------------------------------------
# The Target Interface
# ---------------------------------------------------------------------------

class ModernMediaPlayer(ABC):
    """
    The interface that all new client code will use.

    This is the "USB-C port" shape that the new system expects.
    Any class that wants to work as a media player in the new system
    MUST implement both play() and get_supported_formats().

    NOTE FOR BEGINNERS: Because this class inherits from ABC and uses
    @abstractmethod, Python will NOT let you create a ModernMediaPlayer()
    object directly. You can only create objects from concrete subclasses
    that implement the two abstract methods.
    """

    @abstractmethod
    def play(self, file_path: str, format: str) -> None:
        """
        Play a media file given its path and format.

        'file_path: str' — the path/name of the file to play
        'format: str'    — the file format, e.g. "mp3", "flac", "ogg"
        '-> None'        — returns nothing
        """
        pass

    @abstractmethod
    def get_supported_formats(self) -> list:
        """
        Return a list of supported format strings.
        e.g. ["mp3", "flac", "ogg"]
        '-> list' means this method returns a Python list.
        """
        pass


# ---------------------------------------------------------------------------
# MediaPlayerAdapter — the Adapter
# ---------------------------------------------------------------------------

class MediaPlayerAdapter(ModernMediaPlayer):
    """
    Adapts OldAudioPlayer to satisfy the ModernMediaPlayer interface.

    KEY INSIGHT: MediaPlayerAdapter does two things at once:
      1. IS a ModernMediaPlayer (class MediaPlayerAdapter(ModernMediaPlayer))
         From the outside, it looks exactly like a native modern player.
         You can pass it to any function that expects ModernMediaPlayer.
      2. HAS an OldAudioPlayer (self._old_player = old_player)
         Internally, it holds the old player and delegates real work to it.

    Translation table:
      play(file_path, "mp3") -> old_player.play_mp3(file_path)
      play(file_path, other) -> unsupported format message
      get_supported_formats() -> ["mp3"]

    The adapter acts as a bridge between the two worlds.
    All translation logic lives here — OldAudioPlayer is untouched.
    """

    def __init__(self, old_player: OldAudioPlayer):
        # Store the old player object. This is COMPOSITION — the adapter
        # holds the old player inside it rather than inheriting from it.
        # NOTE FOR BEGINNERS: 'old_player: OldAudioPlayer' is a type hint.
        # It says the caller should pass an OldAudioPlayer object here.
        self._old_player = old_player   # holds the adaptee via composition

    def play(self, file_path: str, format: str) -> None:
        """
        Translate the modern play() call.

        NEW INTERFACE:  play("song.mp3", "mp3")
        OLD INTERFACE:  old_player.play_mp3("song.mp3")

        The adapter checks the format first. If it's MP3, it translates
        the call and delegates to the old player. Otherwise, it explains
        that the old player can't handle that format.

        NOTE FOR BEGINNERS: 'format.lower()' converts the format string to
        lowercase so "MP3", "Mp3", and "mp3" are all treated the same.
        String methods like .lower() return a NEW string — they don't
        modify the original.
        """
        if format.lower() == "mp3":
            # Translation: modern play() -> old play_mp3()
            # We drop the 'format' parameter since play_mp3 doesn't need it.
            self._old_player.play_mp3(file_path)
        else:
            # The old player simply can't handle non-MP3 formats.
            # We give a clear message rather than crashing with an error.
            print(f"  [Adapter] Format '{format}' is not supported "
                  f"by the legacy player. Skipping: {file_path}")

    def get_supported_formats(self) -> list:
        """
        The old player only supports MP3.

        NEW INTERFACE:  get_supported_formats() -> ["mp3", "flac", ...]
        OLD PLAYER:     has no such method at all

        The adapter creates this information itself — it knows the old
        player only handles MP3, so it hardcodes that knowledge here.
        """
        return ["mp3"]

    def get_player_description(self) -> str:
        """
        Expose the old player's info through the adapter.

        NOTE FOR BEGINNERS: This is an EXTRA method — not required by
        ModernMediaPlayer. The adapter can add additional helper methods
        beyond what the interface requires. Callers who know they have an
        adapter can use this; callers who only know ModernMediaPlayer won't.
        """
        # We call the old player's get_player_info() and format it to show
        # that this is an adapter wrapping an old player.
        return f"[Adapter wrapping: {self._old_player.get_player_info()}]"


# ---------------------------------------------------------------------------
# Bonus: A native ModernMediaPlayer for comparison
# ---------------------------------------------------------------------------

class AdvancedMediaPlayer(ModernMediaPlayer):
    """
    A modern player that natively supports multiple formats.
    Shown to demonstrate that client code works with both this and the adapter.

    This is a player built for the new system — no adapter needed.
    The demo will show that play_playlist() works identically with this
    native player and with the MediaPlayerAdapter.

    NOTE FOR BEGINNERS: SUPPORTED is a CLASS-LEVEL variable (not inside
    __init__). This means it's shared by ALL AdvancedMediaPlayer objects
    rather than being unique to each instance. It's like a constant
    that belongs to the class, not to any specific object.
    """

    # Class-level constant: all AdvancedMediaPlayer objects support these formats.
    SUPPORTED = ["mp3", "flac", "ogg", "aac", "wav"]

    def play(self, file_path: str, format: str) -> None:
        # NOTE FOR BEGINNERS: 'format.lower() in self.SUPPORTED' checks if
        # the lowercase format string is in the SUPPORTED list.
        # 'in' works on lists too — it checks for membership.
        if format.lower() in self.SUPPORTED:
            # .upper() converts the format to uppercase for display (mp3 -> MP3)
            print(f"  [AdvancedMediaPlayer] Decoding {format.upper()} "
                  f"and playing: {file_path}")
        else:
            print(f"  [AdvancedMediaPlayer] Unknown format '{format}': {file_path}")

    def get_supported_formats(self) -> list:
        # list(self.SUPPORTED) creates a copy of the list to return.
        # This prevents callers from accidentally modifying the class's list.
        return list(self.SUPPORTED)


# ---------------------------------------------------------------------------
# Client code (unchanged — works with any ModernMediaPlayer)
# ---------------------------------------------------------------------------

def play_playlist(player: ModernMediaPlayer, playlist: list) -> None:
    """
    Client function. Accepts any ModernMediaPlayer.
    Works identically with AdvancedMediaPlayer or MediaPlayerAdapter.

    KEY INSIGHT: This function was written ONCE. It uses only the
    ModernMediaPlayer interface (get_supported_formats and play).
    Whether the player is native (AdvancedMediaPlayer) or an adapter
    wrapping old hardware (MediaPlayerAdapter), this function doesn't
    know or care — it just calls the interface methods.

    NOTE FOR BEGINNERS: 'player.get_supported_formats()' returns a list.
    We store it in 'supported' just to display it. The actual filtering
    (mp3 vs flac etc.) happens inside player.play() itself.
    """
    supported = player.get_supported_formats()
    print(f"  Player supports: {supported}")
    # NOTE FOR BEGINNERS: 'for item in playlist:' loops over each dictionary
    # in the playlist list. item["file"] and item["format"] extract values.
    for item in playlist:
        file_path = item["file"]
        fmt = item["format"]
        print(f"  -> Playing '{file_path}' ({fmt}):")
        player.play(file_path, fmt)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("MediaPlayerAdapter - Adapter Pattern Solution")
    print("=" * 60)

    # --- Test 1: Single MP3 through the adapter ---
    # We create an OldAudioPlayer and wrap it in an adapter.
    print("\n--- Test 1: Play single MP3 ---")
    old_player = OldAudioPlayer()
    adapter = MediaPlayerAdapter(old_player)
    # adapter.play() takes the new interface format (path + format string)
    # Internally it translates and calls old_player.play_mp3()
    adapter.play("song.mp3", "mp3")

    # --- Test 2: Unsupported formats ---
    # The old player can only do MP3. The adapter handles this gracefully.
    print("\n--- Test 2: Unsupported formats ---")
    adapter.play("track.flac", "flac")   # not MP3 -> adapter prints a message
    adapter.play("audio.ogg", "ogg")     # not MP3 -> adapter prints a message
    adapter.play("symphony.wav", "WAV")  # .lower() handles the uppercase "WAV"

    # --- Test 3: Check supported formats ---
    print("\n--- Test 3: Supported formats ---")
    print(f"  Adapter supports: {adapter.get_supported_formats()}")
    # ["mp3"] — only MP3 passes through to the old player
    print(f"  Description: {adapter.get_player_description()}")
    # Shows the adapter and the old player info underneath

    # --- Test 4: Mixed playlist ---
    # The playlist has MP3, FLAC, and OGG files mixed together.
    # The adapter plays MP3s and gracefully skips the rest.
    print("\n--- Test 4: Mixed playlist through adapter ---")
    mixed_playlist = [
        {"file": "morning_show.mp3",  "format": "mp3"},    # will play
        {"file": "interview.flac",    "format": "flac"},   # will skip
        {"file": "evening_music.mp3", "format": "mp3"},    # will play
        {"file": "podcast.ogg",       "format": "ogg"},    # will skip
        {"file": "outro.mp3",         "format": "mp3"},    # will play
    ]
    play_playlist(adapter, mixed_playlist)

    # --- Test 5: Same client function with native modern player ---
    # EXACT same playlist, exact same play_playlist function — different player.
    # AdvancedMediaPlayer handles all formats natively.
    print("\n--- Test 5: Same playlist through AdvancedMediaPlayer ---")
    advanced = AdvancedMediaPlayer()
    play_playlist(advanced, mixed_playlist)
    # All five files play successfully — the native player supports all formats.

    # --- Test 6: Old player still works directly ---
    # KEY POINT: OldAudioPlayer was never modified.
    # It still works through its original play_mp3() interface, completely
    # independent of the adapter. Other code that uses OldAudioPlayer directly
    # is not affected at all.
    print("\n--- Test 6: OldAudioPlayer unchanged, still works directly ---")
    old_player.play_mp3("classic_track.mp3")
    print(f"  {old_player.get_player_info()}")

    print("\n" + "=" * 60)
    print("Pattern summary:")
    print("  - OldAudioPlayer was never modified.")
    print("  - play_playlist() works with both adapter and native player.")
    print("  - All translation logic is in one place: MediaPlayerAdapter.")
    print("  - The adapter is transparent to client code.")
    print("=" * 60)
