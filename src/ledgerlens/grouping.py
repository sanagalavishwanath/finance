import hashlib
from pydantic import BaseModel
from ledgerlens.merchant import normalize_merchant
from ledgerlens.models import Transaction, MerchantGroup

def fingerprint(merchant:str)->str:
    return hashlib.sha256(merchant.encode()).hexdigest()[:12]


def group_transaction(transactions: list[Transaction])->list[MerchantGroup]:
    by_merchant:dict[str,list[Transaction]]={}
    for t in transactions:
        name = normalize_merchant(t.description)
        by_merchant.setdefault(name,[]).append(t)
    return [
        MerchantGroup(merchant=name, fingerprint=fingerprint(name), transactions=txs)
        for name, txs in by_merchant.items()
    ]