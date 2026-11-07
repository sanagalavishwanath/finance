import csv
from decimal import InvalidOperation
from pathlib import Path
from datetime import date
from pydantic import ValidationError
from ledgerlens.models import Transaction, UnparsedRow
from ledgerlens.parsing import parse_amount, parse_date

def parse_bank_a(path: Path)->tuple[list[Transaction],list[UnparsedRow]]:
    transactions=[]
    unparsed=[]
    with open(path,newline="") as f:
        reader=csv.DictReader(f)
        for row in reader:
            try:
                w=parse_amount(row["Withdrawal Amt."])
                d=parse_amount(row["Deposit Amt."])

                if w is not None and d is None:
                    amount,direction=w,"out"
                elif d is not None and w is None:
                    amount, direction = None, "in"           # your turn
                else:
                    raise ValueError("both amount cells empty or both filled")

                ref = row["Chq./Ref.No."].strip() or None

                transactions.append(Transaction(
                    date=parse_date(row["Date"],"%d/%m/%y"),
                    description=row["Narration"],
        amount=amount,
        direction=direction,
        reference=ref,
                ))
            except (InvalidOperation, ValueError, ValidationError) as e:
                unparsed.append(UnparsedRow(
        line_no=reader.line_num,
        raw=row,
        reason=type(e).__name__,
    ))
