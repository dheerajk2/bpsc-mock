from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import get_db, get_current_user
from app.models.topic import Topic
from app.schemas.topic import TopicCreate, TopicOut
from typing import List

router = APIRouter(tags=["topics"])

@router.post("/", response_model=TopicOut)
def create_topic(payload: TopicCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    topic = Topic(**payload.dict())
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic

@router.get("/", response_model=List[TopicOut])
def list_topics(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(Topic).all()
