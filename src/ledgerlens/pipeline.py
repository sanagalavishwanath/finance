from ledgerlens.dedupe import remove_exact_duplicates
from ledgerlens.duplicates import possible_duplicates
from ledgerlens.grouping import group_transaction
from ledgerlens.models import Finding, Transaction
from ledgerlens.outliers import find_outliers
from ledgerlens.ranking import rank_findings
from ledgerlens.recurring import detect_price_change, recurring_finding


def find_all_findings(transactions: list[Transaction]) -> list[Finding]:
    kept, _removed = remove_exact_duplicates(transactions)
    findings: list[Finding] = []
    for group in group_transaction(kept):
        for single in (recurring_finding(group), detect_price_change(group)):
            if single is not None:
                findings.append(single)
        findings.extend(possible_duplicates(group))
        findings.extend(find_outliers(group))
    return rank_findings(findings, kept)