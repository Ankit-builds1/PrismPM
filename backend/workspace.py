"""Workspace isolation helpers."""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from database import crud, models


def require_workspace_access(db: Session, workspace_id: str, user: models.User) -> models.Workspace:
    """Ensure the authenticated user owns the requested workspace."""
    ws = crud.get_workspace_for_user(db, workspace_id=workspace_id, owner_id=user.user_id)
    if not ws:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Workspace not found or access denied",
        )
    return ws
