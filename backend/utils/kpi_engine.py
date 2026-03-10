"""
KPI Calculation Engine
Calculates developer performance metrics
"""

from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from models import Ticket, KPIRecord, ActivityLog, Comment
from models import TicketStatus, ActivityAction


def calculate_kpi_score(
    tickets_resolved: int,
    avg_resolution_hrs: float,
    on_time_rate: float,
    bug_rate: float,
    story_points: int
) -> float:
    """
    KPI Score Formula (0-100):
    - Tickets Resolved:     25 pts (max 20 tickets = full score)
    - Avg Resolution Time:  25 pts (lower is better, <24hrs = full)
    - On-time Delivery:     25 pts (direct percentage)
    - Bug Rate:             15 pts (lower is better)
    - Story Points:         10 pts (max 50 pts = full score)
    """
    score = 0.0

    # Tickets resolved (max 25 pts)
    score += min(tickets_resolved / 20.0, 1.0) * 25

    # Resolution time (max 25 pts) - 24hrs = full, 168hrs (1 week) = 0
    if avg_resolution_hrs <= 24:
        score += 25
    elif avg_resolution_hrs >= 168:
        score += 0
    else:
        score += max(0, (168 - avg_resolution_hrs) / (168 - 24)) * 25

    # On-time delivery (max 25 pts)
    score += (on_time_rate / 100.0) * 25

    # Bug rate (max 15 pts) - lower is better
    score += max(0, (1 - bug_rate)) * 15

    # Story points (max 10 pts)
    score += min(story_points / 50.0, 1.0) * 10

    return round(score, 2)


def compute_developer_kpi(developer_id: int, month: int, year: int, db: Session) -> dict:
    """Compute all KPI metrics for a developer for a given month"""

    # Date range
    from calendar import monthrange
    _, last_day = monthrange(year, month)
    start = datetime(year, month, 1)
    end = datetime(year, month, last_day, 23, 59, 59)

    # Tickets resolved in period
    resolved = db.query(Ticket).filter(
        and_(
            Ticket.assigned_to_id == developer_id,
            Ticket.status.in_([TicketStatus.DONE, TicketStatus.CLOSED]),
            Ticket.resolved_at >= start,
            Ticket.resolved_at <= end
        )
    ).all()

    tickets_resolved = len(resolved)

    # Average resolution time (hours)
    resolution_times = []
    for t in resolved:
        if t.resolved_at and t.created_at:
            delta = (t.resolved_at - t.created_at).total_seconds() / 3600
            resolution_times.append(delta)
    avg_resolution_hrs = sum(resolution_times) / len(resolution_times) if resolution_times else 0

    # On-time delivery rate
    on_time = sum(1 for t in resolved if t.due_date and t.resolved_at and t.resolved_at <= t.due_date)
    tickets_with_due = sum(1 for t in resolved if t.due_date)
    on_time_rate = (on_time / tickets_with_due * 100) if tickets_with_due > 0 else 100.0

    # Bug rate (reopened / resolved)
    reopened = db.query(ActivityLog).filter(
        and_(
            ActivityLog.user_id == developer_id,
            ActivityLog.action == ActivityAction.REOPENED,
            ActivityLog.created_at >= start,
            ActivityLog.created_at <= end
        )
    ).count()
    bug_rate = (reopened / tickets_resolved) if tickets_resolved > 0 else 0

    # Tickets reopened
    tickets_reopened = reopened

    # Story points completed
    story_points = sum(t.story_points or 0 for t in resolved)

    # Total comments (collaboration metric)
    total_comments = db.query(Comment).filter(
        and_(
            Comment.author_id == developer_id,
            Comment.created_at >= start,
            Comment.created_at <= end
        )
    ).count()

    # Calculate final KPI score
    kpi_score = calculate_kpi_score(
        tickets_resolved, avg_resolution_hrs,
        on_time_rate, bug_rate, story_points
    )

    return {
        "developer_id": developer_id,
        "period_month": month,
        "period_year": year,
        "tickets_resolved": tickets_resolved,
        "tickets_reopened": tickets_reopened,
        "avg_resolution_time_hrs": round(avg_resolution_hrs, 2),
        "story_points_completed": story_points,
        "on_time_delivery_rate": round(on_time_rate, 2),
        "bug_rate": round(bug_rate, 4),
        "total_comments": total_comments,
        "kpi_score": kpi_score
    }


def upsert_kpi_record(developer_id: int, month: int, year: int, db: Session) -> KPIRecord:
    """Compute and save/update KPI record"""
    metrics = compute_developer_kpi(developer_id, month, year, db)

    record = db.query(KPIRecord).filter(
        and_(
            KPIRecord.developer_id == developer_id,
            KPIRecord.period_month == month,
            KPIRecord.period_year == year
        )
    ).first()

    if record:
        for key, value in metrics.items():
            setattr(record, key, value)
    else:
        record = KPIRecord(**metrics)
        db.add(record)

    db.commit()
    db.refresh(record)
    return record
