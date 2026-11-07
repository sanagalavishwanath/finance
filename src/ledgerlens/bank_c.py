import csv
from decimal import InvalidOperation
from pathlib import Path

from pydantic import ValidationError

from ledgerlens.models import Transaction, UnparsedRow
from ledgerlens.parsing import cell, parse_amount, parse_date

DIRECTIONS = {"DR": "out", "CR": "in"}


def parse_bank_c(path: Path) -> tuple[list[Transaction], list[UnparsedRow]]:
    transactions: list[Transaction] = []
    unparsed: list[UnparsedRow] = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                amount = parse_amount(cell(row, "Amt"))
                if amount is None:
                    raise ValueError("empty amount")
                direction = DIRECTIONS.get(cell(row, "Dr/Cr").upper())
                if direction is None:
                    raise ValueError("unknown Dr/Cr value")
                transactions.append(Transaction(
                    date=parse_date(cell(row, "Posted On"), "%b %d, %Y"),
                    description=cell(row, "Details"),
                    amount=amount,
                    direction=direction,
                ))
            except (InvalidOperation, ValueError, ValidationError) as e:
                unparsed.append(UnparsedRow(
                    line_no=reader.line_num,
                    raw={k: v for k, v in row.items() if k is not None},
                    reason=type(e).__name__,
                ))
    return transactions, unparsed