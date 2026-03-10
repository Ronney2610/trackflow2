"""KPI Routes - Developer Performance Analytics"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from database import get_db
from models import User, KPIRecord, UserRole
from schemas import KPIOut
from utils.auth import get_current_user
from utils.kpi_engine import upsert_kpi_record, compute_developer_kpi

router = APIRouter()

@router.get("/developer/{developer_id}", response_model=List[KPIOut])
def get_developer_kpi(
    developer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all KPI records for a developer"""
    if current_user.role == UserRole.DEVELOPER and current_user.id != developer_id:
        raise HTTPException(403, "Can only view your own KPI")
    records = db.query(KPIRecord).filter(KPIRecord.developer_id == developer_id).order_by(
        KPIRecord.period_year.desc(), KPIRecord.period_month.desc()
    ).all()
    return records

@router.post("/calculate/{developer_id}")
def calculate_kpi(
    developer_id: int,
    month: int = Query(default=None),
    year: int = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Calculate and save KPI for a developer for given month/year"""
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(403, "Only Admin/Manager can trigger KPI calculation")
    now = datetime.utcnow()
    month = month or now.month
    year = year or now.year
    developer = db.query(User).filter(User.id == developer_id).first()
    if not developer:
        raise HTTPException(404, "Developer not found")
    record = upsert_kpi_record(developer_id, month, year, db)
    return {"message": "KPI calculated", "kpi_score": record.kpi_score, "record_id": record.id}

@router.get("/team-leaderboard")
def team_leaderboard(
    month: int = Query(default=None),
    year: int = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get team KPI leaderboard"""
    now = datetime.utcnow()
    month = month or now.month
    year = year or now.year
    records = db.query(KPIRecord).filter(
        KPIRecord.period_month == month,
        KPIRecord.period_year == year
    ).order_by(KPIRecord.kpi_score.desc()).all()
    return [
        {
            "rank": i + 1,
            "developer_id": r.developer_id,
            "developer_name": r.developer.name if r.developer else "Unknown",
            "kpi_score": r.kpi_score,
            "tickets_resolved": r.tickets_resolved,
            "avg_resolution_hrs": r.avg_resolution_time_hrs,
            "on_time_rate": r.on_time_delivery_rate,
            "story_points": r.story_points_completed
        }
        for i, r in enumerate(records)
    ]

@router.get("/all-developers")
def all_developers_kpi(
    month: int = Query(default=None),
    year: int = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Live-compute KPI for all active developers"""
    if current_user.role not in [UserRole.ADMIN, UserRole.MANAGER]:
        raise HTTPException(403, "Insufficient permissions")
    now = datetime.utcnow()
    month = month or now.month
    year = year or now.year
    developers = db.query(User).filter(
        User.role == UserRole.DEVELOPER, User.is_active == True
    ).all()
    results = []
    for dev in developers:
        metrics = compute_developer_kpi(dev.id, month, year, db)
        metrics["developer_name"] = dev.name
        metrics["developer_email"] = dev.email
        results.append(metrics)
    results.sort(key=lambda x: x["kpi_score"], reverse=True)
    return results
