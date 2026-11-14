from datetime import date, datetime
from decimal import Decimal


def parse_amount(text: str) -> Decimal | None:
    n = text.replace(",", "").strip()
    if n == "":
        return None
    return Decimal(n)


def parse_date(text:str, fmt:str)->date:
    return datetime.strptime(text.strip(), fmt).date()


def cell(row: dict, key: str) -> str:
    return (row.get(key) or "").strip()