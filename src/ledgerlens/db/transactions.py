from ledgerlens.db.connection import get_connection
from ledgerlens.models import Transaction
import hashlib

INSERT_SQL = """
INSERT INTO transactions
    (id,user_id, txn_date, description, amount, direction, reference, balance)
VALUES (%s, %s, %s, %s,%s, %s, %s, %s) ON CONFLICT (id) DO NOTHING
"""

def transaction_key(user_id:str,t:Transaction)->str:
     parts = [user_id, t.reference or "", str(t.date), str(t.amount), t.direction, t.description]
     return hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]


def count_transactions(user_id:str)->int:
    with get_connection() as conn:
        cur=conn.cursor()
        cur.execute("SELECT count(*) FROM transactions WHERE user_id = %s", (user_id,))
        return cur.fetchone()[0]
def save_transactions(user_id: str,transactions:list[Transaction])->None:
    rows=[
         (transaction_key(user_id,t), user_id, t.date, t.description, t.amount, t.direction, t.reference, t.balance)
        for t in transactions
    ]
    before=count_transactions(user_id)
    with get_connection() as conn:
        conn.cursor().executemany(INSERT_SQL,rows) 
    return count_transactions(user_id)-before

def load_transactions(user_id) -> list[tuple]:
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, txn_date, description, amount, direction FROM transactions where user_id=%s ORDER BY txn_date, id"
        ).fetchall()  


def spend_by_description(user_id, start, end) -> list[tuple]:
    sql = """
    SELECT description, SUM(amount) AS total, COUNT(*) AS n
    FROM transactions
    WHERE direction = 'out' AND txn_date >= %s AND txn_date < %s
    GROUP BY description
    ORDER BY total DESC
    """
    with get_connection() as conn:
        return conn.execute(sql, (start, end)).fetchall()