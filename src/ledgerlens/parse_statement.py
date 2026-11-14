import csv
from decimal import InvalidOperation
from pathlib import Path

from pydantic import ValidationError

from ledgerlens.detect import (
    DATE_COLS,
    DESC_COLS,
    detect_amount_style,
    detect_date_format,
    find_col,
)
from ledgerlens.models import Transaction, UnparsedRow
from ledgerlens.parsing import cell, parse_amount, parse_date

DIRECTIONS = {"DR": "out", "CR": "in"}


def parse_statement(path: Path) -> tuple[list[Transaction], list[UnparsedRow]]:
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        rows = [(reader.line_num, row) for row in reader]

    date_col = find_col(header, DATE_COLS)
    desc_col = find_col(header, DESC_COLS)
    style = detect_amount_style(header)
    if not (date_col and desc_col and style):
        raise ValueError("unsupported format")

    complete = [r for _, r in rows if None not in r and None not in r.values()]
    dates = [cell(r, date_col) for r in complete if (r, date_col)]
    if not dates:
        raise ValueError("no usable rows")
    fmt = detect_date_format(dates)

    transactions: list[Transaction] = []
    unparsed: list[UnparsedRow] = []
    for line_no, row in rows:
        try:
            if style == "split":
                w = parse_amount(cell(row, "Withdrawal Amt."))
                d = parse_amount(cell(row, "Deposit Amt."))
                if w is not None and d is None:
                    amount, direction = w, "out"
                elif d is not None and w is None:
                    amount, direction = d, "in"
                else:
                    raise ValueError("both amount cells empty or both filled")
            elif style == "signed":
                signed = parse_amount(cell(row, "Amount"))
                if signed is None:
                    raise ValueError("empty amount")
                amount = abs(signed)
                direction = "out" if signed < 0 else "in"
            else:  # "drcr"
                amount = parse_amount(cell(row, "Amt"))
                if amount is None:
                    raise ValueError("empty amount")
                direction = DIRECTIONS.get(cell(row, "Dr/Cr").upper())
                if direction is None:
                    raise ValueError("unknown Dr/Cr value")

            transactions.append(Transaction(
                date=parse_date(cell(row, date_col), fmt),
                description=cell(row, desc_col),
                amount=amount,
                direction=direction,
                reference=cell(row, "Chq./Ref.No.") or None,
                
                id=f"L{line_no}",
                balance=parse_amount(cell(row,"Closing Balance")),
                
            ))
        except (InvalidOperation, ValueError, ValidationError) as e:
            unparsed.append(UnparsedRow(
                line_no=line_no,
                raw={k: v for k, v in row.items() if k is not None},
                reason=type(e).__name__,
            ))
    return transactions, unparsed