"""Python descriptors: attribute validation without getter/setter sprawl.

Problem: enforcing "all attributes must be positive" with properties means
one getter + one setter *per attribute*, nearly identical code repeated
each time — and property setters do run in ``__init__`` only if you assign
through the property, which is easy to get wrong.

Descriptors solve this once. A descriptor is an object implementing
``__get__`` / ``__set__`` / ``__set_name__`` that manages access to an
attribute of the *owning* class:

* ``__set_name__(self, owner, name)`` — called when the descriptor is
  assigned to a class attribute; it records which attribute it guards.
* ``__set__(self, instance, value)``  — called on every assignment
  (including inside ``__init__``); the single place for validation.
* ``__get__(self, instance, owner)``  — called on attribute access.

Run this file to see the property-based version and the descriptor-based
version enforce the same rules, and count how much code each one needs.
"""

from __future__ import annotations

import inspect


# --------------------------------------------------------------------- #
# 1) The property-based approach: scales linearly with attributes
# --------------------------------------------------------------------- #
class StockWithProperties:
    """Two attributes -> two getters + two setters, mostly copy-paste."""

    def __init__(self, price: float, quantity: int):
        self.price = price          # goes through the setters, luckily
        self.quantity = quantity

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value <= 0:
            raise ValueError("price must be positive")
        self._price = value

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if value <= 0:
            raise ValueError("quantity must be positive")
        self._quantity = value


# --------------------------------------------------------------------- #
# 2) Descriptors: write the rule once, reuse it everywhere
# --------------------------------------------------------------------- #
class Positive:
    """Reusable descriptor enforcing value > 0 on any attribute."""

    def __set_name__(self, owner, name):
        # Remember which attribute we guard; store under a private key.
        self.name = name

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError(f"{self.name} must be positive, got {value!r}")
        instance.__dict__[self.name] = value

    def __get__(self, instance, owner):
        if instance is None:           # accessed on the class itself
            return self
        return instance.__dict__[self.name]


class Bounded:
    """Descriptors take parameters too: enforce low <= value <= high."""

    def __init__(self, low, high):
        self.low, self.high = low, high

    def __set_name__(self, owner, name):
        self.name = name

    def __set__(self, instance, value):
        if not (self.low <= value <= self.high):
            raise ValueError(
                f"{self.name} must be in [{self.low}, {self.high}], "
                f"got {value!r}")
        instance.__dict__[self.name] = value

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__[self.name]


class Stock:
    """Three validated attributes, zero getters/setters."""

    price = Positive()
    quantity = Positive()
    discount_pct = Bounded(0.0, 90.0)

    def __init__(self, price, quantity, discount_pct=0.0):
        # These plain assignments invoke Positive.__set__ / Bounded.__set__,
        # so objects can never be *created* in an invalid state either.
        self.price = price
        self.quantity = quantity
        self.discount_pct = discount_pct

    def __repr__(self):
        return (f"Stock(price={self.price}, quantity={self.quantity}, "
                f"discount_pct={self.discount_pct})")


# --------------------------------------------------------------------- #
# Demo
# --------------------------------------------------------------------- #
def expect_error(label: str, fn) -> None:
    try:
        fn()
    except ValueError as exc:
        print(f"  {label}: correctly rejected -> {exc}")
    else:
        raise AssertionError(f"{label}: invalid value was accepted!")


def main() -> None:
    print("== Descriptor-backed Stock ==")
    s = Stock(price=101.5, quantity=20)
    print(f"  created {s}")

    s.price = 111.0
    print(f"  updated price -> {s.price}")

    expect_error("assignment  (price = -3)", lambda: setattr(s, "price", -3))
    expect_error("assignment  (quantity = 0)",
                 lambda: setattr(s, "quantity", 0))
    expect_error("assignment  (discount_pct = 95)",
                 lambda: setattr(s, "discount_pct", 95))
    expect_error("construction (quantity = -1)",
                 lambda: Stock(price=10, quantity=-1))

    print("\n== Property-based version behaves the same... ==")
    expect_error("assignment  (price = -3)",
                 lambda: setattr(StockWithProperties(10, 1), "price", -3))

    print("\n== ...but costs more code per attribute ==")
    prop_lines = len(inspect.getsource(StockWithProperties).splitlines())
    desc_lines = len(inspect.getsource(Stock).splitlines())
    print(f"  StockWithProperties (2 attributes): {prop_lines} lines")
    print(f"  Stock via descriptors (3 attributes): {desc_lines} lines")
    print("  Each extra property needs a new getter+setter pair; each extra")
    print("  descriptor-guarded attribute needs exactly one line.")


if __name__ == "__main__":
    main()
