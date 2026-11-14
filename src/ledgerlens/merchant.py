import re

# 1. Rules: one capture group around the merchant part. Specific first, general last.
RULES = [
    re.compile(r"^UPI-([^-@]+)-"),                 # UPI-NETFLIX-NETFLIX@okaxis
    re.compile(r"^UPI/\d+/([^/]+)/"),              # UPI/412345678901/NETFLIX/okaxis
    re.compile(r"^POS \S+ (.+)$"),                 # POS 4521XXXXXX1234 BIGBAZAAR MUMBAI
    re.compile(r"^NEFT CR-([^-]+)-"),              # NEFT CR-ACME PVT LTD-SALARY
    re.compile(r"^(?:IMPS|RTGS)[-/ ]\S+[-/ ]([^-/]+)"),
]

# 2. Noise words removed from whatever the rules (or fallback) captured.
NOISE = {
    "COM", "IN", "INDIA", "PVT", "LTD", "ORDER", "PAYMENT", "PAYMENTS",
    "MUMBAI", "DELHI", "BANGALORE", "BENGALURU", "CHENNAI", "HYDERABAD", "PUNE",
}

# 3. Aliases: cleaned text -> one canonical merchant.
ALIASES = {
    "AMZN": "amazon",
    "AMZN MKTP": "amazon",
    "AMAZON": "amazon",
    "NETFLIX": "netflix",
    "SWIGGY": "swiggy",
}

# 4. Special lines that are not merchants at all.
SPECIAL = [
    (re.compile(r"^ATM\b"), "atm withdrawal"),
    (re.compile(r"^INTEREST\b"), "interest"),
]

def clean(text: str) -> str:
    text = re.sub(r"[*#]\S*", " ", text)        # US*2K4 -> removes the *code
    text = re.sub(r"\.COM\b", " ", text)         # AMAZON.COM -> AMAZON
    text = re.sub(r"[^A-Z ]", " ", text)         # drop digits and symbols
    words = [w for w in text.split() if w not in NOISE]
    return " ".join(words)


def normalize_merchant(description:str)->str:
    text=description.strip().upper()
    for pattern,label in SPECIAL:
        if pattern.match(text):
            return label

    captured=None
    for rule in RULES:
        m=rule.match(text)
        if m:
            captured=m.group(1)
        else:
            captured=text

    cleaned=clean(captured)
    if not cleaned:
        return "unknown"


    words=cleaned.split()
    for n in range(len(words),0,-1):
        key=" ".join(words[:n])
        if key in ALIASES:
            return ALIASES(key)
        return words[0].lower()

for line in open("data/bank_A.csv"):
    line=line.strip()
    if line:
        print(f"{line:40}->{normalize_merchant(line)}")