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



class UnparsedRow(BaseModel):
    LINE_NP:int
    raw:dict[str,str]
    reason:str

class Summary(BaseModel):
    parsed: int
    unparsed: int
    duplicates_removed: int
    balance_mismatches: int
    total_in: Decimal
    total_out: Decimal
    