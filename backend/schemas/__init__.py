"""
Pydantic Schemas - Request/Response Models
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from models import UserRole, TicketType, TicketPriority, TicketStatus, SprintStatus


# ─── AUTH ─────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


# ─── TEAM ─────────────────────────────────────────────────────────────────────

class TeamCreate(BaseModel):
    name: str
    description: Optional[str] = None

class TeamOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime
    class Config: from_attributes = True


# ─── USER ─────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.DEVELOPER
    team_id: Optional[int] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[UserRole] = None
    team_id: Optional[int] = None
    is_active: Optional[bool] = None

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    team_id: Optional[int]
    is_active: bool
    avatar_url: Optional[str]
    created_at: datetime
    class Config: from_attributes = True

class UserSummary(BaseModel):
    id: int
    name: str
    email: str
    role: UserRole
    class Config: from_attributes = True


# ─── PROJECT ──────────────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    name: str
    key: str
    description: Optional[str] = None
    team_id: Optional[int] = None
    manager_id: Optional[int] = None

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    manager_id: Optional[int] = None
    is_active: Optional[bool] = None

class ProjectOut(BaseModel):
    id: int
    name: str
    key: str
    description: Optional[str]
    team_id: Optional[int]
    manager_id: Optional[int]
    is_active: bool
    created_at: datetime
    class Config: from_attributes = True


# ─── SPRINT ───────────────────────────────────────────────────────────────────

class SprintCreate(BaseModel):
    name: str
    project_id: int
    goal: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class SprintUpdate(BaseModel):
    name: Optional[str] = None
    goal: Optional[str] = None
    status: Optional[SprintStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class SprintOut(BaseModel):
    id: int
    name: str
    project_id: int
    goal: Optional[str]
    status: SprintStatus
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    created_at: datetime
    class Config: from_attributes = True


# ─── TICKET ───────────────────────────────────────────────────────────────────

class TicketCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: TicketType
    priority: TicketPriority = TicketPriority.MEDIUM
    project_id: int
    sprint_id: Optional[int] = None
    assigned_to_id: Optional[int] = None
    story_points: Optional[int] = 0
    due_date: Optional[datetime] = None

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[TicketType] = None
    priority: Optional[TicketPriority] = None
    status: Optional[TicketStatus] = None
    sprint_id: Optional[int] = None
    assigned_to_id: Optional[int] = None
    story_points: Optional[int] = None
    due_date: Optional[datetime] = None

class TicketOut(BaseModel):
    id: int
    ticket_number: str
    title: str
    description: Optional[str]
    type: TicketType
    priority: TicketPriority
    status: TicketStatus
    story_points: int
    project_id: int
    sprint_id: Optional[int]
    assigned_to_id: Optional[int]
    reporter_id: int
    due_date: Optional[datetime]
    resolved_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]
    assignee: Optional[UserSummary]
    reporter: Optional[UserSummary]
    class Config: from_attributes = True

class TicketListOut(BaseModel):
    id: int
    ticket_number: str
    title: str
    type: TicketType
    priority: TicketPriority
    status: TicketStatus
    story_points: int
    assignee: Optional[UserSummary]
    due_date: Optional[datetime]
    created_at: datetime
    class Config: from_attributes = True


# ─── COMMENT ──────────────────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    ticket_id: int
    content: str

class CommentOut(BaseModel):
    id: int
    ticket_id: int
    content: str
    author: UserSummary
    created_at: datetime
    updated_at: Optional[datetime]
    class Config: from_attributes = True


# ─── ACTIVITY LOG ─────────────────────────────────────────────────────────────

class ActivityLogOut(BaseModel):
    id: int
    action: str
    old_value: Optional[str]
    new_value: Optional[str]
    description: Optional[str]
    user: UserSummary
    created_at: datetime
    class Config: from_attributes = True


# ─── KPI ──────────────────────────────────────────────────────────────────────

class KPIOut(BaseModel):
    id: int
    developer_id: int
    period_month: int
    period_year: int
    tickets_resolved: int
    tickets_reopened: int
    avg_resolution_time_hrs: float
    story_points_completed: int
    on_time_delivery_rate: float
    bug_rate: float
    total_comments: int
    kpi_score: float
    developer: Optional[UserSummary]
    class Config: from_attributes = True


# ─── DASHBOARD ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    critical_tickets: int
    overdue_tickets: int
    tickets_by_type: dict
    tickets_by_priority: dict
    recent_tickets: List[TicketListOut]
    top_developers: List[dict]
