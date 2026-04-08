"""
Adapter Pattern - Exercise (Guided)
=====================================
Your task: Build a MediaPlayerAdapter.

Existing system (cannot change):
  OldAudioPlayer — has play_mp3(filename: str) method

New interface required:
  ModernMediaPlayer — has play(file_path: str, format: str) method
                       and get_supported_formats() -> list method

Your adapter should:
  - Wrap OldAudioPlayer
  - Implement ModernMediaPlayer
  - When format == "mp3": delegate to OldAudioPlayer.play_mp3()
  - When format is unsupported: print a clear message

Work through the TODO sections in order.
Run with:  python exercise.py

Expected output (roughly):
    [OldAudioPlayer] Playing MP3: song.mp3
    [OldAudioPlayer] Playing MP3: podcast.mp3
    [Adapter] Format 'flac' is not supported by the legacy player.
    ...
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Part 1: The Existing System (Adaptee) — DO NOT MODIFY THIS CLASS
# ---------------------------------------------------------------------------

class OldAudioPlayer:
    """
    Legacy audio player. Only plays MP3 files.
    This class cannot be changed.
    """

    def play_mp3(self, filename: str) -> None:
        """Play an MP3 file by filename."""
        print(f"  [OldAudioPlayer] Playing MP3: {filename}")

    def get_player_info(self) -> str:
        """Return a description of this player."""
        return "OldAudioPlayer v1.0 — MP3 support only"


# ---------------------------------------------------------------------------
# Part 2: The Target Interface — define what new client code expects
# ---------------------------------------------------------------------------

class ModernMediaPlayer(ABC):
    """
    The interface that new client code expects.
    Your adapter must implement this interface.
    """

    @abstractmethod
    def play(self, file_path: str, format: str) -> None:
        """
        Play a media file.
        Args:
            file_path: the path/name of the file to play
            format: the file format, e.g. "mp3", "flac", "ogg"
        """
        # TODO 1: This is abstract — leave it as-is.
        pass

    @abstractmethod
    def get_supported_formats(self) -> list:
        """Return a list of supported format strings, e.g. ['mp3']"""
        # TODO 2: This is abstract — leave it as-is.
        pass


# ---------------------------------------------------------------------------
# Part 3: MediaPlayerAdapter — the Adapter class
# ---------------------------------------------------------------------------

class MediaPlayerAdapter(ModernMediaPlayer):
    """
    Adapts OldAudioPlayer to work as a ModernMediaPlayer.

    This adapter:
      - Implements ModernMediaPlayer (so it IS a modern player)
      - Holds an OldAudioPlayer instance (HAS the old player inside)
      - Translates play(file_path, format) into play_mp3(filename)
    """

    def __init__(self, old_player: OldAudioPlayer):
        # TODO 3: Store the old_player as self._old_player
        # Hint: self._old_player = old_player
        pass  # Replace this with your code

    def play(self, file_path: str, format: str) -> None:
        """
        Translate the modern play() call into something OldAudioPlayer understands.
        """
        # TODO 4: Check if format (lowercased) equals "mp3".
        # If yes: call self._old_player.play_mp3(file_path)
        # If no: print a message like:
        #   f"[Adapter] Format '{format}' is not supported by the legacy player."
        # Hint:
        #   if format.lower() == "mp3":
        #       self._old_player.play_mp3(file_path)
        #   else:
        #       print(f"  [Adapter] Format '{format}' is not supported...")
        pass  # Replace this with your code

    def get_supported_formats(self) -> list:
        """Return the list of formats this adapter (via OldAudioPlayer) supports."""
        # TODO 5: Return a list containing just "mp3", since that's all
        # the OldAudioPlayer supports.
        # Hint: return ["mp3"]
        pass  # Replace this with your code

    def get_player_description(self) -> str:
        """Expose the old player's info through the adapter."""
        # TODO 6: Return a string that shows the adapter wraps the old player.
        # You can call self._old_player.get_player_info() here.
        # Example: f"[Adapter wrapping: {self._old_player.get_player_info()}]"
        # Hint: return f"[Adapter wrapping: {self._old_player.get_player_info()}]"
        pass  # Replace this with your code


# ---------------------------------------------------------------------------
# Client code — do not modify these functions
# ---------------------------------------------------------------------------

def play_playlist(player: ModernMediaPlayer, playlist: list) -> None:
    """
    Client function. Accepts any ModernMediaPlayer.
    Plays each item in the playlist.
    """
    supported = player.get_supported_formats()
    print(f"  Player supports: {supported}")
    for item in playlist:
        file_path = item["file"]
        fmt = item["format"]
        print(f"  Playing {file_path} ({fmt})...")
        player.play(file_path, fmt)


# ---------------------------------------------------------------------------
# Demo — do not modify this block, it tests your implementation
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 55)
    print("MediaPlayerAdapter - Adapter Pattern Exercise")
    print("=" * 55)

    # Create the old player and the adapter
    old_player = OldAudioPlayer()
    adapter = MediaPlayerAdapter(old_player)

    # --- Test 1: Play an MP3 through the adapter ---
    print("\n--- Test 1: Play single MP3 ---")
    adapter.play("song.mp3", "mp3")

    # --- Test 2: Try an unsupported format ---
    print("\n--- Test 2: Try unsupported formats ---")
    adapter.play("track.flac", "flac")
    adapter.play("audio.ogg", "ogg")

    # --- Test 3: Check supported formats ---
    print("\n--- Test 3: Supported formats ---")
    print(f"  Supported: {adapter.get_supported_formats()}")

    # --- Test 4: Use adapter in client function with a mixed playlist ---
    print("\n--- Test 4: Mixed playlist ---")
    playlist = [
        {"file": "morning_show.mp3", "format": "mp3"},
        {"file": "interview.flac",   "format": "flac"},
        {"file": "music.mp3",        "format": "mp3"},
        {"file": "podcast.ogg",      "format": "ogg"},
    ]
    play_playlist(adapter, playlist)

    # --- Test 5: Old player still works directly ---
    print("\n--- Test 5: OldAudioPlayer still works via original interface ---")
    old_player.play_mp3("classic_track.mp3")
    print(f"  {old_player.get_player_info()}")

    print("\nDone! If MP3s play and unsupported formats show a message,")
    print("your Adapter implementation is working correctly.")
