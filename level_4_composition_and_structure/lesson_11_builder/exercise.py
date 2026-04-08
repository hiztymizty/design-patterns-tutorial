"""
CHALLENGE: SQL Query Builder
=============================
Build a QueryBuilder that constructs SQL SELECT statements step by step.

Rules:
- select(*columns)    : specify which columns to retrieve
                        select("name", "age")  ->  SELECT name, age
                        select("*")            ->  SELECT *
- from_table(table)   : specify the table name
- where(condition)    : add a WHERE clause (one condition string)
- order_by(column)    : add an ORDER BY clause
- limit(n)            : add a LIMIT clause
- build()             : return the complete SQL string

Clause ordering in the output string must always be:
  SELECT ... FROM ... [WHERE ...] [ORDER BY ...] [LIMIT ...]

Optional clauses (where, order_by, limit) are omitted when not set.
All methods except build() must return self to support chaining.
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Abstract base (optional — include for good practice)
# ---------------------------------------------------------------------------

class AbstractQueryBuilder(ABC):

    @abstractmethod
    def select(self, *columns: str) -> "AbstractQueryBuilder":
        pass

    @abstractmethod
    def from_table(self, table: str) -> "AbstractQueryBuilder":
        pass

    @abstractmethod
    def where(self, condition: str) -> "AbstractQueryBuilder":
        pass

    @abstractmethod
    def order_by(self, column: str) -> "AbstractQueryBuilder":
        pass

    @abstractmethod
    def limit(self, n: int) -> "AbstractQueryBuilder":
        pass

    @abstractmethod
    def build(self) -> str:
        pass


# ---------------------------------------------------------------------------
# Concrete builder
# ---------------------------------------------------------------------------

class QueryBuilder(AbstractQueryBuilder):
    pass


# ---------------------------------------------------------------------------
# Test block — do not modify below this line
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    # Query 1: Full query with all clauses
    q1 = (QueryBuilder()
          .select("name", "age")
          .from_table("users")
          .where("age > 18")
          .order_by("name")
          .limit(10)
          .build())

    # Query 2: Select all, no optional clauses
    q2 = (QueryBuilder()
          .select("*")
          .from_table("products")
          .build())

    # Query 3: Filtered, no ordering or limit
    q3 = (QueryBuilder()
          .select("id", "email")
          .from_table("accounts")
          .where("active = 1")
          .build())

    # Query 4: Multiple columns, ordered, limited — no where
    q4 = (QueryBuilder()
          .select("title", "author", "year")
          .from_table("books")
          .order_by("year")
          .limit(5)
          .build())

    print("Query 1:", q1)
    print("Query 2:", q2)
    print("Query 3:", q3)
    print("Query 4:", q4)

    print()
    print("Expected:")
    print("Query 1: SELECT name, age FROM users WHERE age > 18 ORDER BY name LIMIT 10")
    print("Query 2: SELECT * FROM products")
    print("Query 3: SELECT id, email FROM accounts WHERE active = 1")
    print("Query 4: SELECT title, author, year FROM books ORDER BY year LIMIT 5")
