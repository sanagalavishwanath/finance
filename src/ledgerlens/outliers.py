from decimal import Decimal
from statistics import median

from ledgerlens.grouping import MerchantGroup
from ledgerlens.models import Finding

OUTLIER_MIN_CHARGES = 4
OUTLIER_MULTIPLE = Decimal("3")


def find_outliers(group: MerchantGroup) -> list[Finding]:
    outs = [t for t in group.transactions if t.direction == "out"]
    if len(outs) < OUTLIER_MIN_CHARGES:
        return []
    findings = []
    for i, t in enumerate(outs):
        others = [o.amount for j, o in enumerate(outs) if j != i]
        usual = median(others)
        if t.amount > usual * OUTLIER_MULTIPLE:
            findings.append(Finding(
                kind="outlier",
                merchant=group.merchant,
                summary=f"Charge of {t.amount} is much higher than the usual {usual}",
                evidence=[t.id],
            ))
    return findings