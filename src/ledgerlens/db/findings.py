from ledgerlens.db.connection import get_connection
from ledgerlens.db.transactions import transaction_key
from ledgerlens.models import Finding, Transaction


def save_findings(user_id, findings, transactions):
    key_of = {t.id: transaction_key(user_id, t) for t in transactions}
    with get_connection() as conn:
        conn.execute("DELETE FROM findings WHERE user_id = %s", (user_id,))
        for f in findings:
            finding_id = conn.execute(
                "INSERT INTO findings (user_id, kind, merchant, summary, score) "
                "VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (user_id, f.kind, f.merchant, f.summary, f.score),
            ).fetchone()[0]
            for tid in f.evidence:
                conn.execute(
                    "INSERT INTO finding_evidence (finding_id, transaction_id) "
                    "VALUES (%s, %s) ON CONFLICT DO NOTHING",
                    (finding_id, key_of[tid]),
                )


def load_findings(user_id):
    sql = """
    SELECT f.id, f.kind, f.merchant, f.summary, f.score,
           array_agg(e.transaction_id ORDER BY e.transaction_id) AS evidence
    FROM findings f
    LEFT JOIN finding_evidence e ON e.finding_id = f.id
    WHERE f.user_id = %s
    GROUP BY f.id
    ORDER BY f.score DESC
    """
    with get_connection() as conn:
        return conn.execute(sql, (user_id,)).fetchall()
