from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import get_db, get_current_user
from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionOut
from typing import List

router = APIRouter(tags=["questions"])

@router.post("/", response_model=QuestionOut)
def create_question(payload: QuestionCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    q = Question(**payload.dict())
    db.add(q)
    db.commit()
    db.refresh(q)
    return q

@router.get("/", response_model=List[QuestionOut])
def list_questions(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(Question).all()
