"""
============================================================
SOLUTION: Organization Hierarchy with the Composite Pattern
============================================================

WHAT THIS FILE DEMONSTRATES:
  The Composite pattern applied to a COMPANY ORG CHART.

  A company has a VP at the top. Under the VP are Managers.
  Under each Manager are Workers (individual contributors) OR
  even other Managers (middle management)!

  This is a TREE structure — exactly like a menu or a file system.

  REAL-WORLD ANALOGY (this time: org chart):
    VP of Engineering
    ├── Sara (Team Lead / Manager)     ← a Composite
    │   ├── Alice (Worker)             ← a Leaf
    │   ├── Bob   (Worker)             ← a Leaf
    │   └── Carol (Worker)             ← a Leaf
    ├── Tom (Ops Lead / Manager)       ← a Composite
    │   ├── Dave  (Worker)             ← a Leaf
    │   └── Frank (Worker)             ← a Leaf
    └── Eve   (Worker)                 ← a Leaf (reports directly to VP)

  THE KEY QUESTION this pattern answers:
    "What is the total salary cost of Sara's whole team?"
    "What is the total salary cost under the VP?"
    "What is Alice's salary?"

  All three questions are answered by the SAME method call: get_salary().
  Whether you call it on a Worker, a Manager, or the VP — it just works.

HOW IT RELATES TO THE MENU EXAMPLE:
  Menu Example       →  Org Chart Example
  MenuComponent      →  Employee       (shared interface / blueprint)
  MenuItem           →  Worker         (leaf — no subordinates)
  MenuCategory       →  Manager        (composite — has subordinates)
  get_total_price()  →  get_salary()   (recursive sum up the tree)
  display()          →  display()      (recursive print of the tree)
============================================================
"""

# We need ABC and abstractmethod to create our "blueprint" base class.
from abc import ABC, abstractmethod


# ===========================================================================
# ABSTRACT BASE — the shared interface (blueprint) for all employees
# ===========================================================================

class Employee(ABC):
    """
    The COMPONENT — the shared blueprint that both Worker and Manager
    must implement.

    By making both Worker and Manager implement this same interface,
    we can write code that works on ANY employee, whether they have
    subordinates or not.

    NOTE FOR BEGINNERS: This class is "abstract" — you cannot create
    an Employee object directly. You can only create Worker or Manager
    objects (which are concrete implementations of this blueprint).
    Try Employee("Alice", 50000) and Python will raise a TypeError!
    """

    @abstractmethod
    def get_name(self) -> str:
        """Return this employee's name."""
        pass
        # NOTE FOR BEGINNERS: 'pass' is a placeholder that does nothing.
        # In abstract methods, the body doesn't matter — subclasses must
        # override this with their own real implementation.

    @abstractmethod
    def get_salary(self) -> float:
        """
        Return the total salary cost for this employee.

        For a Worker: just their own salary.
        For a Manager: their salary PLUS the total salaries of all subordinates
        (which may themselves be Managers with more subordinates — recursion!).
        """
        pass

    @abstractmethod
    def display(self, indent: int = 0) -> None:
        """
        Print this employee and all their subordinates, indented.

        For a Worker: print one line.
        For a Manager: print their line, then recurse into subordinates.
        """
        pass


# ===========================================================================
# LEAF — Worker: an individual contributor with no subordinates
# ===========================================================================

class Worker(Employee):
    """
    A LEAF node: an individual contributor with a fixed salary.

    Workers have NO subordinates, so:
    - get_salary() just returns their own salary.
    - display() just prints their own line.
    There is nothing to recurse into — this is the BASE CASE of the recursion.

    In the org chart: Alice, Bob, Carol, Dave, Eve, Frank are all Workers.
    """

    def __init__(self, name: str, salary: float) -> None:
        # We use an underscore prefix here to signal these attributes
        # are "private" — accessed through get_name() and get_salary()
        # methods rather than directly.
        self._name   = name
        self._salary = salary

    def get_name(self) -> str:
        # Simply return the stored name.
        return self._name

    def get_salary(self) -> float:
        """
        LEAF CASE: A Worker's total salary IS just their own salary.
        No subordinates = nothing to add up.

        This is the BASE CASE that stops the recursion.
        """
        return self._salary

    def display(self, indent: int = 0) -> None:
        """
        Print this worker's info, indented by 'indent' spaces.

        :,.2f formats the salary with commas and 2 decimal places:
          55000 becomes "55,000.00"
        """
        prefix = " " * indent
        print(f"{prefix}Worker: {self._name} (${self._salary:,.2f})")


