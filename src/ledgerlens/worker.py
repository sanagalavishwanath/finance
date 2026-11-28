import json
import time

from ledgerlens.jobs import claim_next_job, mark_done, mark_failed
from ledgerlens.jobs import process_job


def run_once() -> bool:
    job = claim_next_job()
    if job is None:
        return False
    job_id, user_id, content = job
    try:
        counts = process_job(user_id, bytes(content))
        mark_done(job_id, json.dumps(counts))
    except Exception as e:
        mark_failed(job_id, f"{type(e).__name__}: {e}")
    return True


def main() -> None:
    print("worker started, waiting for jobs")
    while True:
        if not run_once():
            time.sleep(1)


if __name__ == "__main__":
    main()