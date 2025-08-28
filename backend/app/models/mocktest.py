# app/models/mocktest.py
from datetime import datetime, timedelta
from sqlalchemy import (
    Column, Integer, String, Text, ForeignKey, DateTime, Boolean, Float, JSON, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.db.base import Base  # your declarative base
from app.models.subject import Subject  # you already have these
from app.models.question import Question  # assumes Question + Option models exist
from app.models.user import User  # your auth user model

class MockTest(Base):
    __tablename__ = "mock_tests"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    subject_id: Mapped[int | None] = mapped_column(ForeignKey("subjects.id", ondelete="SET NULL"))
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=60)
    negative_mark_per_q: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_marks: Mapped[float | None] = mapped_column(Float)
    shuffle_options: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    subject = relationship(Subject, lazy="joined")
    created_by = relationship(User, lazy="joined")
    sections = relationship("MockTestSection", back_populates="mock_test", cascade="all, delete-orphan")
    questions = relationship("MockTestQuestion", back_populates="mock_test", cascade="all, delete-orphan")


class MockTestSection(Base):
    __tablename__ = "mock_test_sections"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mock_test_id: Mapped[int] = mapped_column(ForeignKey("mock_tests.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    topic_id: Mapped[int | None] = mapped_column(ForeignKey("topics.id", ondelete="SET NULL"))
    num_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    difficulty_mix: Mapped[dict | None] = mapped_column(JSON)  # e.g. {"easy":40,"medium":40,"hard":20}
    marks_per_q: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)

    mock_test = relationship("MockTest", back_populates="sections")


class MockTestQuestion(Base):
    __tablename__ = "mock_test_questions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mock_test_id: Mapped[int] = mapped_column(ForeignKey("mock_tests.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    marks_override: Mapped[float | None] = mapped_column(Float)

    mock_test = relationship("MockTest", back_populates="questions")
    question = relationship(Question, lazy="joined")

    __table_args__ = (
        UniqueConstraint("mock_test_id", "question_id", name="uq_mocktest_question"),
        Index("ix_mocktest_order", "mock_test_id", "order_index"),
    )


class TestAttempt(Base):
    __tablename__ = "test_attempts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    mock_test_id: Mapped[int] = mapped_column(ForeignKey("mock_tests.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime)
    total_score: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(20), default="in_progress")  # in_progress|submitted|expired

    mock_test = relationship("MockTest", lazy="joined")
    user = relationship(User, lazy="joined")
    answers = relationship("AttemptAnswer", back_populates="attempt", cascade="all, delete-orphan")

    @staticmethod
    def compute_expiry(started_at: datetime, duration_minutes: int) -> datetime:
        return started_at + timedelta(minutes=duration_minutes)


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"

    id = Column(Integer, primary_key=True)
    test_attempt_id = Column(Integer, ForeignKey("test_attempts.id", ondelete="CASCADE"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)

    # store selected choice as one of "A","B","C","D"
    selected_option = Column(String(1), nullable=True)

    is_correct = Column(Boolean)
    marks_awarded = Column(Float)

    attempt = relationship("TestAttempt", back_populates="answers")
    # optional: relationship to question if you want joined loads
    # question = relationship("Question")

    __table_args__ = (
        UniqueConstraint("test_attempt_id", "question_id", name="uq_attempt_question"),
    )
