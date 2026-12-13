from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.currency_utils import PAISE_PER_RUPEE, as_money, parse_paise
from app.db import insert_expense, list_expenses
from app.exceptions import group_or_404
from app.models import expense_payload
from app.notifications import format_summary
from app.settlement_engine import InvalidStoredAmount, settle

router = APIRouter()


def _whole_rupee_amount(value):
    try:
        amount = parse_paise(value)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if amount == 0 or amount % PAISE_PER_RUPEE:
        raise HTTPException(
            status_code=422, detail="Amount must be a positive whole number of rupees"
        )
    return as_money(amount)


def _expense_participants(chosen, members):
    if not isinstance(chosen, list) or not chosen:
        raise HTTPException(status_code=422, detail="Participants must be a nonempty list")
    if any(not isinstance(person, str) or person not in members for person in chosen):
        raise HTTPException(status_code=422, detail="Each participant must belong to the group")
    if len(set(chosen)) != len(chosen):
        raise HTTPException(status_code=422, detail="Participants must be unique")
    return chosen


def _check_expense(payload, members):
    payer = payload.get("payer")
    if not isinstance(payer, str) or payer not in members:
        raise HTTPException(status_code=422, detail="Payer must belong to the group")
    amount = _whole_rupee_amount(payload.get("amount"))
    description = payload.get("description")
    if description is None:
        description = ""
    if not isinstance(description, str):
        raise HTTPException(status_code=422, detail="Description must be a string")
    participants = _expense_participants(payload.get("participants", members), members)
    return payer, amount, description.strip(), participants


def _settlement_for(group):
    expenses = list_expenses(group["id"])
    try:
        return settle(expenses, group["participants"])
    except InvalidStoredAmount as exc:
        raise HTTPException(
            status_code=409,
            detail={
                "message": (
                    "An expense has an invalid stored amount. Correct it before settling the group."
                ),
                "expense_id": exc.expense_id,
            },
        ) from exc


@router.post("/groups/{group_id}/expenses")
def post_expense(group_id: int, payload: dict):
    group = group_or_404(group_id)
    payer, amount, description, participants = _check_expense(payload, group["participants"])
    expense_id = insert_expense(group_id, payer, amount, description, participants)
    return JSONResponse(
        status_code=201,
        content=expense_payload(expense_id, payer, amount, description, participants),
    )


@router.get("/groups/{group_id}/settlement")
def read_settlement(group_id: int):
    group = group_or_404(group_id)
    return JSONResponse(content={"transfers": _settlement_for(group)})


@router.get("/groups/{group_id}/summary")
def read_summary(group_id: int):
    group = group_or_404(group_id)
    return JSONResponse(content={"summary": format_summary(group["name"], _settlement_for(group))})
