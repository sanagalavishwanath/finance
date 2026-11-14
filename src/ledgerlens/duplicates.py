from ledgerlens.grouping import MerchantGroup
from ledgerlens.models import Finding

DUPLICATE_WINDOW_DAYS = 2


def possible_duplicates(group: MerchantGroup) -> list[Finding]:
    outs = sorted(
        (t for t in group.transactions if t.direction == "out"),
        key=lambda t: t.date,
    )
    findings = []
    for a, b in zip(outs, outs[1:]):
        if a.amount != b.amount:
            continue
        if (b.date - a.date).days > DUPLICATE_WINDOW_DAYS:
            continue
        if a.reference is not None and a.reference == b.reference:
            continue  # same payment; Phase 1 dedupe handles it
        findings.append(Finding(
            kind="possible_duplicate",
            merchant=group.merchant,
            summary=f"Two charges of {a.amount} within {(b.date - a.date).days} day(s)",
            evidence=[a.id, b.id],
        ))
    return findings