"""Sprints Routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models import Sprint, User, UserRole, SprintStatus
from schemas import SprintCreate, SprintUpdate, SprintOut
from utils.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=SprintOut, status_code=201)
def create_sprint(payload: SprintCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(403, "Only Admin/Manager can create sprints")
    sprint = Sprint(**payload.dict())
    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    return sprint

@router.get("/", response_model=List[SprintOut])
def list_sprints(project_id: int = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Sprint)
    if project_id:
        q = q.filter(Sprint.project_id == project_id)
    return q.order_by(Sprint.created_at.desc()).all()

@router.get("/{sprint_id}", response_model=SprintOut)
def get_sprint(sprint_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    s = db.query(Sprint).filter(Sprint.id == sprint_id).first()
    if not s:
        raise HTTPException(404, "Sprint not found")
    return s

@router.put("/{sprint_id}", response_model=SprintOut)
def update_sprint(sprint_id: int, payload: SprintUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(403, "Insufficient permissions")
    s = db.query(Sprint).filter(Sprint.id == sprint_id).first()
    if not s:
        raise HTTPException(404, "Sprint not found")
    # Only one active sprint per project
    if payload.status == SprintStatus.ACTIVE:
        existing_active = db.query(Sprint).filter(
            Sprint.project_id == s.project_id,
            Sprint.status == SprintStatus.ACTIVE,
            Sprint.id != sprint_id
        ).first()
        if existing_active:
            raise HTTPException(400, "Another sprint is already active for this project")
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(s, k, v)
    db.commit()
    db.refresh(s)
    return s
