"""
Lesson 9: Facade Pattern — Exercise Solution
=============================================
A ComputerFacade that coordinates CPU, Memory, and HardDrive
to provide simple start() and shutdown() methods.

=============================================================
HOW THIS SOLUTION REINFORCES THE PATTERN (Read this first!)
=============================================================

This is the Facade pattern applied to a COMPUTER BOOT SEQUENCE.

If you've ever thought about what actually happens when you press the power
button on a computer, it's a surprisingly complex sequence of operations:
  - The CPU must freeze all current processes
  - The hard drive reads the boot record from a specific sector on disk
  - That boot data gets loaded into a specific memory address
  - The CPU jumps to that memory address
  - The CPU begins executing the boot code

That's five separate low-level operations on three different hardware
components — and a user shouldn't need to know any of that!

THE COMPUTER ANALOGY:
----------------------
  CPU, Memory, HardDrive  -> Subsystems (the hardware components)
  Computer                -> Facade (the "power button")
  You (pressing start())  -> The client

THE BIOS CONSTANTS (at the top of this file):
----------------------------------------------
Real computers have fixed memory addresses and disk locations for boot data.
BOOT_ADDRESS, BOOT_SECTOR, and SECTOR_SIZE are constants that represent
those fixed values. The facade (Computer) uses them to coordinate the
subsystems correctly.

NOTE FOR BEGINNERS: Constants are variables whose values NEVER change.
By convention in Python, constants are written in ALL_CAPS with underscores.
Defining them at the top makes the code easier to read and maintain —
if the values ever needed changing, you'd only change them in ONE place.

ONE IMPORTANT DIFFERENCE FROM example.py:
------------------------------------------
In example.py, the subsystems were created OUTSIDE the facade and
PASSED IN via the constructor (dependency injection):
    theater = HomeTheaterFacade(amp, dvd, projector, screen, lights)

In this solution, the subsystems are created INSIDE the facade's __init__:
    self._cpu = CPU()

Both approaches are valid! The "create inside" approach is simpler and
works when you always want the same subsystem components. The "pass in"
approach is more flexible and testable (you could pass in mock objects).
"""


# ---------------------------------------------------------------------------
# Constants (would normally live in a config or hardware spec)
# These represent the low-level technical details that only the "expert"
# (the facade) needs to know. The client (the user) never sees these.
#
# NOTE FOR BEGINNERS: 0x00FF_FFFE is a hexadecimal number — a way of writing
# numbers using base-16 (digits 0-9 and letters A-F).
# The underscore in 0x00FF_FFFE is just for readability (like a comma in
# "1,000,000") — Python ignores it. hex() converts a number back to hex string.
# ---------------------------------------------------------------------------

BOOT_ADDRESS  = 0x00FF_FFFE   # memory address where the OS boot code lives
BOOT_SECTOR   = 0             # hard drive sector containing the boot record
SECTOR_SIZE   = 512           # bytes per sector (standard disk sector size)


# ---------------------------------------------------------------------------
# Subsystem Classes
# Each class represents a hardware component with its own low-level API.
# They know nothing about each other or about the facade.
#
# KEY INSIGHT: These classes are focused and simple. CPU knows how to freeze,
# jump, execute, and halt. That's it. It doesn't know about memory or disks.
# This separation of concerns makes each class easier to understand and test.
# ---------------------------------------------------------------------------

class CPU:
    def freeze(self):
        """Stop all current CPU processes to prepare for re-initialization."""
        print("  [CPU] Freezing all processes...")

    def jump(self, address):
        """
        Move the instruction pointer to a specific memory address.
        This is how the CPU 'goes to' the location of the boot code.
        """
        # NOTE FOR BEGINNERS: hex() converts an integer to its hexadecimal
        # string representation. hex(16) -> "0x10", hex(255) -> "0xff"
        # Memory addresses are traditionally written in hexadecimal.
        print(f"  [CPU] Jumping to address: {hex(address)}")

    def execute(self):
        """Begin executing instructions at the current address."""
        print("  [CPU] Executing instructions at current address...")

    def halt(self):
        """Stop all CPU cores — used during shutdown."""
        print("  [CPU] Halting — all cores stopped.")


class Memory:
    def load(self, address, data):
        """
        Load data (bytes) into memory at a specific address.
        During boot, this stores the boot code where the CPU can find it.
        """
        # Show a preview of the data (first 20 chars) to avoid flooding the output
        # NOTE FOR BEGINNERS: data[:20] is list/string slicing.
        # It means "give me characters from index 0 up to (not including) 20".
        # The conditional expression (x if condition else y) is called a
        # "ternary operator" — a compact if/else on one line.
        preview = data[:20] + ("..." if len(data) > 20 else "")
        print(f"  [Memory] Loaded {len(data)} bytes at {hex(address)}: '{preview}'")


