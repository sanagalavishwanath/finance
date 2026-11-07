from datetime import datetime

DATE_COLS = ["Date", "Posted On", "Txn Date"]
DESC_COLS = ["Narration", "Description", "Details"]
DATE_FORMATS = ["%d/%m/%y", "%d/%m/%Y", "%m/%d/%y", "%Y-%m-%d", "%b %d, %Y"]


def find_col(header: list[str], aliases:list[str])-> str|None:
    for name in aliases:
        if name in header:
            return name
    return None

def detect_amount_style(header:list[str])->str|None:
     if "Withdrawal Amt." in header and "Deposit Amt." in header:
        return "split"
     if "Amt" in header and "Dr/Cr" in header:
        return "drcr"
     if "Amount" in header:
        return "signed"
     return None

def detect_date_format(values:list[str])-> str:
    survivors=[]
    for fmt in DATE_FORMATS:
        try:
            for v in values:
                datetime.strptime(v.strip(),fmt)
            survivors.append(fmt)
        except ValueError:
            pass
    if len(survivors)==1:
        return survivors[0]
    if not survivors:
        raise ValueError("unsupported date format")
    raise ValueError("ambiguous date format")