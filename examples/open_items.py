"""Open items: bills issued against the transfers received for them.

The one finance example. References are written differently on each side
(``INV-2025-0042`` vs ``inv 2025/42``), one bill is paid in two parts, one
transfer pays two bills at once, one bill was issued and then cancelled, and
one transfer has no reference at all. ``Plan.default`` builds the usual
cascade of stages for a key + amount + date spec.

Run: python examples/open_items.py
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd

import tallystick as ts


def build_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Issued bills (left) and received transfers (right)."""
    issued = pd.DataFrame(
        {
            "reference": [
                "INV-2025-0041",
                "INV-2025-0042",
                "INV-2025-0043",
                "INV-2025-0044",
                "INV-2025-0045",
                "INV-2025-0046",
                "INV-2025-0046",
                "INV-2025-0047",
            ],
            "amount": [120.00, 980.50, 300.00, 45.90, 1200.00, 75.00, -75.00, 610.00],
            "date": pd.to_datetime(
                [
                    "2025-01-03",
                    "2025-01-05",
                    "2025-01-06",
                    "2025-01-06",
                    "2025-01-08",
                    "2025-01-09",
                    "2025-01-10",
                    "2025-01-12",
                ]
            ),
        }
    )
    received = pd.DataFrame(
        {
            "reference": [
                "INV-2025-0041",
                "inv 2025/42",
                "2025-0043 and 2025-0044",
                "INV-2025-0045 part 1",
                "INV-2025-0045 part 2",
                "",
            ],
            "amount": [120.00, 980.50, 345.90, 700.00, 500.00, 610.00],
            "date": pd.to_datetime(
                ["2025-01-04", "2025-01-09", "2025-01-10", "2025-01-11", "2025-01-15", "2025-01-14"]
            ),
        }
    )
    return issued, received


def main() -> None:
    issued, received = build_data()
    spec = ts.Spec(
        [ts.Key("reference", also=[ts.digits_only(min_len=4)]), ts.Date("date", window=10)],
        measure=ts.Measure("amount", tolerance=0.01),
    )
    result = ts.Plan.default(spec).run(issued, received)

    print(result.summary())
    print()
    print(result.balance)
    print()
    for link in result.links:
        print(f"{link.id} {link.kind:<10} {link.stage:<28} left {link.left} right {link.right}")
    print()
    if result.review:
        print(result.explain(result.review[0].id))
        print()
    print(result.explain(result.groups[0].id))

    out_dir = Path(tempfile.mkdtemp(prefix="open_items_"))
    workbook = result.write(out_dir / "open_items.xlsx")
    print(f"\nreview workbook written to {workbook}")


if __name__ == "__main__":
    main()
