"""A ledger export and a bank statement, read from messy files and matched.

The bank statement is a workbook with a title block above the header, separate
debit and credit columns and a closing-balance line. The ledger is a
semicolon-separated text export with decimal commas (``1.234,56``) and
day-first dates. Both are read with ``tallystick.io``, which finds the header,
the number format and the date order and says how sure it is; then the open
items are matched: one transfer settling two invoices, a payment split in two,
a posting reversed by its correction, and a bank fee nobody booked.

Run: python examples/ledger_bank_files.py
"""

from __future__ import annotations

import contextlib
import tempfile
from pathlib import Path

import openpyxl

import tallystick as ts

LEDGER_CSV = """\
Document No;Posting Date;Description;Amount
INV-2025-0041;02.01.2025;Northwind Traders;1.250,00
INV-2025-0042;03.01.2025;Blue Harbour Logistics;89,99
INV-2025-0043;06.01.2025;Alpine Garden Supplies;300,00
INV-2025-0044;06.01.2025;Alpine Garden Supplies;45,90
INV-2025-0045;08.01.2025;Meridian Software;2.400,00
INV-2025-0046;13.01.2025;Oakleaf Furniture;180,00
INV-2025-0046;14.01.2025;Oakleaf Furniture (reversal);-180,00
INV-2025-0047;15.01.2025;Sunrise Dental Clinic;610,00
"""

STATEMENT_ROWS = [
    ["Statement of account", None, None, None, None],
    ["Account 0042-7781-55", None, None, None, None],
    [None, None, None, None, None],
    ["Value date", "Details", "Reference", "Debit", "Credit"],
    ["2025-01-03", "NORTHWIND TRADERS", "INV2025-0041", None, 1250.00],
    ["2025-01-05", "BLUE HARBOUR", "inv 2025 0042", None, 89.99],
    ["2025-01-10", "ALPINE GARDEN", "2025-0043 and 2025-0044", None, 345.90],
    ["2025-01-11", "MERIDIAN SOFTWARE 1/2", "INV-2025-0045", None, 1200.00],
    ["2025-01-13", "MERIDIAN SOFTWARE 2/2", "INV-2025-0045", None, 1200.00],
    ["2025-01-16", "SUNRISE DENTAL", "INV-2025-0047", None, 610.00],
    ["2025-01-31", "Account fee", None, 12.50, None],
    ["Closing balance", None, None, None, 5282.39],
]


def write_files(folder: Path) -> tuple[Path, Path]:
    """The two exports, as they would arrive."""
    ledger = folder / "ledger.csv"
    ledger.write_text(LEDGER_CSV, encoding="utf-8")
    statement = folder / "statement.xlsx"
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = "Statement"
    for row in STATEMENT_ROWS:
        sheet.append(row)
    book.save(statement)
    return ledger, statement


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp, contextlib.chdir(tmp):
        ledger_file, statement_file = write_files(Path())
        ledger_report = ts.io.sniff(ledger_file)
        statement_report = ts.io.sniff(statement_file, credit_positive=True)

    print(statement_report)
    print()
    print(
        "ledger: decimal",
        repr(ledger_report.number_locale["Amount"].decimal),
        "| day first:",
        ledger_report.dayfirst,
    )
    print()

    ledger = ledger_report.by_role(["key", "value", "date"])
    statement = statement_report.by_role(["key", "value", "date"])
    print(statement)
    print()

    spec = ts.Spec(
        [ts.Key("key", also=[ts.digits_only(min_len=4)]), ts.Date("date", window=10)],
        measure=ts.Measure("value", tolerance=0.01),
    )
    result = ts.Plan.default(spec).run(ledger, statement)
    print(result.summary())
    print()
    for link in result.links:
        print(f"{link.id} {link.kind:<10} {link.stage:<26} {link.left} -> {link.right}")
    print()
    print(result.unmatched_right[["key", "value", "date", "unmatched_reason"]].to_string())


if __name__ == "__main__":
    main()
