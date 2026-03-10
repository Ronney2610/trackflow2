"""
TrackFlow - All Database Models
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


# ─── ENUMS ────────────────────────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MANAGER = "manager"
    DEVELOPER = "developer"
    VIEWER = "viewer"

class TicketType(str, enum.Enum):
    IT_ISSUE = "IT Issue"
    BUSINESS_ISSUE = "Business Issue"
    PRODUCT_DEVELOPMENT = "Product Development"
    CHANGE_REQUEST = "Change Request"
    BUG = "Bug"

class TicketPriority(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class TicketStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    TESTING = "testing"
    DONE = "done"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class SprintStatus(str, enum.Enum):
    PLANNED = "planned"
    ACTIVE = "active"
    COMPLETED = "completed"

class ActivityAction(str, enum.Enum):
    CREATED = "created"
    UPDATED = "updated"
    STATUS_CHANGED = "status_changed"
    ASSIGNED = "assigned"
    COMMENTED = "commented"
    PRIORITY_CHANGED = "priority_changed"
    RESOLVED = "resolved"
    REOPENED = "reopened"


# ─── MODELS ───────────────────────────────────────────────────────────────────

class Team(Base):
    __tablename__ = "teams"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    members     = relationship("User", back_populates="team")
    projects    = relationship("Project", back_populates="team")


class User(Base):
    __tablename__ = "users"

    id             = Column(Integer, primary_key=True, index=True)
    name           = Column(String(100), nullable=False)
    email          = Column(String(150), unique=True, index=True, nullable=False)
    hashed_password= Column(String(255), nullable=False)
    role           = Column(Enum(UserRole), default=UserRole.DEVELOPER)
    team_id        = Column(Integer, ForeignKey("teams.id"), nullable=True)
    is_active      = Column(Boolean, default=True)
    avatar_url     = Column(String(255), nullable=True)
    created_at     = Column(DateTime(timezone=True), server_default=func.now())

    team                = relationship("Team", back_populates="members")
    assigned_tickets    = relationship("Ticket", foreign_keys="Ticket.assigned_to_id", back_populates="assignee")
    reported_tickets    = relationship("Ticket", foreign_keys="Ticket.reporter_id", back_populates="reporter")
    comments            = relationship("Comment", back_populates="author")
    activity_logs       = relationship("ActivityLog", back_populates="user")
    kpi_records         = relationship("KPIRecord", back_populates="developer")


class Project(Base):
    __tablename__ = "projects"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(150), nullable=False)
    key         = Column(String(10), unique=True, nullable=False)  # e.g. "TF", "DEV"
    description = Column(Text, nullable=True)
    team_id     = Column(Integer, ForeignKey("teams.id"), nullable=True)
    manager_id  = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_active   = Column(Boolean, default=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    team        = relationship("Team", back_populates="projects")
    manager     = relationship("User", foreign_keys=[manager_id])
    sprints     = relationship("Sprint", back_populates="project")
    tickets     = relationship("Ticket", back_populates="project")


class Sprint(Base):
    __tablename__ = "sprints"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(150), nullable=False)
    project_id  = Column(Integer, ForeignKey("projects.id"), nullable=False)
    goal        = Column(Text, nullable=True)
    status      = Column(Enum(SprintStatus), default=SprintStatus.PLANNED)
    start_date  = Column(DateTime(timezone=True), nullable=True)
    end_date    = Column(DateTime(timezone=True), nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    project     = relationship("Project", back_populates="sprints")
    tickets     = relationship("Ticket", back_populates="sprint")


class Ticket(Base):
    __tablename__ = "tickets"

    id              = Column(Integer, primary_key=True, index=True)
    ticket_number   = Column(String(20), unique=True, index=True)  # e.g. TF-001
    title           = Column(String(255), nullable=False)
    description     = Column(Text, nullable=True)
    type            = Column(Enum(TicketType), nullable=False)
    priority        = Column(Enum(TicketPriority), default=TicketPriority.MEDIUM)
    status          = Column(Enum(TicketStatus), default=TicketStatus.OPEN)
    story_points    = Column(Integer, default=0)

    project_id      = Column(Integer, ForeignKey("projects.id"), nullable=False)
    sprint_id       = Column(Integer, ForeignKey("sprints.id"), nullable=True)
    assigned_to_id  = Column(Integer, ForeignKey("users.id"), nullable=True)
    reporter_id     = Column(Integer, ForeignKey("users.id"), nullable=False)

    due_date        = Column(DateTime(timezone=True), nullable=True)
    resolved_at     = Column(DateTime(timezone=True), nullable=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(DateTime(timezone=True), onupdate=func.now())

    project         = relationship("Project", back_populates="tickets")
    sprint          = relationship("Sprint", back_populates="tickets")
    assignee        = relationship("User", foreign_keys=[assigned_to_id], back_populates="assigned_tickets")
    reporter        = relationship("User", foreign_keys=[reporter_id], back_populates="reported_tickets")
    comments        = relationship("Comment", back_populates="ticket", cascade="all, delete-orphan")
    activity_logs   = relationship("ActivityLog", back_populates="ticket", cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"

    id          = Column(Integer, primary_key=True, index=True)
    ticket_id   = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    author_id   = Column(Integer, ForeignKey("users.id"), nullable=False)
    content     = Column(Text, nullable=False)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())

    ticket      = relationship("Ticket", back_populates="comments")
    author      = relationship("User", back_populates="comments")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id          = Column(Integer, primary_key=True, index=True)
    ticket_id   = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    user_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    action      = Column(Enum(ActivityAction), nullable=False)
    old_value   = Column(String(100), nullable=True)
    new_value   = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    ticket      = relationship("Ticket", back_populates="activity_logs")
    user        = relationship("User", back_populates="activity_logs")


class KPIRecord(Base):
    __tablename__ = "kpi_records"

    id                      = Column(Integer, primary_key=True, index=True)
    developer_id            = Column(Integer, ForeignKey("users.id"), nullable=False)
    period_month            = Column(Integer, nullable=False)   # 1-12
    period_year             = Column(Integer, nullable=False)
    tickets_resolved        = Column(Integer, default=0)
    tickets_reopened        = Column(Integer, default=0)
    avg_resolution_time_hrs = Column(Float, default=0.0)
    story_points_completed  = Column(Integer, default=0)
    on_time_delivery_rate   = Column(Float, default=0.0)   # percentage
    bug_rate                = Column(Float, default=0.0)   # bugs/total
    total_comments          = Column(Integer, default=0)
    kpi_score               = Column(Float, default=0.0)   # calculated score
    created_at              = Column(DateTime(timezone=True), server_default=func.now())
    updated_at              = Column(DateTime(timezone=True), onupdate=func.now())

    developer   = relationship("User", back_populates="kpi_records")
