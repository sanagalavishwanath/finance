from datetime import date
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel

class Transaction(BaseModel):
    date:date 
    description:str
    amount:Decimal
    direction:Literal["in","out"]
    reference : str | None = None
    balance: Decimal|None=None
    id: str|None=None
    balance: Decimal | None = None


class Finding(BaseModel):
    kind: Literal["recurring", "price_change", "possible_duplicate", "outlier"]
    merchant: str
    summary: str
    evidence: list[str]
    score: float = 0.0
class UnparsedRow(BaseModel):
    line_no:int
    raw:dict[str,str|None]
    reason:str

class Summary(BaseModel):
    parsed: int
    unparsed: int
    duplicates_removed: int
    balance_mismatches: int
    total_in: Decimal
    total_out: Decimal

class MerchantGroup(BaseModel):
    merchant: str
    fingerprint: str
    transactions: list[Transaction]

class PriceChange(BaseModel):
    merchant: str
    old_amount: Decimal
    new_amount: Decimal
    change_date: date