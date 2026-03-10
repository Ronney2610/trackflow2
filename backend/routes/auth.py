"""
Authentication Routes - Login, Register, Profile
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import User, UserRole, Team
from schemas import LoginRequest, TokenResponse, UserCreate, UserOut
from utils.auth import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter()


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=payload.name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        team_id=payload.team_id
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Login and get JWT token"""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    token = create_access_token(data={"sub": str(user.id)})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role.value
        }
    }


@router.get("/me", response_model=UserOut)
def get_profile(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return current_user


@router.post("/seed-admin")
def seed_admin(db: Session = Depends(get_db)):
    """Create default admin user (run once during setup)"""
    existing = db.query(User).filter(User.email == "admin@trackflow.com").first()
    if existing:
        return {"message": "Admin already exists", "email": "admin@trackflow.com"}

    # Create default team
    team = Team(name="Engineering", description="Core Engineering Team")
    db.add(team)
    db.flush()

    admin = User(
        name="Admin User",
        email="admin@trackflow.com",
        hashed_password=hash_password("admin123"),
        role=UserRole.ADMIN,
        team_id=team.id
    )
    db.add(admin)
    db.commit()

    return {
        "message": "✅ Admin user created successfully",
        "email": "admin@trackflow.com",
        "password": "admin123",
        "note": "Change password after first login!"
    }
