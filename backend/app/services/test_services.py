# app/services/test_services.py
from datetime import datetime, timezone
from typing import Sequence
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from app.models.mocktest import (
    MockTest, MockTestSection, MockTestQuestion, TestAttempt, AttemptAnswer
)
from app.models.question import Question  # assuming Option model exists

def assemble_mock_test(db: Session, mock_test_id: int) -> int:
    """
    Build MockTestQuestion entries per section rules by sampling from Question.
    This is a basic sampler; adjust filters (topic/difficulty) as per your schema.
    """
    mt: MockTest = db.get(MockTest, mock_test_id)
    assert mt, "MockTest not found"

    # clear existing
    db.query(MockTestQuestion).filter_by(mock_test_id=mock_test_id).delete()

    order_idx = 1
    for section in mt.sections:
        q = db.query(Question).filter(Question.subject_id == mt.subject_id)
        if section.topic_id:
            q = q.filter(Question.topic_id == section.topic_id)
        # Optional: difficulty_mix support (simplified: ignore percentages, just sample)
        candidates: list[Question] = q.order_by(func.random()).limit(section.num_questions).all()
        for qu in candidates:
            db.add(MockTestQuestion(
                mock_test_id=mock_test_id,
                question_id=qu.id,
                order_index=order_idx,
            ))
            order_idx += 1

    db.commit()
    return order_idx - 1  # number of questions


def start_attempt(db: Session, mock_test_id: int, user_id: int) -> TestAttempt:
    mt: MockTest = db.get(MockTest, mock_test_id)
    if not mt:
        raise ValueError("Mock test not found")
    now = datetime.utcnow()
    attempt = TestAttempt(
        mock_test_id=mock_test_id,
        user_id=user_id,
        started_at=now,
        expires_at=TestAttempt.compute_expiry(now, mt.duration_minutes),
        status="in_progress",
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)
    return attempt


def get_ordered_questions(db: Session, mock_test_id: int) -> Sequence[MockTestQuestion]:
    return db.query(MockTestQuestion).filter_by(mock_test_id=mock_test_id)\
             .order_by(MockTestQuestion.order_index.asc()).all()


def next_question_payload(db: Session, attempt: TestAttempt):
    ordered = db.query(MockTestQuestion).filter_by(mock_test_id=attempt.mock_test_id)\
              .order_by(MockTestQuestion.order_index.asc()).all()
    answered_qids = {a.question_id for a in attempt.answers}
    for idx, mtq in enumerate(ordered, start=1):
        if mtq.question_id not in answered_qids:
            q = db.get(Question, mtq.question_id)
            return {
                "question_id": q.id,
                "text": q.text,
                "options": {
                    "A": q.option_a,
                    "B": q.option_b,
                    "C": q.option_c,
                    "D": q.option_d,
                },
                "index": idx,
                "total": len(ordered),
            }
    return None

def score_attempt(db: Session, attempt: TestAttempt) -> dict:
    mt = attempt.mock_test
    total = 0.0
    correct = wrong = skipped = 0
    for ans in attempt.answers:
        if ans.selected_option is None:
            skipped += 1
            ans.is_correct = None
            ans.marks_awarded = 0.0
        else:
            q = db.get(Question, ans.question_id)
            is_correct = (ans.selected_option == q.correct_option)
            ans.is_correct = is_correct
            if is_correct:
                marks = 1.0
                ans.marks_awarded = marks
                total += marks
                correct += 1
            else:
                penalty = mt.negative_mark_per_q or 0.0
                ans.marks_awarded = -penalty
                total -= penalty
                wrong += 1
    attempt.total_score = max(total, 0.0)
    attempt.status = "submitted"
    from datetime import datetime
    attempt.submitted_at = datetime.utcnow()
    db.commit()
    return {
        "total_score": attempt.total_score,
        "correct_count": correct,
        "wrong_count": wrong,
        "skipped_count": skipped,
        "breakdown_by_section": {},
    }