import psycopg

from ledgerlens.db.connection import get_connection

def create_user(email:str, password_hash:str)->int|None:
    email=email.strip().lower()
    try:
        with get_connection() as conn:
            user_id=conn.execute(
              "INSERT INTO users (email, password_hash) VALUES (%s, %s) RETURNING id",
                (email, password_hash),
            ).fetchone()[0]
    except psycopg.errors.UniqueViolation:
        return None
    return user_id  


def get_user_by_email(email: str):
    email = email.strip().lower()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, password_hash FROM users WHERE email = %s", (email,)
        ).fetchone()
    return row