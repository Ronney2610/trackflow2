"""
Database Configuration - SQLAlchemy + SQLite (easily switchable to PostgreSQL)
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Change this to PostgreSQL for production:
# DATABASE_URL = "postgresql://user:password@localhost/trackflow"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./trackflow.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
