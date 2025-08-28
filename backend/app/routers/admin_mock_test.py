# app/routers/admin_mock_tests.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.schemas.mocktest import MockTestCreate, MockTestOut, MockTestQuestionOut
from app.models.mocktest import MockTest, MockTestSection, MockTestQuestion
from app.services.test_services import assemble_mock_test

# from app.core.security import get_current_admin  # plug your admin auth
def get_current_admin():
    # TEMP stub - replace with real auth
    class Admin: id = 1
    return Admin()

router = APIRouter(prefix="/admin/mock-tests", tags=["admin:mock-tests"])

@router.post("", response_model=MockTestOut, status_code=201)
def create_mock_test(payload: MockTestCreate, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    mt = MockTest(
        title=payload.title,
        description=payload.description,
        subject_id=payload.subject_id,
        duration_minutes=payload.duration_minutes,
        negative_mark_per_q=payload.negative_mark_per_q,
        total_marks=payload.total_marks,
        shuffle_options=payload.shuffle_options,
        created_by_id=admin.id,
    )
    db.add(mt)
    db.flush()
    for s in payload.sections:
        db.add(MockTestSection(
            mock_test_id=mt.id,
            name=s.name,
            topic_id=s.topic_id,
            num_questions=s.num_questions,
            difficulty_mix=s.difficulty_mix,
            marks_per_q=s.marks_per_q,
        ))
    db.commit()
    db.refresh(mt)
    return mt

@router.get("", response_model=List[MockTestOut])
def list_mock_tests(db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    return db.query(MockTest).order_by(MockTest.created_at.desc()).all()

@router.get("/{mock_test_id}", response_model=MockTestOut)
def get_mock_test(mock_test_id: int, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    mt = db.get(MockTest, mock_test_id)
    if not mt:
        raise HTTPException(status_code=404, detail="Mock test not found")
    return mt

@router.post("/{mock_test_id}/assemble")
def assemble(mock_test_id: int, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    count = assemble_mock_test(db, mock_test_id)
    return {"mock_test_id": mock_test_id, "questions_assigned": count}

@router.get("/{mock_test_id}/questions", response_model=List[MockTestQuestionOut])
def get_questions(mock_test_id: int, db: Session = Depends(get_db), admin=Depends(get_current_admin)):
    rows = db.query(MockTestQuestion).filter_by(mock_test_id=mock_test_id)\
            .order_by(MockTestQuestion.order_index.asc()).all()
    return rows
