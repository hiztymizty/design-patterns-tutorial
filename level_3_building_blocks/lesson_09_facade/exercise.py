"""
CHALLENGE: Computer Facade
===========================
Build a ComputerFacade that hides the complexity of a computer's
startup and shutdown sequences.

A computer startup involves coordinating three subsystems:

  CPU
    - freeze()   — halt all processes to prepare for a jump
    - jump(address) — point the instruction pointer at a memory address
    - execute()  — begin executing instructions at the current address

  Memory
    - load(address, data) — write data into memory at the given address

  HardDrive
    - read(sector, size) — read `size` bytes from `sector`, return the data

The `Computer` facade should have:
  - start()    — run the full boot sequence in the correct order:
                   CPU freezes, Memory loads the boot sector from the
                   HardDrive, CPU jumps to the boot address, CPU executes.
  - shutdown() — power down all components in a clean sequence.

You decide what the boot address and sector constants should be.
The test block shows the expected shape of the output — your exact
messages can differ as long as the sequence is correct.

No hints. No TODOs. Build everything from scratch.
"""


class CPU:
    pass


class Memory:
    pass


class HardDrive:
    pass


class Computer:
    pass


# ---------------------------------------------------------------------------
# Test block — do not modify
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 45)
    print("  Computer Facade Demo")
    print("=" * 45)

    computer = Computer()

    print("\n--- Booting up ---")
    computer.start()

    print("\n--- Shutting down ---")
    computer.shutdown()
