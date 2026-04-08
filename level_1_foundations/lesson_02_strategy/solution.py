"""
================================================================================
SOLUTION: Sorting Strategies
================================================================================

This is the completed solution for the Strategy pattern exercise.
Compare it against your own attempt — there may be more than one valid approach!

QUICK RECAP — WHY STRATEGY HERE?
----------------------------------
Sorting is a perfect example of the Strategy pattern because:
  1. There are many different sorting ALGORITHMS (bubble sort, quicksort, etc.)
  2. They all accomplish the SAME GOAL (producing a sorted list)
  3. They have the SAME INTERFACE (take a list, return a sorted list)
  4. You might want to SWITCH between them depending on the situation
     (e.g., bubble sort for tiny lists during debugging, quicksort for real use)

Without the Strategy pattern, you'd have one DataSorter class with a big
if/elif for every algorithm. With Strategy, each algorithm is its own class,
and DataSorter stays simple forever — no matter how many algorithms you add.

HOW THIS CONNECTS TO THE PAYMENT EXAMPLE:
-------------------------------------------
  PaymentStrategy   →  SortStrategy      (the abstract interface)
  CreditCardPayment →  BubbleSortStrategy  (concrete strategy 1)
  PayPalPayment     →  QuickSortStrategy   (concrete strategy 2)
  CryptoPayment     →  ReverseSortStrategy (concrete strategy 3)
  ShoppingCart      →  DataSorter          (the Context)
  .pay(amount)      →  .sort(data)         (the method the Context calls)

The structure is IDENTICAL. Only the domain (payments vs sorting) differs.
This is what makes design patterns valuable — they're reusable solutions
that apply across completely different problem domains.

WHAT TO LOOK FOR IN THIS FILE:
--------------------------------
  - SortStrategy(ABC)     →  the contract every sort algorithm must follow
  - @abstractmethod       →  sort() must be implemented by every subclass
  - list(data) / sorted() →  copying data so the original is never modified
  - DataSorter.__init__   →  accepts a strategy at creation time
  - set_strategy()        →  swaps the strategy at any point later
  - self._strategy.sort() →  the single call that makes the pattern work
================================================================================
"""

# NOTE FOR BEGINNERS: We need ABC and abstractmethod again for the same reason
# as in the payment example: to define a contract that all sorting strategies
# must honour. Any class that inherits from SortStrategy must implement sort().
from abc import ABC, abstractmethod


# =============================================================================
# THE STRATEGY INTERFACE: SortStrategy
# =============================================================================
# This abstract class defines the ONE thing every sort strategy must do:
# accept a list called 'data' and return a new sorted list.
#
# By making sort() abstract, Python will raise a TypeError if you try to
# create an object from a subclass that forgot to implement sort().
# This catches bugs at the moment the object is created — not deep in your
# program when sort() is finally called. Early errors are much easier to fix.
# =============================================================================
class SortStrategy(ABC):
    """Base strategy interface — all sort strategies must implement this."""

    @abstractmethod
    def sort(self, data):
        """Sort and return a new sorted list (never mutate the original)."""
        # NOTE FOR BEGINNERS: 'pass' is a Python placeholder that means
        # "do nothing." We use it here because an abstract method has no
        # real body — it's just a declaration. Subclasses provide the real code.
        pass


