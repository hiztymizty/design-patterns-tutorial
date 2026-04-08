"""
CHALLENGE: Organization Hierarchy with the Composite Pattern
=============================================================
A company needs to model its employee structure.

Rules:
- A Worker is a leaf: they have a name and a salary.
  They do NOT manage anyone.
- A Manager is a composite: they have a name and their own salary,
  AND they can have subordinates (Workers or other Managers).
- Both Worker and Manager must support:
    get_name()         -> str   : returns the employee's name
    get_salary()       -> float : Worker returns own salary;
                                  Manager returns own salary PLUS
                                  the total salary of ALL subordinates
                                  (recursively)
    display(indent=0)  -> None  : prints the employee tree, indented
                                  by `indent` spaces; managers show
                                  their subordinates below them at
                                  a deeper indent level

Build the abstract base class and both concrete classes below.
Then run this file — it must produce output matching the expected
block shown at the bottom.
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Abstract base — shared interface for all employees
# ---------------------------------------------------------------------------

class Employee(ABC):

    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def get_salary(self) -> float:
        pass

    @abstractmethod
    def display(self, indent: int = 0) -> None:
        pass


# ---------------------------------------------------------------------------
# Leaf
# ---------------------------------------------------------------------------

class Worker(Employee):
    pass


# ---------------------------------------------------------------------------
# Composite
# ---------------------------------------------------------------------------

class Manager(Employee):

    def add(self, employee: Employee) -> "Manager":
        pass


# ---------------------------------------------------------------------------
# Test block — do not modify below this line
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    # Individual contributors
    alice   = Worker("Alice",   55000)
    bob     = Worker("Bob",     60000)
    carol   = Worker("Carol",   52000)
    dave    = Worker("Dave",    48000)
    eve     = Worker("Eve",     70000)
    frank   = Worker("Frank",   45000)

    # Mid-level manager
    team_lead = Manager("Sara (Team Lead)", 80000)
    team_lead.add(alice).add(bob).add(carol)

    # Another mid-level manager
    ops_lead = Manager("Tom (Ops Lead)", 85000)
    ops_lead.add(dave).add(frank)

    # Senior manager — manages other managers AND individual workers
    vp = Manager("VP of Engineering", 150000)
    vp.add(team_lead).add(ops_lead).add(eve)

    # Display the full org chart
    print("=== Organization Chart ===")
    vp.display()

    print()

    # Salary roll-ups
    print(f"Alice's salary:          ${alice.get_salary():,.2f}")
    print(f"Sara's total salary:     ${team_lead.get_salary():,.2f}")
    print(f"Tom's total salary:      ${ops_lead.get_salary():,.2f}")
    print(f"VP's total salary:       ${vp.get_salary():,.2f}")

    print()
    print("Expected output:")
    print("=== Organization Chart ===")
    print("Manager: VP of Engineering ($150,000.00)")
    print("  Manager: Sara (Team Lead) ($80,000.00)")
    print("    Worker: Alice ($55,000.00)")
    print("    Worker: Bob ($60,000.00)")
    print("    Worker: Carol ($52,000.00)")
    print("  Manager: Tom (Ops Lead) ($85,000.00)")
    print("    Worker: Dave ($48,000.00)")
    print("    Worker: Frank ($45,000.00)")
    print("  Worker: Eve ($70,000.00)")
    print()
    print("Alice's salary:          $55,000.00")
    print("Sara's total salary:     $247,000.00")
    print("Tom's total salary:      $178,000.00")
    print("VP's total salary:       $645,000.00")
