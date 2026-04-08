"""
Exercise: Sorting Strategies

Your task: Implement a DataSorter that can use different sorting strategies.
The sorter should be able to switch between strategies at runtime.

Strategies to implement:
1. BubbleSortStrategy — simple bubble sort
2. QuickSortStrategy — quicksort algorithm
3. ReverseSortStrategy — sort in descending order

Follow the TODO comments!
"""

from abc import ABC, abstractmethod


class SortStrategy(ABC):
    """Base strategy interface."""

    @abstractmethod
    def sort(self, data):
        """Sort and return a new sorted list."""
        pass


class BubbleSortStrategy(SortStrategy):
    # TODO 1: Implement bubble sort
    # - Create a copy of the data list
    # - Use nested loops to compare adjacent elements and swap if needed
    # - Return the sorted copy
    # Hint: for i in range(len(data)), for j in range(0, len(data)-i-1)
    pass


class QuickSortStrategy(SortStrategy):
    # TODO 2: Implement quicksort
    # - If list has 0 or 1 elements, return it
    # - Pick a pivot (middle element works well)
    # - Split into: elements < pivot, elements == pivot, elements > pivot
    # - Recursively sort the less and greater lists
    # - Return less + equal + greater
    pass


class ReverseSortStrategy(SortStrategy):
    # TODO 3: Implement reverse sort (descending order)
    # - Use Python's built-in sorted() with reverse=True
    pass


class DataSorter:
    # TODO 4: Implement the context class
    # - __init__: accept a SortStrategy and store it
    # - set_strategy: change the strategy
    # - sort: delegate to the strategy's sort method and return result
    pass


# Test your implementation:
if __name__ == "__main__":
    data = [64, 34, 25, 12, 22, 11, 90]
    print(f"Original: {data}")

    sorter = DataSorter(BubbleSortStrategy())
    print(f"Bubble Sort: {sorter.sort(data)}")

    sorter.set_strategy(QuickSortStrategy())
    print(f"Quick Sort: {sorter.sort(data)}")

    sorter.set_strategy(ReverseSortStrategy())
    print(f"Reverse Sort: {sorter.sort(data)}")
