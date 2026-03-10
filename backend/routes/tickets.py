"""
Ticket Routes - Core of TrackFlow
Full CRUD + Status transitions + Activity logging
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_
from datetime import datetime
from typing import Optional, List

from database import get_db
from models import Ticket, Project, User, ActivityLog, KPIRecord
from models import TicketStatus, TicketPriority, TicketType, ActivityAction, UserRole
from schemas import TicketCreate, TicketUpdate, TicketOut, TicketListOut
from utils.auth import get_current_user

router = APIRouter()


def generate_ticket_number(project_key: str, db: Session) -> str:
    count = db.query(Ticket).join(Project).filter(Project.key == project_key).count()
    return f"{project_key}-{count + 1:04d}"


def log_activity(ticket_id, user_id, action, old_val=None, new_val=None, desc=None, db=None):
    log = ActivityLog(
        ticket_id=ticket_id,
        user_id=user_id,
        action=action,
        old_value=str(old_val) if old_val else None,
        new_value=str(new_val) if new_val else None,
        description=desc
    )
    db.add(log)


@router.post("/", response_model=TicketOut, status_code=201)
def create_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new ticket"""
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    ticket_number = generate_ticket_number(project.key, db)

    ticket = Ticket(
        ticket_number=ticket_number,
        title=payload.title,
        description=payload.description,
        type=payload.type,
        priority=payload.priority,
        project_id=payload.project_id,
        sprint_id=payload.sprint_id,
        assigned_to_id=payload.assigned_to_id,
        reporter_id=current_user.id,
        story_points=payload.story_points or 0,
        due_date=payload.due_date
    )
    db.add(ticket)
    db.flush()

    log_activity(ticket.id, current_user.id, ActivityAction.CREATED,
                 desc=f"Ticket '{ticket.title}' created", db=db)

    if payload.assigned_to_id:
        log_activity(ticket.id, current_user.id, ActivityAction.ASSIGNED,
                     new_val=str(payload.assigned_to_id),
                     desc=f"Assigned to user {payload.assigned_to_id}", db=db)

    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("/", response_model=List[TicketListOut])
def list_tickets(
    project_id: Optional[int] = None,
    sprint_id: Optional[int] = None,
    assigned_to_id: Optional[int] = None,
    status: Optional[TicketStatus] = None,
    priority: Optional[TicketPriority] = None,
    type: Optional[TicketType] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List tickets with filters"""
    query = db.query(Ticket).options(
        joinedload(Ticket.assignee),
        joinedload(Ticket.reporter)
    )

    if project_id:   query = query.filter(Ticket.project_id == project_id)
    if sprint_id:    query = query.filter(Ticket.sprint_id == sprint_id)
    if assigned_to_id: query = query.filter(Ticket.assigned_to_id == assigned_to_id)
    if status:       query = query.filter(Ticket.status == status)
    if priority:     query = query.filter(Ticket.priority == priority)
    if type:         query = query.filter(Ticket.type == type)
    if search:
        query = query.filter(
            or_(Ticket.title.ilike(f"%{search}%"),
                Ticket.ticket_number.ilike(f"%{search}%"))
        )

    # Developers only see assigned tickets
    if current_user.role == UserRole.DEVELOPER:
        query = query.filter(Ticket.assigned_to_id == current_user.id)

    return query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    ticket = db.query(Ticket).options(
        joinedload(Ticket.assignee),
        joinedload(Ticket.reporter),
        joinedload(Ticket.comments),
        joinedload(Ticket.activity_logs)
    ).filter(Ticket.id == ticket_id).first()

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.put("/{ticket_id}", response_model=TicketOut)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update ticket fields"""
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    update_data = payload.dict(exclude_unset=True)

    for field, value in update_data.items():
        old_val = getattr(ticket, field)

        if field == "status" and old_val != value:
            log_activity(ticket.id, current_user.id, ActivityAction.STATUS_CHANGED,
                         old_val=old_val, new_val=value, db=db)
            # Set resolved_at when done
            if value in [TicketStatus.DONE, TicketStatus.CLOSED]:
                ticket.resolved_at = datetime.utcnow()
            # Reopened detection
            if old_val in [TicketStatus.DONE, TicketStatus.CLOSED] and value == TicketStatus.OPEN:
                log_activity(ticket.id, current_user.id, ActivityAction.REOPENED,
                             desc="Ticket was reopened", db=db)
                ticket.resolved_at = None

        elif field == "assigned_to_id" and old_val != value:
            log_activity(ticket.id, current_user.id, ActivityAction.ASSIGNED,
                         old_val=old_val, new_val=value, db=db)

        elif field == "priority" and old_val != value:
            log_activity(ticket.id, current_user.id, ActivityAction.PRIORITY_CHANGED,
                         old_val=old_val, new_val=value, db=db)

        setattr(ticket, field, value)

    log_activity(ticket.id, current_user.id, ActivityAction.UPDATED,
                 desc="Ticket updated", db=db)

    db.commit()
    db.refresh(ticket)
    return ticket


@router.delete("/{ticket_id}", status_code=204)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete ticket (Admin/Manager only)"""
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Insufficient permissions")

    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    db.delete(ticket)
    db.commit()


@router.get("/{ticket_id}/activity")
def get_ticket_activity(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get full activity history for a ticket"""
    logs = db.query(ActivityLog).options(
        joinedload(ActivityLog.user)
    ).filter(ActivityLog.ticket_id == ticket_id).order_by(ActivityLog.created_at.desc()).all()

    return [
        {
            "id": log.id,
            "action": log.action.value,
            "old_value": log.old_value,
            "new_value": log.new_value,
            "description": log.description,
            "user": {"id": log.user.id, "name": log.user.name},
            "created_at": log.created_at
        }
        for log in logs
    ]
