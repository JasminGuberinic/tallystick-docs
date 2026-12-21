"""A table copied into a new system: what is missing, extra, duplicated or changed?

The target was produced by a migration that changed the formats on purpose:
ids became ``ACC-00000123``, names are upper case, the balance is stored in
cents, dates are ``dd/mm/yyyy`` text and status codes became words. None of
that is a change. The real changes, the rows that were lost, the rows that
appeared and the rows copied twice are what the check has to find.

Run: python examples/migration_check.py
"""

from __future__ import annotations

import warnings

import pandas as pd

import tallystick as ts


def build_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """A source table and its migrated copy, with a few planted differences."""
    source = pd.DataFrame(
        {
            "id": [101, 102, 103, 104, 105, 106],
            "holder": ["Ana Ruiz", "Ben Okafor", "Chen Li", "Dora Weiss", "Eli Haddad", "Fay Moss"],
            "balance": [1520.40, 89.99, 0.00, 12000.00, 455.10, 73.25],
            "opened": pd.to_datetime(
                ["2019-03-01", "2020-07-15", "2021-01-31", "2018-11-02", "2022-05-20", "2023-02-14"]
            ),
            "status": ["A", "A", "C", "A", "S", "A"],
        }
    )
    target = pd.DataFrame(
        {
            "ACCT_NO": [
                "ACC-00000101",
                "ACC-00000102",
                "ACC-00000103",
                "ACC-00000104",
                "ACC-00000104",  # copied twice
                "ACC-00000106",
                "ACC-00000107",  # not in the source
            ],
            "HOLDER_NAME": [
                "ANA RUIZ",
                "BEN OKAFOR",
                "CHEN LI",
                "DORA WEISS-BRANDT",  # really changed
                "DORA WEISS-BRANDT",
                "FAY MOSS",
                "GIL NAVARRO",
            ],
            "BALANCE_CENTS": [152040, 8999, 0, 1200000, 1200000, 7300, 5000],  # 106 changed
            "OPEN_DATE": [
                "01/03/2019",
                "15/07/2020",
                "31/01/2021",
                "02/11/2018",
                "02/11/2018",
                "14/02/2023",
                "01/12/2024",
            ],
            "STATUS": [
                "active",
                "active",
                "closed",
                "active",
                "active",
                "suspended",
                "active",
            ],  # 106
        }
    )
    target["OPEN_DATE"] = pd.to_datetime(target["OPEN_DATE"], dayfirst=True)
    return source, target


def main() -> None:
    source, target = build_data()

    # First attempt: compare the id columns as they are written.
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ts.TallystickWarning)
        naive = ts.compare(source, target, key=("id", "ACCT_NO"))
    print(f"naive key: {naive.summary.pairs} pairs")
    for warning in caught:
        print("warning:", warning.message)
    print()

    # The target writes 101 as ACC-00000101: pull the number out of it.
    result = ts.compare(
        source,
        target,
        key=ts.Key(
            left="id", right="ACCT_NO", extract=r"(\d+)$", normalise=["strip_leading_zeros"]
        ),
        columns=[
            ts.Text("holder", right="HOLDER_NAME", normalise=["strip", "casefold"]),
            ts.Number("balance", right=ts.affine("BALANCE_CENTS", scale=0.01), tolerance=0.005),
            ts.Date("opened", right="OPEN_DATE"),
            ts.Category(
                "status",
                right="STATUS",
                mapping={"A": "active", "C": "closed", "S": "suspended"},
            ),
        ],
    )

    print(result.summary)
    print()
    print("changed cells:")
    print(result.changed[["key", "column", "old", "new"]].to_string(index=False))
    print()
    print("missing in the target (source rows):")
    print(result.missing.to_string())
    print()
    print("extra in the target:")
    print(result.extra.to_string())
    print()
    print("copied more than once:")
    print(result.duplicates_right.to_string())


if __name__ == "__main__":
    main()
