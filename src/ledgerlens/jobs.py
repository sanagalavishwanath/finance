import os
import tempfile
from ledgerlens.db.connection import get_connection
from ledgerlens.db.findings import save_findings
from ledgerlens.db.transactions import save_transactions
from ledgerlens.parse_statement import parse_statement
from ledgerlens.pipeline import find_all_findings


def process_job(user_id: str, content: bytes) -> dict:
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as tmp:
        tmp.write(content)
    try:
        transactions, unparsed = parse_statement(tmp.name)
    finally:
        os.remove(tmp.name)
    saved = save_transactions(user_id, transactions)
    findings = find_all_findings(transactions)
    save_findings(user_id, findings, transactions)
    return {
        "parsed": len(transactions),
        "unparsed": len(unparsed),
        "saved": saved,
        "skipped": len(transactions) - saved,
        "findings": len(findings),
    }


def create_job(user_id:str, filename:str, content:bytes)->dict:
    with get_connection() as conn:
        job_id=conn.execute(
            "INSERT INTO jobs (user_id, filename, content) "
            "VALUES (%s, %s, %s) RETURNING id",
            (user_id, filename, content),
        ).fetchone()[0]
    return job_id

def claim_next_job():
    with get_connection() as conn:
        row = conn.execute(
            "UPDATE jobs SET status = 'running' "
            "WHERE id = (SELECT id FROM jobs WHERE status = 'queued' "
            "            ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED) "
            "RETURNING id, user_id, content"
        ).fetchone()
    return row

def mark_done(job_id: int, result: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE jobs SET status = 'done', result = %s WHERE id = %s",
            (result, job_id),
        )

def mark_failed(job_id: int, reason: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE jobs SET status = 'failed', result = %s WHERE id = %s",
            (reason, job_id),
        )

def get_job(job_id:int, user_id:str):
    with get_connection() as conn:
        row=conn.execute(
           "SELECT id, status, result FROM jobs WHERE id = %s AND user_id = %s",
            (job_id, user_id),
        ).fetchone()
    return row  

def count_recent_jobs(user_id: str) -> int:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT count(*) FROM jobs "
            "WHERE user_id = %s AND created_at > now() - interval '1 minute'",
            (user_id,),
        ).fetchone()
    return row[0]