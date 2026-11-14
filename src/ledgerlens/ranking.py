import math
from decimal import Decimal

from ledgerlens.models import Finding, Transaction

KIND_WEIGHT = {
    "possible_duplicate": 3.0,
    "price_change": 2.5,
    "outlier": 2.0,
    "recurring": 1.0,
}


def score_finding(finding: Finding, amount_by_id: dict[str, Decimal]) -> float:
    amounts = [amount_by_id[i] for i in finding.evidence if i in amount_by_id]
    money = float(max(amounts)) if amounts else 0.0
    return KIND_WEIGHT[finding.kind] * math.log(1 + money)


def rank_findings(
    findings: list[Finding], transactions: list[Transaction]
) -> list[Finding]:
    amount_by_id = {t.id: t.amount for t in transactions}
    for f in findings:
        f.score = score_finding(f, amount_by_id)
    return sorted(findings, key=lambda f: f.score, reverse=True)