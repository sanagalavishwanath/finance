from ledgerlens.db.connection import get_connection

CREATE_TRANSACTIONS = """
CREATE TABLE IF NOT EXISTS transactions (
    id          TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    txn_date    DATE NOT NULL,
    description TEXT NOT NULL,
    amount      NUMERIC(12,2) NOT NULL CHECK (amount > 0),
    direction   TEXT NOT NULL CHECK (direction IN ('in', 'out')),
    reference   TEXT,
    balance     NUMERIC(12,2)
);
"""
CREATE_INDEX = """
 CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions (txn_date);
 
CREATE INDEX IF NOT EXISTS idx_transactions_user ON transactions (user_id, txn_date);
"""

CREATE_FINDINGS = """
CREATE TABLE IF NOT EXISTS findings (
    id        SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    kind      TEXT NOT NULL CHECK (kind IN
              ('recurring','price_change','possible_duplicate','outlier')),
    merchant  TEXT NOT NULL,
    summary   TEXT NOT NULL,
    score     DOUBLE PRECISION NOT NULL DEFAULT 0
);
"""

CREATE_EVIDENCE = """
CREATE TABLE IF NOT EXISTS finding_evidence (
    finding_id     INTEGER NOT NULL REFERENCES findings(id) ON DELETE CASCADE,
    transaction_id TEXT NOT NULL REFERENCES transactions(id),
    PRIMARY KEY (finding_id, transaction_id)
);
"""
CREATE_JOBS = """
CREATE TABLE IF NOT EXISTS jobs (
    id         SERIAL PRIMARY KEY,
    user_id    TEXT NOT NULL,
    filename   TEXT NOT NULL,
    content    BYTEA NOT NULL,
    status     TEXT NOT NULL DEFAULT 'queued'
               CHECK (status IN ('queued','running','done','failed')),
    result     TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""
CREATE_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id            SERIAL PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""


def create_tables()->None:
    with get_connection() as conn:
        conn.execute(CREATE_TRANSACTIONS)
        conn.execute(CREATE_INDEX)
        conn.execute(CREATE_FINDINGS)
        conn.execute(CREATE_EVIDENCE)
        conn.execute(CREATE_JOBS)
        conn.execute(CREATE_USERS)