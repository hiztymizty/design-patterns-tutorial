"""
============================================================
SOLUTION: SQL Query Builder
============================================================

WHAT THIS FILE DEMONSTRATES:
  The Builder pattern applied to building SQL query strings.

  SQL queries have many optional parts:
    SELECT columns FROM table WHERE condition ORDER BY col LIMIT n

  Not every query needs all parts. For example:
    SELECT * FROM products          (no WHERE, no ORDER BY, no LIMIT)
    SELECT name FROM users WHERE age > 18 ORDER BY name LIMIT 10

  The Builder pattern is PERFECT here because:
  1. We build the query piece by piece with clear named methods.
  2. Optional parts (WHERE, ORDER BY, LIMIT) are only added if you call them.
  3. build() assembles everything in the correct SQL order at the end.
  4. Method chaining makes the code read almost like English.

COMPARISON TO THE HOUSE BUILDER:
  House Builder  →  SQL Query Builder
  House          →  SQL string (the "Product" being built)
  HouseBuilder   →  QueryBuilder (assembles the query piece by piece)
  set_walls()    →  select() / from_table() / where() etc.
  build()        →  build() (returns the finished SQL string)
  HouseDirector  →  (no Director here — all queries are custom)

  The main difference: the Product here is a STRING, not an object.
  The Builder pattern works for building ANY complex thing step by step.

ABSTRACT BASE CLASS:
  This solution also introduces an AbstractQueryBuilder — a blueprint
  that defines WHAT methods a query builder must provide, without saying
  HOW they are implemented. This allows different builders in the future
  (e.g. MySQLQueryBuilder, PostgreSQLQueryBuilder) that produce slightly
  different SQL dialects, all sharing the same interface.
============================================================
"""

# ABC and abstractmethod let us define "blueprint" classes
# that force subclasses to implement specific methods.
from abc import ABC, abstractmethod


# ===========================================================================
# ABSTRACT BASE — defines the interface that all query builders must follow
# ===========================================================================

class AbstractQueryBuilder(ABC):
    """
    The ABSTRACT BUILDER — a blueprint (interface) for all query builders.

    This class says: "Any query builder MUST provide these methods."
    It does NOT say how to implement them — that is the concrete class's job.

    WHY bother with an abstract base here?
    If you later need a different SQL dialect (MySQL vs PostgreSQL),
    you can create MySQLQueryBuilder and PostgreSQLQueryBuilder, both
    inheriting from AbstractQueryBuilder. Code that uses
    AbstractQueryBuilder will work with EITHER without needing to change.

    NOTE FOR BEGINNERS: The *columns notation in select(*columns) means
    "accept any number of positional arguments."
    select("name", "age") → columns = ("name", "age")
    select("*")           → columns = ("*",)
    This is called "variable arguments" or "varargs."
    """

    @abstractmethod
    def select(self, *columns: str) -> "AbstractQueryBuilder":
        """Specify which columns to retrieve."""
        pass

    @abstractmethod
    def from_table(self, table: str) -> "AbstractQueryBuilder":
        """Specify which table to query from."""
        pass

    @abstractmethod
    def where(self, condition: str) -> "AbstractQueryBuilder":
        """Add a filtering condition (WHERE clause)."""
        pass

    @abstractmethod
    def order_by(self, column: str) -> "AbstractQueryBuilder":
        """Specify sorting (ORDER BY clause)."""
        pass

    @abstractmethod
    def limit(self, n: int) -> "AbstractQueryBuilder":
        """Limit the number of rows returned (LIMIT clause)."""
        pass

    @abstractmethod
    def build(self) -> str:
        """Assemble and return the final SQL string."""
        pass


# ===========================================================================
# CONCRETE BUILDER — the actual SQL query assembly logic
# ===========================================================================

