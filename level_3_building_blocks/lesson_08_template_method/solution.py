"""
Lesson 8: Template Method Pattern — Exercise Solution
======================================================
Game initialization system using the Template Method pattern.

=============================================================
HOW THIS SOLUTION REINFORCES THE PATTERN (Read this first!)
=============================================================

This is a second example of the Template Method pattern applied to games.
The lesson from example.py applies here exactly:

  play() = the template method (the skeleton of "how a game session runs")
  Each step = either abstract (every game must define it) or a hook (optional)

COMPARING THE TWO EXAMPLES:
----------------------------
  example.py used: DataMiner base class, PDFMiner/CSVMiner subclasses
  solution.py uses: GameTemplate base class, Chess/Soccer subclasses

The PATTERN is identical — only the domain is different.
This is intentional: learning to recognise the same structure in different
contexts is how you truly understand a design pattern.

THE FOUR STEPS IN play():
  1. load_assets()        -> abstract (each game loads different files)
  2. initialize_players() -> abstract (each game sets up players differently)
  3. start_game_loop()    -> abstract (chess and soccer play very differently)
  4. end_game()           -> HOOK     (default: generic goodbye message)
                                       Chess OVERRIDES it to show score/PGN
                                       Soccer does NOT override (uses default)

WHY IS end_game() A HOOK AND NOT ABSTRACT?
-------------------------------------------
Because a reasonable default exists: "Session ended. Goodbye!"
Many games might be fine with that message.
Only games that need something special (like Chess showing "1-0 White wins")
need to override it.
If end_game() were abstract, EVERY game would be forced to implement it even
if they just wanted the default behaviour — unnecessary work.
"""

# NOTE FOR BEGINNERS: We import ABC and abstractmethod to create the
# "template" base class with enforced abstract methods.
from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Abstract Base Class — Template
# The "game session template": every game follows this same structure,
# but each game fills in the steps in its own way.
# ---------------------------------------------------------------------------

class GameTemplate(ABC):
    """
    Defines the skeleton of the game initialization algorithm.
    The `play()` method is the Template Method — it calls each step in order.
    Subclasses override the abstract steps, never play() itself.
    """

    def play(self):
        """
        Template Method.
        The INVARIANT algorithm: always runs the same four steps in order.

        KEY INSIGHT: This method is NOT abstract — it is fully implemented
        here and inherited by all subclasses exactly as-is.
        When you call chess.play() or soccer.play(), they BOTH run this
        exact method. The difference comes from the abstract steps inside it.
        """
        # NOTE FOR BEGINNERS: self.__class__.__name__ gives us the actual
        # class name at runtime — "Chess" when called on a Chess object,
        # "Soccer" when called on a Soccer object.
        print(f"--- {self.__class__.__name__} starting ---")

        # Each of these calls goes to the SUBCLASS implementation
        # (because load_assets etc. are abstract — only subclasses define them)
        self.load_assets()          # Step 1: abstract
        self.initialize_players()   # Step 2: abstract
        self.start_game_loop()      # Step 3: abstract
        self.end_game()             # Step 4: hook (may or may not be overridden)

    # -----------------------------------------------------------------------
    # Abstract steps: each game MUST provide its own implementation
    # Python enforces this — if a subclass doesn't implement these, you'll
    # get a TypeError when you try to create an instance of that subclass.
    # -----------------------------------------------------------------------

    @abstractmethod
    def load_assets(self):
        """Load game-specific assets (textures, sounds, board data, etc.)."""

    @abstractmethod
    def initialize_players(self):
        """Create player objects and set their initial state."""

    @abstractmethod
    def start_game_loop(self):
        """Run the main game and produce output showing what is happening."""

    # -----------------------------------------------------------------------
    # Hook method: a working default that subclasses MAY override
    # This is the "optional customisation point" — subclasses use it if they
    # need a special ending, but can ignore it if the default is fine.
    # -----------------------------------------------------------------------

    def end_game(self):
        """
        Default game-end behaviour: generic teardown message.
        Override this to show scores, save state, or free resources.

        NOTE: Chess WILL override this (to show chess-specific results).
              Soccer will NOT (it's happy with this generic message).
        """
        print(f"  [end]    {self.__class__.__name__} session ended. Goodbye!")


