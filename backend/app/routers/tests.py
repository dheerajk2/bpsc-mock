# app/routers/tests.py
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.mocktest import (
    StartAttemptResponse, NextQuestionOut, AnswerIn, AttemptResultOut, AttemptSummaryOut
)
from app.models.mocktest import MockTest, TestAttempt, AttemptAnswer, MockTestQuestion
from app.models.question import Question
from app.services.test_services import start_attempt, next_question_payload, score_attempt

# from app.core.security import get_current_user
def get_current_user():
    class U: id = 1
    return U()

router = APIRouter(prefix="/tests", tags=["tests"])

@router.post("/{mock_test_id}/start", response_model=StartAttemptResponse)
def start_test(mock_test_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    mt = db.get(MockTest, mock_test_id)
    if not mt:
        raise HTTPException(status_code=404, detail="Mock test not found")
    attempt = start_attempt(db, mock_test_id, user.id)
    time_left = int((attempt.expires_at - datetime.utcnow()).total_seconds())
    return StartAttemptResponse(
        attempt_id=attempt.id, mock_test_id=mock_test_id, time_left_seconds=max(time_left, 0)
    )

@router.get("/attempts/{attempt_id}/next", response_model=NextQuestionOut | None)
def next_question(attempt_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    attempt = db.get(TestAttempt, attempt_id)
    if not attempt or attempt.user_id != user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")
    if attempt.status != "in_progress":
        return None
    payload = next_question_payload(db, attempt)
    return payload

@router.post("/attempts/{attempt_id}/answer")
def answer(attempt_id: int, body: AnswerIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    attempt = db.get(TestAttempt, attempt_id)
    if not attempt or attempt.user_id != user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")

    nq = next_question_payload(db, attempt)
    if not nq:
        return {"message": "No pending questions"}
    qid = nq["question_id"]

    # Validate the choice letter (or None for skip)
    if body.choice is not None and body.choice not in ("A","B","C","D"):
        raise HTTPException(status_code=400, detail="Invalid choice")

    existing = db.query(AttemptAnswer).filter_by(test_attempt_id=attempt.id, question_id=qid).first()
    if existing:
        existing.selected_option = body.choice
    else:
        db.add(AttemptAnswer(test_attempt_id=attempt.id, question_id=qid, selected_option=body.choice))
    db.commit()
    return {"message": "Saved"}


@router.post("/attempts/{attempt_id}/submit", response_model=AttemptResultOut)
def submit(attempt_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    attempt = db.get(TestAttempt, attempt_id)
    if not attempt or attempt.user_id != user.id:
        raise HTTPException(status_code=404, detail="Attempt not found")
    result = score_attempt(db, attempt)
    return AttemptResultOut(
        attempt_id=attempt.id,
        total_score=float(result["total_score"] or 0.0),
        correct_count=result["correct_count"],
        wrong_count=result["wrong_count"],
        skipped_count=result["skipped_count"],
        breakdown_by_section=result["breakdown_by_section"],
    )

@router.get("/me/attempts", response_model=list[AttemptSummaryOut])
def my_attempts(db: Session = Depends(get_db), user=Depends(get_current_user)):
    rows = db.query(TestAttempt).filter_by(user_id=user.id).order_by(TestAttempt.started_at.desc()).all()
    return rows