# =============================================================================
# CONCRETE STRATEGY 1: Bubble Sort
# =============================================================================
# Bubble Sort is one of the simplest sorting algorithms to understand.
# It walks through the list repeatedly, swapping neighbouring elements that
# are out of order. After each full pass, the largest unsorted value has
# "bubbled up" to its correct final position at the end.
#
# Example with [3, 1, 2]:
#   Pass 1: compare 3,1 → swap → [1, 3, 2]
#           compare 3,2 → swap → [1, 2, 3]  ← 3 is now in its final place
#   Pass 2: compare 1,2 → no swap → [1, 2, 3]  ← done!
#
# Time complexity: O(n²) — "n squared". For 10 items, up to ~100 comparisons.
# For 1,000 items, up to ~1,000,000 comparisons. Gets slow quickly!
# But it's great for learning because the logic is easy to follow.
# =============================================================================
class BubbleSortStrategy(SortStrategy):

    def sort(self, data):
        # KEY INSIGHT: We NEVER modify the original 'data' list.
        # Instead, we make a copy with list(data). This means calling
        # sorter.sort(my_list) won't change my_list — the caller's data
        # stays exactly as it was. This is very important for user trust
        # and avoiding subtle bugs.
        result = list(data)
        n = len(result)

        # Outer loop: we need at most n passes through the list.
        for i in range(n):
            # Inner loop: on pass i, the last i elements are already sorted
            # (they've already bubbled to their final positions), so we only
            # need to scan up to index n-i-2 (comparing pairs j and j+1).
            for j in range(0, n - i - 1):
                if result[j] > result[j + 1]:
                    # These two neighbours are in the wrong order — swap them.
                    # NOTE FOR BEGINNERS: Python lets you swap two variables in
                    # one line using this syntax: a, b = b, a
                    # No temporary variable needed — Python handles it cleanly.
                    result[j], result[j + 1] = result[j + 1], result[j]

        return result


# =============================================================================
# CONCRETE STRATEGY 2: Quicksort
# =============================================================================
# Quicksort is a "divide and conquer" algorithm. The idea:
#   1. Pick one element as the "pivot"
#   2. Split the list into three groups:
#        - elements LESS than the pivot
#        - elements EQUAL to the pivot
#        - elements GREATER than the pivot
#   3. Recursively sort the "less" and "greater" groups
#   4. Combine: less + equal + greater
#
# Example with [3, 1, 2], pivot = 1 (middle element):
#   less    = [elements < 1] = []
#   equal   = [elements == 1] = [1]
#   greater = [elements > 1] = [3, 2]
#   Recurse on greater [3,2] → pivot=3 → less=[2], equal=[3], greater=[]
#                             → [2] + [3] + [] = [2, 3]
#   Combine: [] + [1] + [2, 3] = [1, 2, 3]  ← sorted!
#
# Time complexity: O(n log n) on average — MUCH faster than bubble sort
# for large lists. This is the real-world choice for production code.
#
# NOTE FOR BEGINNERS: "Recursion" means a function that calls ITSELF.
# sort() calls sort() on smaller and smaller pieces of the list until
# it reaches the base case (a list of 0 or 1 elements is already sorted).
# =============================================================================
class QuickSortStrategy(SortStrategy):

    def sort(self, data):
        # BASE CASE: A list with 0 or 1 elements is already sorted by definition.
        # This stops the recursion from continuing forever.
        # list(data) makes a copy so we consistently return a new list.
        if len(data) <= 1:
            return list(data)

        # Pick the middle element as the pivot.
        # len(data) // 2 is integer division — for a list of 7 items,
        # that's index 3 (the middle). Using the middle element (rather than
        # the first or last) avoids worst-case performance on already-sorted lists.
        pivot = data[len(data) // 2]

        # Partition the list into three groups using list comprehensions.
        # NOTE FOR BEGINNERS: [x for x in data if condition] is a
        # "list comprehension" — a compact loop that builds a new list.
        # It reads almost like plain English: "x for each x in data where ..."
        less    = [x for x in data if x < pivot]   # elements smaller than pivot
        equal   = [x for x in data if x == pivot]  # elements equal to pivot
        greater = [x for x in data if x > pivot]   # elements larger than pivot

        # Recursively sort the less and greater partitions, then join everything.
        # '+' on lists concatenates them (appends one list after another).
        return self.sort(less) + equal + self.sort(greater)


# =============================================================================
# CONCRETE STRATEGY 3: Reverse Sort
# =============================================================================
# The simplest strategy of the three. It uses Python's built-in sorted()
# function with reverse=True to produce a descending-order list.
#
# This strategy shows an important point: not every Strategy has to be complex!
# Some strategies are just thin wrappers around existing tools. The value is in
# having a consistent interface (sort(data)) so DataSorter can treat all three
# strategies the same way.
# =============================================================================
class ReverseSortStrategy(SortStrategy):

    def sort(self, data):
        # sorted() is Python's built-in sort function.
        # It ALWAYS returns a NEW list (never modifies the original), so
        # we don't need to make a manual copy here.
        # reverse=True means largest values come first.
        #
        # NOTE FOR BEGINNERS: sorted(data) returns ascending order [1, 2, 3].
        # sorted(data, reverse=True) returns descending order [3, 2, 1].
        return sorted(data, reverse=True)


# =============================================================================
# THE CONTEXT: DataSorter
# =============================================================================
# DataSorter is the class that USES a sort strategy.
# It holds a reference to the current strategy and delegates all
# actual sorting work to it via self._strategy.sort(data).
#
# KEY INSIGHT: DataSorter has ZERO knowledge of bubble sort, quicksort,
# or reverse sort. It only knows about the SortStrategy interface (the
# abstract class). This is called "programming to an interface" and it's
# one of the most important principles in software design.
#
# WHY IS THIS GOOD?
# You could add a MergeSortStrategy, HeapSortStrategy, or TimSortStrategy
# tomorrow and DataSorter would work with them instantly — no changes needed.
# =============================================================================
class DataSorter:
    """
    The Context.

    Holds a reference to a SortStrategy and delegates all sorting to it.
    DataSorter doesn't know or care which algorithm is being used — it just
    calls strategy.sort() and returns the result.
    """

    def __init__(self, strategy: SortStrategy):
        # Store the initial strategy when the DataSorter is created.
        # The caller MUST provide a strategy at construction time.
        #
        # NOTE FOR BEGINNERS: 'strategy: SortStrategy' is a type hint.
        # It tells readers (and IDEs) that 'strategy' should be an object
        # that implements the SortStrategy interface. Python doesn't enforce
        # this — it's for documentation and editor assistance.
        #
        # This differs from ShoppingCart (lesson 2 example), which started
        # with _payment_strategy = None and required a separate call to
        # set_payment_strategy(). Both approaches are valid — it depends on
        # whether the Context makes sense without a strategy from the start.
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy):
        # Swap to a different sorting strategy at any time.
        # This is the runtime-swapping superpower of the Strategy pattern.
        # The same DataSorter object can sort with bubble sort first, then
        # quicksort, then reverse — just by calling set_strategy() in between.
        self._strategy = strategy

    def sort(self, data):
        # Delegate the sorting work entirely to the current strategy.
        # DataSorter doesn't implement sorting logic itself — it just passes
        # the data along to whichever strategy is currently plugged in.
        #
        # This one line is what makes the whole pattern work.
        return self._strategy.sort(data)


