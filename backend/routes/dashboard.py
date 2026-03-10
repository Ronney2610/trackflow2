"""Dashboard Routes - Overview Stats"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from database import get_db
from models import Ticket, User, KPIRecord, TicketStatus, TicketPriority, UserRole
from utils.auth import get_current_user

router = APIRouter()

@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Main dashboard statistics"""
    base = db.query(Ticket)
    if current_user.role == UserRole.DEVELOPER:
        base = base.filter(Ticket.assigned_to_id == current_user.id)

    total = base.count()
    open_t = base.filter(Ticket.status == TicketStatus.OPEN).count()
    in_progress = base.filter(Ticket.status == TicketStatus.IN_PROGRESS).count()
    resolved = base.filter(Ticket.status.in_([TicketStatus.DONE, TicketStatus.CLOSED])).count()
    critical = base.filter(Ticket.priority == TicketPriority.CRITICAL).count()
    overdue = base.filter(
        Ticket.due_date < datetime.utcnow(),
        Ticket.status.notin_([TicketStatus.DONE, TicketStatus.CLOSED, TicketStatus.CANCELLED])
    ).count()

    # Tickets by type
    from models import TicketType
    by_type = {}
    for t in TicketType:
        by_type[t.value] = base.filter(Ticket.type == t).count()

    # Tickets by priority
    by_priority = {}
    for p in TicketPriority:
        by_priority[p.value] = base.filter(Ticket.priority == p).count()

    # Recent 10 tickets
    from sqlalchemy.orm import joinedload
    recent = base.options(
        joinedload(Ticket.assignee), joinedload(Ticket.reporter)
    ).order_by(Ticket.created_at.desc()).limit(10).all()

    # Top developers by KPI
    now = datetime.utcnow()
    top_devs = db.query(KPIRecord).filter(
        KPIRecord.period_month == now.month,
        KPIRecord.period_year == now.year
    ).order_by(KPIRecord.kpi_score.desc()).limit(5).all()

    return {
        "total_tickets": total,
        "open_tickets": open_t,
        "in_progress_tickets": in_progress,
        "resolved_tickets": resolved,
        "critical_tickets": critical,
        "overdue_tickets": overdue,
        "tickets_by_type": by_type,
        "tickets_by_priority": by_priority,
        "recent_tickets": [
            {
                "id": t.id, "ticket_number": t.ticket_number,
                "title": t.title, "type": t.type.value,
                "priority": t.priority.value, "status": t.status.value,
                "assignee": t.assignee.name if t.assignee else None,
                "created_at": t.created_at
            }
            for t in recent
        ],
        "top_developers": [
            {
                "name": r.developer.name if r.developer else "?",
                "kpi_score": r.kpi_score,
                "tickets_resolved": r.tickets_resolved
            }
            for r in top_devs
        ]
    }

@router.get("/weekly-trend")
def weekly_trend(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Ticket creation trend for last 7 days"""
    results = []
    for i in range(6, -1, -1):
        day = datetime.utcnow() - timedelta(days=i)
        start = day.replace(hour=0, minute=0, second=0)
        end = day.replace(hour=23, minute=59, second=59)
        count = db.query(Ticket).filter(
            Ticket.created_at >= start, Ticket.created_at <= end
        ).count()
        results.append({"date": day.strftime("%b %d"), "count": count})
    return results