class HardDrive:
    def read(self, sector, size):
        """
        Read `size` bytes from the disk starting at `sector`.
        Returns the data as a string (simulated here).
        """
        # In a real system this would read actual bytes from disk.
        # Here we simulate it by constructing a fake boot record string.
        data = f"BOOT_RECORD[sector={sector},size={size}]_OS_KERNEL_v3.2"
        print(f"  [HardDrive] Read {size} bytes from sector {sector}")
        return data

    def flush(self):
        """Write any pending data from the cache to the disk."""
        # Computers cache disk writes in memory for speed.
        # Before shutdown, we must flush that cache to avoid data loss.
        print("  [HardDrive] Flushing write cache...")

    def park_heads(self):
        """
        Move the read/write heads to a safe position before power-off.
        This prevents physical damage to the disk platter.
        """
        print("  [HardDrive] Parking read/write heads safely.")


# ---------------------------------------------------------------------------
# Facade: Computer
# Hides all the complexity of boot and shutdown behind two simple methods.
# The user just calls computer.start() and computer.shutdown().
# They never need to know that CPU, Memory, and HardDrive even exist.
# ---------------------------------------------------------------------------

class Computer:
    """
    Facade that hides the complexity of the computer's boot and shutdown
    sequences behind two simple methods: start() and shutdown().

    The client never needs to know that CPU, Memory, and HardDrive exist.
    """

    def __init__(self):
        # The facade CREATES and OWNS its subsystems internally.
        # NOTE FOR BEGINNERS: The underscore prefix on _cpu, _mem, _hdd signals
        # "these are private — don't access them from outside this class."
        # The Computer facade exposes only start() and shutdown() to the world.
        self._cpu  = CPU()
        self._mem  = Memory()
        self._hdd  = HardDrive()

    def start(self):
        """
        Full boot sequence — coordinates all three subsystems in the correct order.

        The client just calls computer.start(). The facade handles:
          1. CPU freezes to prepare for re-initialisation
          2. HardDrive reads the boot sector
          3. Memory loads the boot data at the boot address
          4. CPU jumps to the boot address
          5. CPU executes the OS loader

        KEY INSIGHT: The CLIENT doesn't know these 5 steps exist.
        From the client's perspective, this is just "turn on the computer."
        The complexity is completely hidden inside the facade.
        """
        print("[Computer] Starting boot sequence...")

        # Step 1: Freeze the CPU (stops any residual processes)
        self._cpu.freeze()

        # Step 2: Read the boot record from the hard drive
        # BOOT_SECTOR and SECTOR_SIZE are the constants we defined at the top
        boot_data = self._hdd.read(BOOT_SECTOR, SECTOR_SIZE)

        # Step 3: Load that boot data into memory at the designated address
        self._mem.load(BOOT_ADDRESS, boot_data)

        # Step 4: Point the CPU at the boot code's memory address
        self._cpu.jump(BOOT_ADDRESS)

        # Step 5: Execute — the CPU runs the OS loader code
        self._cpu.execute()

        print("[Computer] Boot complete. System ready.")

    def shutdown(self):
        """
        Clean shutdown sequence — also coordinates all three subsystems.

        The client just calls computer.shutdown(). The facade handles:
          1. Flush any pending disk writes (prevent data loss)
          2. Park the hard drive heads (prevent physical damage)
          3. Halt the CPU (stop all processing)

        Again, the client doesn't need to know any of this.
        """
        print("[Computer] Initiating shutdown sequence...")

        # Step 1: Write any pending cached data to disk before power-off
        self._hdd.flush()

        # Step 2: Move the HDD's read/write heads to a safe parking zone
        self._hdd.park_heads()

        # Step 3: Stop all CPU cores
        self._cpu.halt()

        print("[Computer] Shutdown complete. Power off.")


# ---------------------------------------------------------------------------
# Demo (mirrors the exercise test block exactly)
# Notice how simple the client code is — just two method calls.
# All the complexity lives inside the Computer facade.
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 45)
    print("  Computer Facade Demo")
    print("=" * 45)

    # The client creates ONE object — the Computer facade.
    # No need to create CPU(), Memory(), or HardDrive() separately.
    computer = Computer()

    print("\n--- Booting up ---")
    # One method call — the facade orchestrates 5 operations across 3 subsystems
    computer.start()

    print("\n--- Shutting down ---")
    # One method call — the facade orchestrates 3 operations across 2 subsystems
    computer.shutdown()
