from pathlib import Path
from decimal import Decimal

from ledgerlens.balance import find_balance_mismatches
from ledgerlens.dedupe import remove_exact_duplicates
from ledgerlens.models import Summary
from ledgerlens.statement import parse_statement


def summarize(path:Path)->Summary:
    transactions, unparsed=parse_statement(path)
    kept, removed=remove_exact_duplicates(transactions)
    mismatched=find_balance_mismatches(kept)
    return Summary(
        parsed=len(kept),
        unparsed=len(unparsed),
        duplicates_removed=len(removed),
        balance_mismatches=len(mismatched),
        total_in=sum((t.amount for t in kept if t.direction == "in"), Decimal("0")),
        total_out=sum((t.amount for t in kept if t.direction=="out"), Decimal("0"))
    )