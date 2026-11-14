from pathlib import Path

from ledgerlens.db.connection import get_connection
from ledgerlens.db.transactions import save_transactions
from ledgerlens.parse_statement import parse_statement


def count_rows() -> int:
    with get_connection() as conn:
        return conn.execute("SELECT count(*) FROM transactions").fetchone()[0]


def test_saving_twice_adds_nothing():
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions")
    tx, _ = parse_statement(Path("data/bank_a.csv"))
    save_transactions(tx)
    first = count_rows()
    save_transactions(tx)
    assert count_rows() == first == 3