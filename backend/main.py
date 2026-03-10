"""
TrackFlow - JIRA Alternative
Main FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from database import engine, Base
from routes import auth, users, tickets, projects, sprints, comments, kpi, dashboard

# Create all tables on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully")
    yield
    print("🔴 Application shutting down")

app = FastAPI(
    title="TrackFlow API",
    description="JIRA Alternative - Project & Issue Tracking with Developer KPI",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routes
app.include_router(auth.router,       prefix="/api/auth",     tags=["Authentication"])
app.include_router(users.router,      prefix="/api/users",    tags=["Users"])
app.include_router(projects.router,   prefix="/api/projects", tags=["Projects"])
app.include_router(sprints.router,    prefix="/api/sprints",  tags=["Sprints"])
app.include_router(tickets.router,    prefix="/api/tickets",  tags=["Tickets"])
app.include_router(comments.router,   prefix="/api/comments", tags=["Comments"])
app.include_router(kpi.router,        prefix="/api/kpi",      tags=["KPI & Analytics"])
app.include_router(dashboard.router,  prefix="/api/dashboard",tags=["Dashboard"])

@app.get("/")
def root():
    return {
        "message": "TrackFlow API is running 🚀",
        "docs": "/docs",
        "version": "1.0.0"
    }
