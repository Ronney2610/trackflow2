"""Comments Routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from database import get_db
from models import Comment, ActivityLog, ActivityAction, User, Ticket
from schemas import CommentCreate, CommentOut
from utils.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=CommentOut, status_code=201)
def add_comment(payload: CommentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ticket = db.query(Ticket).filter(Ticket.id == payload.ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    comment = Comment(ticket_id=payload.ticket_id, author_id=current_user.id, content=payload.content)
    db.add(comment)
    log = ActivityLog(
        ticket_id=payload.ticket_id, user_id=current_user.id,
        action=ActivityAction.COMMENTED, desc=f"Added comment"
    )
    db.add(log)
    db.commit()
    db.refresh(comment)
    return comment

@router.get("/ticket/{ticket_id}", response_model=List[CommentOut])
def get_comments(ticket_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Comment).options(joinedload(Comment.author)).filter(
        Comment.ticket_id == ticket_id
    ).order_by(Comment.created_at.asc()).all()

@router.delete("/{comment_id}", status_code=204)
def delete_comment(comment_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    c = db.query(Comment).filter(Comment.id == comment_id).first()
    if not c:
        raise HTTPException(404, "Comment not found")
    if c.author_id != current_user.id:
        raise HTTPException(403, "Can only delete your own comments")
    db.delete(c)
    db.commit()
