# tallystick

**Explainable matching for any two sets of records, in Python.** Give it two
tables that describe the same things (products in two catalogs, readings from
two sensors, a table and its migrated copy, records in two systems, parts and
the whole they add up to) and it tells you, row by row, what corresponds to
what, **why**, how sure it is, and what is left over.

- **1:1 links**, **N-to-M groups** whose totals agree within a tolerance,
  **partial links** with the open remainder, and **reversals**.
- **Unmatched rows** with the reason each one stayed unmatched and the
  closest candidates it missed.
- **Table diffs** (`ts.compare`): missing, extra and duplicated rows and every
  changed cell.
- **Readers for messy files**: title blocks, local number formats, debit and
  credit columns, totals lines, tables inside PDFs.
- About 100,000 rows in 2.5 seconds.

[![PyPI](https://img.shields.io/pypi/v/tallystick)](https://pypi.org/project/tallystick/) [![Python](https://img.shields.io/pypi/pyversions/tallystick)](https://pypi.org/project/tallystick/)

```bash
pip install tallystick              # pandas, xlsx, csv
pip install "tallystick[pdf,polars]"
pip install notchwork               # the engine alone, without pandas
```

Python 3.11+ on Linux, macOS and Windows.

📖 **Documentation:** https://jasminguberinic.github.io/tallystick-docs/

## Quick start

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JasminGuberinic/tallystick-docs/blob/main/notebooks/quickstart.ipynb)

```python
import pandas as pd
import tallystick as ts

left = pd.DataFrame({
    "reference": ["A-1001", "A-1002", "A-1003", "A-1004", "A-1005"],
    "amount":    [120.00, 75.50, 300.00, 42.00, 18.00],
    "date": pd.to_datetime(["2025-03-01", "2025-03-02", "2025-03-03",
                            "2025-03-05", "2025-03-06"]),
})
right = pd.DataFrame({
    "reference": ["A-1001", "a1002", "A-1003 part 1", "A-1003 part 2", "X-9"],
    "amount":    [120.00, 75.50, 200.00, 100.00, 9.99],
    "date": pd.to_datetime(["2025-03-02", "2025-03-04", "2025-03-04",
                            "2025-03-07", "2025-03-08"]),
})

spec = ts.Spec(
    [ts.Key("reference"), ts.Date("date", window=10)],
    measure=ts.Measure("amount", tolerance=0.01),
)
result = ts.Plan.default(spec).run(left, right)

for link in result.links:
    print(link.id, link.kind, link.left, "->", link.right, link.confidence, "|", link.reason)
# L00001 one_to_one (0,) -> (0,) high | identical reference and agreeing measure
# L00002 one_to_one (1,) -> (1,) high | equal normalised reference and agreeing measure
# L00003 group (2,) -> (2, 3) high | all related rows balance (shared reference parts: a1003, 1003); totals 300.00 vs 300.00

print(result.unmatched_left)            # leftover rows, each with its reason
ts.to_excel(result, "review.xlsx")      # summary, links, review queue, every row
```

## Use cases

| | walkthrough | notebook |
|---|---|---|
| Same products across two catalogs | [read](https://jasminguberinic.github.io/tallystick-docs/use-cases/product-catalogs/) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JasminGuberinic/tallystick-docs/blob/main/notebooks/product_catalogs.ipynb) |
| Readings from two sensors or logs | [read](https://jasminguberinic.github.io/tallystick-docs/use-cases/time-series-alignment/) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JasminGuberinic/tallystick-docs/blob/main/notebooks/sensor_alignment.ipynb) |
| Parts that add up to a whole | [read](https://jasminguberinic.github.io/tallystick-docs/use-cases/parts-that-add-up/) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JasminGuberinic/tallystick-docs/blob/main/notebooks/parts_that_add_up.ipynb) |
| Data migration check | [read](https://jasminguberinic.github.io/tallystick-docs/use-cases/data-migration-validation/) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JasminGuberinic/tallystick-docs/blob/main/notebooks/migration_check.ipynb) |
| Compared with pandas merge, Splink, recordlinkage, datacompy | [read](https://jasminguberinic.github.io/tallystick-docs/use-cases/alternatives/) | |

## Examples

Runnable scripts in [`examples/`](examples):

| example | what it shows |
|---|---|
| [`migration_check.py`](examples/migration_check.py) | did the migration lose or change anything? |
| [`orders_shipments.py`](examples/orders_shipments.py) | order lines against partial shipments |
| [`customers_two_systems.py`](examples/customers_two_systems.py) | the same customers in two systems |
| [`events_records.py`](examples/events_records.py) | log events against records by time window |
| [`ledger_bank_files.py`](examples/ledger_bank_files.py) | messy exports (title blocks, decimal commas) read as they come |
| [`open_items.py`](examples/open_items.py) | rows on one side that add up to rows on the other |
| [`recipe.yaml`](examples/recipe.yaml) | the same matching as a YAML recipe for the CLI |

## Issues and questions

Report bugs and ask questions in [Issues](https://github.com/JasminGuberinic/tallystick-docs/issues).
Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Licence

Free to use for any purpose, commercial included, and as a dependency of your
own software. Not open source: the packages ship compiled and the source is not
published. See [LICENSE](LICENSE) and the [licence FAQ](LICENSE-FAQ.md).
