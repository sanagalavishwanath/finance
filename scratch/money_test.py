from decimal import Decimal, InvalidOperation
from datetime import datetime

print(Decimal("0.1") + Decimal("0.2"))
print(Decimal("0.1") + Decimal("0.2") == Decimal("0.3"))
print(Decimal(0.1))

print(Decimal("1250.50"))



for text in ["1,250.50", "1,23,456.78", "", "abc"]:
    cleaned = text.replace(",", "")
    print(repr(text), "->", repr(cleaned))


for text in ["1,250.50", "1,23,456.78", "", "abc"]:
    try:
        print(Decimal(text.replace(",", "")))
    except InvalidOperation:
        print("bad:", repr(text))


def parse_amount(text):
    n=text.replace(",", "").strip()
    if n=="":
        return None
    return Decimal(n)


from datetime import datetime

print(datetime.strptime("28/10/26", "%d/%m/%y").date())
print(datetime.strptime("2026-10-28", "%Y-%m-%d").date())
print(datetime.strptime("Oct 28, 2026", "%b %d, %Y").date())
print(datetime.strptime("10/28/26", "%d/%m/%y").date())