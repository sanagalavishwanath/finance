from pathlib import Path
from ledgerlens.parse_statement import parse_statement
from ledgerlens.dedupe import remove_exact_duplicates
from ledgerlens.balance import find_balance_mismatches

tx, _ = parse_statement(Path("data/bank_a.csv"))
kept, removed = remove_exact_duplicates(tx)
print("kept", len(kept), "removed", [t.id for t in removed])
print("mismatches (deduped):", find_balance_mismatches(kept))
print("mismatches (not deduped):", len(find_balance_mismatches(tx)))

print([t.balance for t in tx])