# ===========================================================================
# COMPOSITE — Manager: has a salary AND manages subordinates
# ===========================================================================

class Manager(Employee):
    """
    A COMPOSITE node: a manager who has their own salary AND manages
    a list of subordinates (who can be Workers OR other Managers).

    KEY INSIGHT: The subordinates list is typed as List[Employee] — not
    List[Worker] or List[Manager]. This means we can mix and match!
    A Manager can have some Workers and some other Managers reporting to them.

    This is what makes the Composite pattern so flexible.
    """

    def __init__(self, name: str, salary: float) -> None:
        self._name         = name
        self._salary       = salary

        # This list holds the direct reports of this manager.
        # It can contain Worker objects, Manager objects, or both.
        self._subordinates: list[Employee] = []

    def get_name(self) -> str:
        return self._name

    def add(self, employee: Employee) -> "Manager":
        """
        Add a direct report (a Worker or another Manager) to this manager.

        Returns 'self' to enable method chaining:
            team_lead.add(alice).add(bob).add(carol)
        Each .add() returns the manager, so you can call .add() again immediately.
        """
        self._subordinates.append(employee)
        return self  # KEY: returning self enables the chaining syntax

    def remove(self, employee: Employee) -> None:
        """
        Remove a direct report. Useful when someone transfers teams
        or leaves the company.
        """
        self._subordinates.remove(employee)

    def get_salary(self) -> float:
        """
        COMPOSITE CASE: A Manager's total salary cost is:
            their own salary + sum of ALL their subordinates' total salaries.

        KEY INSIGHT — RECURSION:
        When we call e.get_salary() on a subordinate, if that subordinate
        is a Manager (not a Worker), THAT Manager's get_salary() will in
        turn add up ITS subordinates' salaries... and so on down the tree.

        The recursion stops when we reach Worker nodes (the base case).

        Example:
          VP.get_salary()
            → adds VP's own salary (150,000)
            → calls team_lead.get_salary()
                → adds Sara's salary (80,000)
                → calls alice.get_salary() → 55,000  (base case)
                → calls bob.get_salary()   → 60,000  (base case)
                → calls carol.get_salary() → 52,000  (base case)
                → returns 80,000 + 55,000 + 60,000 + 52,000 = 247,000
            → calls ops_lead.get_salary() → similarly adds up Tom's team
            → calls eve.get_salary()  → 70,000 (base case)
            → returns grand total
        """
        # Sum up all subordinates' total salaries recursively
        subordinate_total = sum(e.get_salary() for e in self._subordinates)
        # Add the manager's own salary to their team's total
        return self._salary + subordinate_total

    def display(self, indent: int = 0) -> None:
        """
        Print this manager's info, then display all their subordinates
        (indented further to show the hierarchy).

        RECURSION: for child in self._subordinates calls child.display().
        If that child is a Manager, THAT Manager will display its own
        subordinates too. This cascades down the entire tree.
        """
        prefix = " " * indent
        # :,.2f → format number with commas (1000 → 1,000) and 2 decimal places
        print(f"{prefix}Manager: {self._name} (${self._salary:,.2f})")

        # Display each subordinate, indented 2 MORE spaces than this manager.
        # This is what creates the visual "tree" indentation in the output.
        for subordinate in self._subordinates:
            subordinate.display(indent + 2)
            # If 'subordinate' is a Worker → displays one line (stops there)
            # If 'subordinate' is a Manager → displays their line, THEN
            #   recursively displays THEIR subordinates too


# ===========================================================================
# DEMO — see the org chart in action
# ===========================================================================

