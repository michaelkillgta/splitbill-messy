from collections import deque

from app.currency_utils import PAISE_PER_RUPEE, as_money, parse_paise
from app.models import transfer_payload


class InvalidStoredAmount(ValueError):
    def __init__(self, expense_id: int | None):
        super().__init__(f"Expense {expense_id} has an invalid stored amount")
        self.expense_id = expense_id


def balances_for(expenses, members):
    balances = dict.fromkeys(members, 0)
    for expense in expenses:
        try:
            amount = parse_paise(expense["amount"])
        except ValueError as exc:
            raise InvalidStoredAmount(expense.get("id")) from exc
        participants = expense["participants"] or members
        # Legacy expenses with paise still settle exactly, splitting to the nearest paise.
        unit = 1 if amount % PAISE_PER_RUPEE else PAISE_PER_RUPEE
        share, remainder = divmod(amount // unit, len(participants))
        balances[expense["payer"]] += amount
        for position, person in enumerate(participants):
            extra = unit if position < remainder else 0
            balances[person] -= share * unit + extra
    return balances


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors = deque(sorted((-amount, name) for name, amount in balances.items() if amount < 0))
    creditors = deque(sorted((amount, name) for name, amount in balances.items() if amount > 0))
    transfers = []
    while debtors and creditors:
        owed, debtor = debtors.popleft()
        due, creditor = creditors.popleft()
        paid = min(owed, due)
        transfers.append(transfer_payload(debtor, creditor, as_money(paid)))
        if owed > paid:
            debtors.appendleft((owed - paid, debtor))
        if due > paid:
            creditors.appendleft((due - paid, creditor))
    return transfers
