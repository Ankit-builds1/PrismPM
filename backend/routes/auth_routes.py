"""Authentication and workspace management routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.auth import create_access_token, get_current_user, hash_password, verify_password
from database import crud, models
from database.connection import get_db
from schemas.auth_schema import TokenOut, UserCreate, UserLogin, UserOut, WorkspaceCreate, WorkspaceOut

router = APIRouter(tags=["Auth & Workspaces"])


@router.post("/auth/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    user = crud.create_user(db, name=payload.name, email=payload.email, password_hash=hash_password(payload.password))
    # Create a default workspace for new users
    ws = crud.create_workspace(db, owner_id=user.user_id, workspace_name=f"{user.name}'s Workspace", description="Default product workspace")
    crud.log_audit(db, ws.workspace_id, user.email, "user_registered", f"Created default workspace {ws.workspace_id}")
    token = create_access_token(user_id=user.user_id, email=user.email)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.post("/auth/login", response_model=TokenOut)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    token = create_access_token(user_id=user.user_id, email=user.email)
    return TokenOut(access_token=token, user=UserOut.model_validate(user))


@router.get("/auth/me", response_model=UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.post("/workspaces", response_model=WorkspaceOut, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ws = crud.create_workspace(db, owner_id=current_user.user_id, workspace_name=payload.workspace_name, description=payload.description)
    crud.log_audit(db, ws.workspace_id, current_user.email, "workspace_created", ws.workspace_name)
    return ws


@router.get("/workspaces", response_model=List[WorkspaceOut])
def list_workspaces(
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return crud.get_user_workspaces(db, owner_id=current_user.user_id)
