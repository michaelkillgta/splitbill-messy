from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.db import insert_group
from app.exceptions import group_or_404
from app.models import group_payload

router = APIRouter()


def _require_name(payload):
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        raise HTTPException(status_code=422, detail="Group name must be a nonblank string")
    people = payload.get("participants")
    if not isinstance(people, list) or not people:
        raise HTTPException(status_code=422, detail="Participants must be a nonempty list")
    if any(not isinstance(person, str) or not person.strip() for person in people):
        raise HTTPException(status_code=422, detail="Participant names must be nonblank strings")
    if len(set(people)) != len(people):
        raise HTTPException(status_code=422, detail="Participant names must be unique")
    return name, people


@router.post("/groups")
def post_group(payload: dict):
    name, participants = _require_name(payload)
    group_id = insert_group(name, participants)
    return JSONResponse(status_code=201, content=group_payload(group_id, name, participants))


@router.get("/groups/{group_id}")
def read_group(group_id: int):
    return JSONResponse(content=group_or_404(group_id))