# =============================================================================
# TEST / DEMO
# =============================================================================
if __name__ == "__main__":
    data = [64, 34, 25, 12, 22, 11, 90]

    # Show the original data before any sorting.
    print(f"Original:     {data}")

    # -------------------------------------------------------------------------
    # Create a DataSorter with BubbleSort as the initial strategy.
    # sorter.sort(data) calls BubbleSortStrategy.sort(data) internally.
    # -------------------------------------------------------------------------
    sorter = DataSorter(BubbleSortStrategy())
    print(f"Bubble Sort:  {sorter.sort(data)}")

    # -------------------------------------------------------------------------
    # Swap to QuickSort — same sorter object, different algorithm.
    # Produces the same sorted result, but via a completely different process.
    # -------------------------------------------------------------------------
    sorter.set_strategy(QuickSortStrategy())
    print(f"Quick Sort:   {sorter.sort(data)}")

    # -------------------------------------------------------------------------
    # Swap to ReverseSort — produces descending order instead.
    # Once again: zero changes to DataSorter, just a new strategy plugged in.
    # -------------------------------------------------------------------------
    sorter.set_strategy(ReverseSortStrategy())
    print(f"Reverse Sort: {sorter.sort(data)}")

    # -------------------------------------------------------------------------
    # KEY INSIGHT: The original 'data' list is completely unchanged after ALL
    # three sorts. Every strategy made its own internal copy before sorting.
    # This is good practice — functions/methods should not silently modify
    # data that was passed in to them (the "no side effects" principle).
    # -------------------------------------------------------------------------
    print(f"\nOriginal after all sorts: {data}  <-- unchanged!")
