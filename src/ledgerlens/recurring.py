from datetime import date
from decimal import Decimal
from statistics import median

from ledgerlens.grouping import MerchantGroup
from ledgerlens.models import PriceChange, Finding

MIN_CHARGES = 3
MONTHLY_MIN_DAYS = 25
MONTHLY_MAX_DAYS = 35
AMOUNT_TOLERANCE = Decimal("0.10")


def is_monthly(dates: list[date]) -> bool:
    dates = sorted(dates)
    if len(dates) < MIN_CHARGES:
        return False
    gaps = [(b - a).days for a, b in zip(dates, dates[1:])]
    return all(MONTHLY_MIN_DAYS <= g <= MONTHLY_MAX_DAYS for g in gaps)


def amounts_similar(amounts: list[Decimal]) -> bool:
    if not amounts:
        return False
    m = median(amounts)
    return all(abs(a - m) <= m * AMOUNT_TOLERANCE for a in amounts)


def is_recurring(group: MerchantGroup) -> bool:
    outs = [t for t in group.transactions if t.direction == "out"]
    return is_monthly([t.date for t in outs]) and amounts_similar(
        [t.amount for t in outs]
    )


def recurring_finding(group: MerchantGroup) -> Finding | None:
    if not is_recurring(group):
        return None
    outs = sorted(
        (t for t in group.transactions if t.direction == "out"),
        key=lambda t: t.date,
    )
    median_amount = median(t.amount for t in outs)
    return Finding(
        kind="recurring",
        merchant=group.merchant,
        summary=f"{len(outs)} monthly charges of about {median_amount}",
        evidence=[t.id for t in outs],
    )


def detect_price_change(group:MerchantGroup)->PriceChange|None:
    outs=sorted((t 
                for t in group.transactions if t.direction=="out"),key=lambda t:t.date,)
    if len(outs)<MIN_CHARGES:
        return None
    for i in range(2, len(outs)):
        before = [t.amount for t in outs[:i]]
        after = [t.amount for t in outs[i:]]
        prev = outs[i - 1].amount
        new = outs[i].amount
        if not amounts_similar(before):
            continue
        if abs(new - prev) <= prev * AMOUNT_TOLERANCE:
            continue
        if not amounts_similar(after):
            continue
        return Finding(
    kind="price_change",
    merchant=group.merchant,
    summary=f"Amount changed from {prev} to {new}",
    evidence=[outs[i - 1].id, outs[i].id],
)
    return None