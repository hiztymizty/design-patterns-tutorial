"""
CHALLENGE: Game Initialization System
======================================
Build a game initialization system using the Template Method pattern.

All games follow the same startup and shutdown sequence:
  1. load_assets()        — load images, sounds, maps, etc.
  2. initialize_players() — create player objects and set starting state
  3. start_game_loop()    — run the main game (print what is happening)
  4. end_game()           — clean up, show scores, close resources

Rules:
  - Create an abstract base class `GameTemplate` with a `play()` template method
    that calls all four steps in order.
  - `load_assets()`, `initialize_players()`, and `start_game_loop()` must be
    abstract — each game implements them differently.
  - `end_game()` should be a hook with a default implementation that can be
    overridden if needed.
  - Create two concrete games: `Chess` and `Soccer`, each with distinct
    implementations for every step.

Expected behaviour (matches the test block at the bottom of this file):
  - Calling play() on a Chess instance runs all four steps with chess-specific output.
  - Calling play() on a Soccer instance runs all four steps with soccer-specific output.
  - The template method (`play()`) is never overridden by either subclass.

No hints. No TODOs. Design the class hierarchy from scratch.
"""

from abc import ABC, abstractmethod


class GameTemplate(ABC):
    pass


class Chess(GameTemplate):
    pass


class Soccer(GameTemplate):
    pass


# ---------------------------------------------------------------------------
# Test block — do not modify
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 50)
    print("  Game Initialization — Template Method")
    print("=" * 50)

    games = [Chess(), Soccer()]

    for game in games:
        game.play()
        print()
