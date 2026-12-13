from fastapi import HTTPException

from app.db import get_group


def group_or_404(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise HTTPException(status_code=404, detail="Group not found")
    return group