if __name__ == "__main__":

    # ------------------------------------------------------------------
    # Build the LEAF nodes — individual contributors (Workers)
    # These have no subordinates. They are the "bottom" of our tree.
    # ------------------------------------------------------------------
    alice   = Worker("Alice",   55000)
    bob     = Worker("Bob",     60000)
    carol   = Worker("Carol",   52000)
    dave    = Worker("Dave",    48000)
    eve     = Worker("Eve",     70000)  # reports directly to VP
    frank   = Worker("Frank",   45000)

    # ------------------------------------------------------------------
    # Build MID-LEVEL managers (Composite nodes).
    # Each manager is a Composite: they have their own salary AND
    # hold a list of direct reports.
    # ------------------------------------------------------------------

    # Sara manages Alice, Bob, and Carol.
    # Method chaining: .add() returns the manager so we can chain calls.
    team_lead = Manager("Sara (Team Lead)", 80000)
    team_lead.add(alice).add(bob).add(carol)
    # team_lead's subordinates list now contains: [alice, bob, carol]

    # Tom manages Dave and Frank.
    ops_lead = Manager("Tom (Ops Lead)", 85000)
    ops_lead.add(dave).add(frank)

    # ------------------------------------------------------------------
    # Build the TOP-LEVEL manager (also a Composite node).
    # The VP manages other Managers AND one individual Worker (Eve).
    # KEY INSIGHT: The VP's subordinates list mixes Manager objects
    # and Worker objects — and that's totally fine because they all
    # implement the same Employee interface!
    # ------------------------------------------------------------------
    vp = Manager("VP of Engineering", 150000)
    vp.add(team_lead)  # adding a MANAGER as a subordinate
    vp.add(ops_lead)   # adding another MANAGER as a subordinate
    vp.add(eve)        # adding a WORKER directly (she reports to VP)

    # ------------------------------------------------------------------
    # Display the full org chart with ONE call to display().
    # This triggers a cascade of recursive display() calls through the tree.
    # ------------------------------------------------------------------
    print("=== Organization Chart ===")
    vp.display()
    # OUTPUT (roughly):
    #   Manager: VP of Engineering ($150,000.00)
    #     Manager: Sara (Team Lead) ($80,000.00)
    #       Worker: Alice ($55,000.00)
    #       Worker: Bob ($60,000.00)
    #       Worker: Carol ($52,000.00)
    #     Manager: Tom (Ops Lead) ($85,000.00)
    #       Worker: Dave ($48,000.00)
    #       Worker: Frank ($45,000.00)
    #     Worker: Eve ($70,000.00)

    print()

    # ------------------------------------------------------------------
    # Salary roll-ups — the SAME get_salary() method on different levels.
    # This is the payoff of the Composite pattern!
    # ------------------------------------------------------------------

    # Calling on a LEAF (Worker) — returns just that worker's salary
    print(f"Alice's salary:          ${alice.get_salary():,.2f}")
    # → $55,000.00 (just Alice's own salary, no subordinates)

    # Calling on a MID-LEVEL COMPOSITE (Manager) — includes the whole team
    print(f"Sara's total salary:     ${team_lead.get_salary():,.2f}")
    # → $247,000.00 = Sara (80k) + Alice (55k) + Bob (60k) + Carol (52k)

    print(f"Tom's total salary:      ${ops_lead.get_salary():,.2f}")
    # → $178,000.00 = Tom (85k) + Dave (48k) + Frank (45k)

    # Calling on the ROOT COMPOSITE — includes EVERYONE in the whole company
    print(f"VP's total salary:       ${vp.get_salary():,.2f}")
    # → $605,000.00 = 150k + 247k + 178k + 70k (Eve) = total company cost

    print()
    print("--- Why this works ---")
    print("Both Worker and Manager implement the same Employee interface.")
    print("The VP's get_salary() calls get_salary() on each subordinate;")
    print("Sara's get_salary() does the same for her team — no type checks,")
    print("no special cases. Pure polymorphic recursion.")
    # "Polymorphic" means "many forms" — the same method call behaves
    # differently depending on the type of object it is called on.
    # Worker's get_salary() → returns own salary (simple)
    # Manager's get_salary() → returns own salary + subordinates (recursive)
    # The CALLER doesn't need to know which type it has!