# ---------------------------------------------------------------------------
# Concrete Game 1: Chess
# Implements ALL THREE abstract steps AND overrides the end_game hook.
# ---------------------------------------------------------------------------

class Chess(GameTemplate):
    # This class inherits play() from GameTemplate — no need to rewrite it.
    # We only define the four methods that Chess-specific logic requires.

    def load_assets(self):
        # Chess-specific assets: board graphics, chess piece images, opening database
        print("  [assets] Loading chess board texture and piece sprites...")
        print("  [assets] Loading opening-book database (200k positions)...")

    def initialize_players(self):
        # Chess-specific player setup: two players (or player vs AI), starting position
        print("  [players] White: Human player (Elo: 1500)")
        print("  [players] Black: AI engine (depth: 4)")
        print("  [players] Placing pieces in standard starting position...")

    def start_game_loop(self):
        # Chess-specific gameplay: moves in algebraic notation (e4, Nf3, etc.)
        print("  [game]   e4  e5")
        print("  [game]   Nf3 Nc6")
        print("  [game]   Bc4  ...  (Italian Game)")
        print("  [game]   AI is thinking...")
        print("  [game]   Checkmate! White wins in 32 moves.")

    def end_game(self):
        # KEY INSIGHT: Chess OVERRIDES the hook to show chess-specific results.
        # This replaces the base class default ("session ended. Goodbye!")
        # with something much more meaningful for a chess game.
        print("  [end]    Final result: 1-0 (White wins)")
        print("  [end]    Game saved to PGN file: game_001.pgn")


# ---------------------------------------------------------------------------
# Concrete Game 2: Soccer
# Implements all three abstract steps but does NOT override end_game.
# ---------------------------------------------------------------------------

class Soccer(GameTemplate):
    # Again, play() is inherited automatically — no need to rewrite it here.

    def load_assets(self):
        # Soccer-specific assets: stadium, player animations, crowd sounds
        print("  [assets] Loading stadium model and player animations...")
        print("  [assets] Loading crowd audio samples (76,000 fans)...")
        print("  [assets] Loading team kits: Home (blue), Away (white)...")

    def initialize_players(self):
        # Soccer-specific setup: two teams with formations, referee, coin toss
        print("  [players] Home team: FC Pythons — 4-3-3 formation")
        print("  [players] Away team: AC Codebreakers — 4-4-2 formation")
        print("  [players] Referee assigned. Coin toss: Home kicks off.")

    def start_game_loop(self):
        # Soccer-specific gameplay: goals, half time, full time
        print("  [game]   KICK OFF!")
        print("  [game]   12' — FC Pythons: GOAL! 1-0")
        print("  [game]   34' — AC Codebreakers: GOAL! 1-1")
        print("  [game]   HALF TIME: 1-1")
        print("  [game]   67' — FC Pythons: GOAL! 2-1")
        print("  [game]   90+3' — FULL TIME: 2-1")

    # KEY INSIGHT: end_game() is NOT defined here.
    # Soccer is happy with the base class default: "Soccer session ended. Goodbye!"
    # This is the point of a hook — you only override it if you need to.
    # The base class provides a safety net so subclasses aren't forced to do work
    # they don't need.


# ---------------------------------------------------------------------------
# Demo (mirrors the exercise test block exactly)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 50)
    print("  Game Initialization — Template Method")
    print("=" * 50)

    # NOTE FOR BEGINNERS: We create instances of the CONCRETE subclasses
    # (Chess and Soccer), NOT of GameTemplate directly.
    # You can't instantiate GameTemplate because it has abstract methods —
    # Python would raise a TypeError if you tried: GameTemplate()
    games = [Chess(), Soccer()]

    # KEY INSIGHT: Both objects are in the same list and we call .play() on both.
    # This is POLYMORPHISM — we treat different objects the same way because
    # they share a common interface (both are GameTemplate subclasses).
    # Python automatically calls the right version of each abstract step.
    for game in games:
        game.play()
        print()   # blank line between games for readability
