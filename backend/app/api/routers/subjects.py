from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import get_db, get_current_user
from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectOut
from typing import List

router = APIRouter(tags=["subjects"])

@router.post("/", response_model=SubjectOut)
def create_subject(payload: SubjectCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    subject = Subject(name=payload.name)
    db.add(subject)
    db.commit()
    db.refresh(subject)
    return subject

@router.get("/", response_model=List[SubjectOut])
def list_subjects(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(Subject).all()
