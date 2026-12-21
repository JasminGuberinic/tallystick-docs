"""Customers kept in two systems: which record in one is which record in the other.

No amounts, no shared numbering that can be trusted everywhere: a customer
number that is sometimes written differently, names with typos and
re-ordered words, a country that must agree, and an e-mail that is often
missing. One customer exists twice in the second system, and one account was
entered twice character for character.

Run: python examples/customers_two_systems.py
"""

from __future__ import annotations

import pandas as pd

import tallystick as ts


def build_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Two small customer tables describing mostly the same customers."""
    crm = pd.DataFrame(
        {
            "row_id": ["c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"],
            "customer_no": ["10042", "10043", "10044", "", "10046", "10047", "", "10049"],
            "company": [
                "Northwind Traders",
                "Blue Harbour Logistics",
                "Alpine Garden Supplies",
                "Riverside Bakery",
                "Meridian Software GmbH",
                "Oakleaf Furniture",
                "Sunrise Dental Clinic",
                "Granite Peak Outfitters",
            ],
            "country": ["GB", "NL", "AT", "GB", "DE", "US", "US", "CA"],
            "email": [
                "orders@northwind.example",
                None,
                "info@alpine-garden.example",
                "hello@riverside.example",
                None,
                "sales@oakleaf.example",
                "front@sunrise.example",
                None,
            ],
        }
    )
    erp = pd.DataFrame(
        {
            "row_id": ["e1", "e2", "e3", "e4", "e5", "e6", "e7", "e8", "e9"],
            "account": [
                "CU-10042",
                "CU-10043",
                "CU-10044",
                "",
                "CU-10046",
                "",
                "",
                "CU-90001",
                "",
            ],
            "account_name": [
                "NORTHWIND TRADERS LTD",
                "Blue Harbor Logistics",
                "Alpine Garden Supply",
                "Bakery Riverside",
                "Meridian Software",
                "Oak Leaf Furniture Inc",
                "Sunrise Dental",
                "Harbourview Hotel",
                "Sunrise Dental Clinic",
            ],
            "country": ["GB", "NL", "AT", "GB", "DE", "US", "US", "GB", "US"],
            "email": [
                "orders@northwind.example",
                None,
                None,
                "hello@riverside.example",
                "it@meridian.example",
                "sales@oakleaf.example",
                None,
                "desk@harbourview.example",
                "front@sunrise.example",
            ],
        }
    )
    # The same account entered twice, character for character.
    copy = erp[erp["row_id"] == "e5"].assign(row_id="e10")
    return crm, pd.concat([erp, copy], ignore_index=True)


def main() -> None:
    crm, erp = build_data()
    spec = ts.Spec(
        [
            ts.Key(
                name="number",
                left="customer_no",
                right="account",
                also=[ts.digits_only(min_len=5)],  # "10042" vs "CU-10042"
            ),
            ts.Text(
                name="name",
                left="company",
                right="account_name",
                scorer="token_set",  # extra words such as "Ltd" or "GmbH" do not count
                min_score=80,
                block="tokens",  # rows sharing a word are candidates
            ),
            ts.Category("country", required=True),  # never link across countries
            ts.Key("email", normalise=["strip", "casefold"], weight=4.0),
        ],
        id="row_id",
    )
    plan = (
        ts.Plan(spec)
        .exact(on="number")
        .normalised(on="number")
        .exact(on="email")
        .fuzzy("name", block_on="country", min_score=85)
        .assign(block_on="name", unmatched_cost=120)
        .attach(side="right", block_on="name")  # the second system holds some customers twice
    )
    result = plan.run(crm, erp)

    print(result.summary())
    print()
    for link in result.links:
        print(f"{link.id} {link.left} -> {link.right}  {link.stage:<28} {link.confidence}")
    print()
    print(f"links to review: {len(result.review)}")
    for link in result.review:
        print(f"  {link.id}: {link.review_reason}")
    print()
    print("closest candidates of the unmatched second-system rows:")
    near = result.near_misses("right", k=2)
    print(near[["row", "rank", "candidate", "blocked_by"]].to_string(index=False))
    print()
    print("identical records in the second system:")
    duplicates = result.duplicates("right")
    print(duplicates[["row_id", "account", "account_name", "copies"]].to_string(index=False))


if __name__ == "__main__":
    main()
