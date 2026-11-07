from ledgerlens.models import Transaction


def remove_exact_duplicates(
    transactions: list[Transaction],
) -> tuple[list[Transaction], list[Transaction]]:
    seen = set()
    kept: list[Transaction] = []
    removed: list[Transaction] = []
    for t in transactions:
        if t.reference is None:
            kept.append(t)
            continue
        key = (t.reference, t.date, t.amount, t.direction)
        if key in seen:
            removed.append(t)
        else:
            seen.add(key)
            kept.append(t)
    return kept, removed