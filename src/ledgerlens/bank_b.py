import csv
from decimal import InvalidOperation
from pathlib import Path

from pydantic import ValidationError

from ledgerlens.models import Transaction, UnparsedRow
from ledgerlens.parsing import cell, parse_amount, parse_date

def parse_bank_b(path:Path)->tuple[list[Transaction],list[UnparsedRow]]:
    transactions:list[Transaction]=[]
    unparsed:list[UnparsedRow]=[]
    with open (path, newline="") as f:
        reader=csv.DictReader(f)
        for row in reader:
            try:
                signed=parse_amount(cell(row,"Amount"))
                if signed is None:
                    raise ValueError("EMPTY AMOUNT")
                transactions.append(Transaction(
                    date=parse_date(cell(row, "Date"), "%Y-%m-%d"),
                    description=cell(row, "Description"),
                    amount=abs(signed),
                    direction="out" if signed < 0 else "in",
                ))
            except (InvalidOperation, ValueError, ValidationError) as e:
                unparsed.append(UnparsedRow(
                    line_no=reader.line_num,
                    raw={k: v for k, v in row.items() if k is not None},
                    reason=type(e).__name__,
                ))
    return transactions, unparsed