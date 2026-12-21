"""Order lines against shipments: which shipments delivered which line, and what is still open.

A line can ship in one go, in several parts, or only partly. Shipments name
the order in free text (``"SO-1001 / part 2"``), the SKU must agree, and a
shipment never comes before the order. Quantities are the measure, compared
exactly.

Run: python examples/orders_shipments.py
"""

from __future__ import annotations

import pandas as pd

import tallystick as ts


def build_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Order lines and shipments for five orders."""
    lines = pd.DataFrame(
        {
            "line_id": ["L1", "L2", "L3", "L4", "L5", "L6"],
            "order_no": ["SO-1001", "SO-1001", "SO-1002", "SO-1003", "SO-1004", "SO-1005"],
            "sku": ["CHAIR-01", "DESK-07", "LAMP-03", "SHELF-02", "CHAIR-01", "RUG-11"],
            "qty": [4, 1, 10, 6, 12, 2],
            "ordered": pd.to_datetime(
                ["2025-03-01", "2025-03-01", "2025-03-03", "2025-03-04", "2025-03-05", "2025-03-06"]
            ),
        }
    )
    shipments = pd.DataFrame(
        {
            "shipment_id": ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"],
            "reference": [
                "SO-1001",
                "SO-1001",
                "SO-1002 part 1",
                "SO-1002 part 2",
                "SO-1003",
                "SO-1004 / 1",
                "SO-1004 / 2",
                "SO-1009",
            ],
            "sku": [
                "chair-01",
                "DESK-07",
                "LAMP-03",
                "LAMP-03",
                "SHELF-02",
                "CHAIR-01",
                "CHAIR-01",
                "RUG-11",
            ],
            "shipped_qty": [4, 1, 6, 4, 6, 5, 4, 2],
            "shipped": pd.to_datetime(
                [
                    "2025-03-02",
                    "2025-03-04",
                    "2025-03-05",
                    "2025-03-12",
                    "2025-03-01",  # before the order: cannot belong to SO-1003
                    "2025-03-07",
                    "2025-03-09",
                    "2025-03-08",
                ]
            ),
        }
    )
    return lines, shipments


def main() -> None:
    lines, shipments = build_data()
    spec = ts.Spec(
        [
            ts.Key(name="order", left="order_no", right="reference"),
            ts.Category("sku", required=True),
            ts.Date(name="when", left="ordered", right="shipped", window=30, direction="forward"),
        ],
        measure=ts.Measure(left="qty", right="shipped_qty", tolerance=0),
        left_id="line_id",
        right_id="shipment_id",
    )
    plan = (
        ts.Plan(spec)
        .exact()  # one shipment delivers the whole line
        .groups(relate_on="order", require="sku")  # a line delivered in several shipments
        .partial(relate_on="order", require="sku", covered_side="right")  # short shipped
        .assign(block_on="order")  # whatever is left, among rows naming the same order
    )
    result = plan.run(lines, shipments)

    print(result.summary())
    print()
    for link in result.links:
        line = f"{link.id} {link.left} <- {link.right}  {link.kind:<10} {link.stage}"
        if link.residual is not None:
            line += f"  (open quantity {link.residual:g})"
        print(line)
    print()
    for label in result.unmatched_left["line_id"]:
        print(result.explain_unmatched("left", label))
    print()
    print(result.explain("L00004"))
    print()
    print("why the open lines did not link to their closest shipment:")
    near = result.near_misses("left", k=1)
    print(near[["row", "candidate", "blocked_by"]].to_string(index=False))


if __name__ == "__main__":
    main()
