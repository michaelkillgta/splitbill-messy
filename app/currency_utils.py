import re


PAISE_PER_RUPEE = 100
_MONEY = re.compile(r"([0-9]+)\.([0-9]{2})")


def parse_paise(value: object) -> int:
    match = _MONEY.fullmatch(value) if isinstance(value, str) else None
    if match is None:
        raise ValueError("Amount must be a rupee string with two decimal places")
    rupees, paise = match.groups()
    return int(rupees) * PAISE_PER_RUPEE + int(paise)


def as_money(paise: int) -> str:
    rupees, remainder = divmod(paise, PAISE_PER_RUPEE)
    return f"{rupees}.{remainder:02d}"
