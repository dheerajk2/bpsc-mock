# app/schemas/mocktest.py
from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict

class MockTestSectionCreate(BaseModel):
    name: str
    topic_id: Optional[int] = None
    num_questions: int = Field(gt=0)
    difficulty_mix: Optional[dict] = None
    marks_per_q: float = 1.0

class MockTestCreate(BaseModel):
    title: str
    description: Optional[str] = None
    subject_id: Optional[int] = None
    duration_minutes: int = 60
    negative_mark_per_q: float = 0.0
    total_marks: Optional[float] = None
    shuffle_options: bool = True
    sections: List[MockTestSectionCreate] = []

class MockTestOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    subject_id: Optional[int]
    duration_minutes: int
    negative_mark_per_q: float
    total_marks: Optional[float]
    shuffle_options: bool
    created_at: datetime
    class Config:
        from_attributes = True

class MockTestQuestionOut(BaseModel):
    id: int
    question_id: int
    order_index: int
    marks_override: Optional[float]
    class Config:
        from_attributes = True

# User flow
class StartAttemptResponse(BaseModel):
    attempt_id: int
    mock_test_id: int
    time_left_seconds: int

class NextQuestionOut(BaseModel):
    question_id: int
    stem: str
    options: list[dict]  # [{"id":..., "text":...}]
    index: int
    total: int

class AnswerIn(BaseModel):
    option_id: Optional[int] = None  # allow skip

class AttemptResultOut(BaseModel):
    attempt_id: int
    total_score: float
    correct_count: int
    wrong_count: int
    skipped_count: int
    breakdown_by_section: dict

class AttemptSummaryOut(BaseModel):
    id: int
    mock_test_id: int
    status: Literal["in_progress","submitted","expired"]
    total_score: Optional[float]
    started_at: datetime
    submitted_at: Optional[datetime]
    class Config:
        from_attributes = True

class NextQuestionOut(BaseModel):
    question_id: int
    text: str
    options: Dict[str, str]  # {"A": "...", "B": "...", "C": "...", "D": "..."}
    index: int
    total: int

class AnswerIn(BaseModel):
    choice: Optional[Literal["A","B","C","D"]] = None  # allow skip by sending null