class QueryBuilder(AbstractQueryBuilder):
    """
    The CONCRETE BUILDER — implements the actual step-by-step SQL assembly.

    Stores each part of the query as it is added, then assembles
    everything into a valid SQL string when build() is called.

    Every method returns 'self' for method chaining:
        QueryBuilder().select("name").from_table("users").where("age > 18").build()
    """

    def __init__(self) -> None:
        # These instance variables store each part of the query being built.
        # They start "empty" and get filled in as you call the builder methods.

        self._columns:  list[str]      = []    # columns for SELECT clause
        self._table:    str            = ""    # table name for FROM clause
        self._where:    str | None     = None  # condition for WHERE clause (optional)
        self._order_by: str | None     = None  # column for ORDER BY clause (optional)
        self._limit:    int | None     = None  # row limit for LIMIT clause (optional)

        # NOTE FOR BEGINNERS: 'str | None' means "this can be a string OR None."
        # None is Python's way of saying "nothing / not set yet."
        # We use None as the default because "" (empty string) is ambiguous —
        # it could mean "not set" or "an empty WHERE clause." None is unambiguous.

    def select(self, *columns: str) -> "QueryBuilder":
        """
        Specify the columns to retrieve.

        Usage:
            .select("name", "age")    → SELECT name, age
            .select("*")              → SELECT *

        *columns collects all arguments into a tuple, which we convert to a list.
        """
        # list(columns) converts the tuple (*args) to a mutable list
        self._columns = list(columns)
        return self  # return self for method chaining

    def from_table(self, table: str) -> "QueryBuilder":
        """
        Specify the table to query from.

        Usage: .from_table("users") → FROM users
        """
        self._table = table
        return self

    def where(self, condition: str) -> "QueryBuilder":
        """
        Add a WHERE filtering condition.

        Usage: .where("age > 18") → WHERE age > 18

        If you do not call this method, the WHERE clause is omitted entirely.
        This is the "optional step" concept of the Builder pattern in action.
        """
        self._where = condition
        return self

    def order_by(self, column: str) -> "QueryBuilder":
        """
        Add an ORDER BY sorting directive.

        Usage: .order_by("name") → ORDER BY name

        Optional — if not called, no ORDER BY clause appears in the query.
        """
        self._order_by = column
        return self

    def limit(self, n: int) -> "QueryBuilder":
        """
        Add a LIMIT clause to cap the number of rows returned.

        Usage: .limit(10) → LIMIT 10

        Optional — if not called, no LIMIT clause appears.
        """
        self._limit = n
        return self

    def build(self) -> str:
        """
        FINALIZE the query and return the complete SQL string.

        This is the "terminal" method — calling it signals "I'm done
        configuring, give me the finished product."

        ORDER MATTERS in SQL:
            SELECT columns FROM table WHERE condition ORDER BY col LIMIT n
        The builder methods can be called in ANY order, but build() always
        assembles them in the correct SQL order.

        After assembling the query, the builder RESETS its state so it
        can be reused for a completely fresh query.
        """

        # Validate that the two REQUIRED parts have been set.
        # If you call build() without select() or from_table(), raise an error.
        if not self._columns:
            raise ValueError("select() must be called before build().")
        if not self._table:
            raise ValueError("from_table() must be called before build().")

        # Build the mandatory SELECT ... FROM ... part first.
        # ", ".join(["name", "age"]) → "name, age"
        columns_str = ", ".join(self._columns)
        sql = f"SELECT {columns_str} FROM {self._table}"

        # Conditionally append optional clauses ONLY IF they were set.
        # None means "not set" — if it's None, we simply skip that clause.
        if self._where is not None:
            sql += f" WHERE {self._where}"
            # += appends to the sql string: sql = sql + " WHERE ..."

        if self._order_by is not None:
            sql += f" ORDER BY {self._order_by}"

        if self._limit is not None:
            sql += f" LIMIT {self._limit}"

        # KEY: Reset the builder's internal state after building.
        # self.__init__() calls __init__ again, re-running the setup
        # code to restore all attributes to their initial empty values.
        # This means the SAME QueryBuilder object can be used again for
        # a completely different query!
        self.__init__()

        # Return the assembled SQL string as the finished "Product."
        return sql


# ===========================================================================
# DEMO — building SQL queries step by step
# ===========================================================================

if __name__ == "__main__":

    # ------------------------------------------------------------------
    # QUERY 1: Full query with all clauses
    # SELECT name, age FROM users WHERE age > 18 ORDER BY name LIMIT 10
    # ------------------------------------------------------------------
    q1 = (QueryBuilder()           # create a fresh builder
          .select("name", "age")   # step 1: choose columns
          .from_table("users")     # step 2: choose table
          .where("age > 18")       # step 3: add filter (optional)
          .order_by("name")        # step 4: add sorting (optional)
          .limit(10)               # step 5: add row limit (optional)
          .build())                # FINAL STEP: assemble and return the SQL string

    # ------------------------------------------------------------------
    # QUERY 2: Select all columns, no optional clauses
    # SELECT * FROM products
    # ------------------------------------------------------------------
    q2 = (QueryBuilder()
          .select("*")             # "*" means "all columns"
          .from_table("products")
          # No .where(), .order_by(), or .limit() — they are omitted.
          # The Builder skips them because they stay as None.
          .build())

    # ------------------------------------------------------------------
    # QUERY 3: Filtered query, no ordering or limit
    # SELECT id, email FROM accounts WHERE active = 1
    # ------------------------------------------------------------------
    q3 = (QueryBuilder()
          .select("id", "email")
          .from_table("accounts")
          .where("active = 1")
          # No .order_by() or .limit()
          .build())

    # ------------------------------------------------------------------
    # QUERY 4: Multiple columns, ordered, limited — no WHERE filter
    # SELECT title, author, year FROM books ORDER BY year LIMIT 5
    # ------------------------------------------------------------------
    q4 = (QueryBuilder()
          .select("title", "author", "year")
          .from_table("books")
          # No .where() — we want ALL books
          .order_by("year")
          .limit(5)
          .build())

    # Print all four query results
    print("Query 1:", q1)
    print("Query 2:", q2)
    print("Query 3:", q3)
    print("Query 4:", q4)

    print()
    print("--- How it works ---")
    print("Each method stores one piece of the query and returns self.")
    print("build() stitches the parts together in the correct SQL order,")
    print("skipping optional clauses that were never set.")

    # ------------------------------------------------------------------
    # BONUS DEMO: Builder reuse
    # After .build() is called, the builder resets to a fresh state.
    # So the SAME builder object can build multiple independent queries.
    # ------------------------------------------------------------------
    qb = QueryBuilder()

    # First query using qb
    r1 = qb.select("x").from_table("a").build()
    # After build(), qb is automatically reset to a fresh state.

    # Second query using the SAME qb object
    r2 = qb.select("y").from_table("b").where("y > 0").build()
    # r1 is completely independent of r2 — they don't interfere.

    print()
    print("Reuse demo:")
    print(" r1:", r1)
    print(" r2:", r2)
    # KEY INSIGHT: r1 does NOT have the WHERE clause from r2.
    # The reset after each build() ensures complete independence.
