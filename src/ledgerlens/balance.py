from decimal import Decimal
from ledgerlens.models import Transaction

def find_balance_mismatches(transactions:list[Transaction])->list[Transaction]:
    mismatched=[]
    for prev,cur in zip(transactions, transactions[1:]):
        if prev.balance is None or cur.balance is None:
            continue
        if cur.direction=="out":
            expected=prev.balance-cur.amount
        else:
            expected=prev.balance+cur.amount
        if expected!=cur.balance:
            mismatched.append(cur)
    return mismatched
