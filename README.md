# Reusable validators with Python descriptors

Define a validation rule once and reuse it across Python attributes.
The examples show how descriptors enforce the rule on assignment.

## What this does and why

Suppose every attribute of a class must be positive. The usual answer is
properties, but properties scale badly: 1 attribute needs 1 getter + 1
setter; 5 attributes need 5 of each, all nearly identical (the getters are
bare `return`s, the setters repeat the same validation). It's redundant
code that grows linearly with your class.

**Descriptors** fix this once. A descriptor is an object that manages access
to an attribute of another class via three hooks:

- `__set_name__(self, owner, name)` — runs when the descriptor is assigned
  to a class attribute, letting it remember which attribute it guards;
- `__set__(self, instance, value)` — runs on *every* assignment, including
  the ones inside `__init__`, so objects can never be constructed in an
  invalid state; validation lives here, in exactly one place;
- `__get__(self, instance, owner)` — runs on attribute access and returns
  the stored value from the instance's `__dict__`.

Declare the rule once (`Positive()`, `Bounded(0, 90)`), then guard any
number of attributes with one line each:

```python
class Stock:
    price = Positive()
    quantity = Positive()
    discount_pct = Bounded(0.0, 90.0)
```

The script demonstrates both approaches side by side, proves that invalid
construction *and* invalid assignment raise errors, and counts the lines of
code each approach costs per attribute.

![Reusable validators with Python descriptors · Architecture and data flow](docs/architecture.svg)

## Code map

| File | Responsibility |
| --- | --- |
| `main.py` | Everything: the property-based baseline, the `Positive` and `Bounded` descriptors, the descriptor-backed `Stock` class, and a self-checking demo (`expect_error` asserts each invalid case is rejected). |
| `requirements.txt` | Standard library only. |

## Run it

```bash
python main.py   # no dependencies
```

Expected output: valid creation and updates succeed; four invalid cases are
"correctly rejected" with descriptive messages; the line-count comparison
shows descriptors staying flat while properties grow per attribute.

## Further reading

- Official descriptor how-to guide:
  https://docs.python.org/3/howto/descriptor.html
