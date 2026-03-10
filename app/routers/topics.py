from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/topics", tags=["topics"])

@router.get("/", response_model=List[schemas.TopicListResponse])
def get_topics(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    # Получаем все темы с подсчетом количества сообщений
    topics = db.query(
        models.Topic,
        func.count(models.Post.id).label("message_count")
    ).outerjoin(
        models.Post, models.Topic.id == models.Post.topic_id
    ).group_by(
        models.Topic.id
    ).order_by(
        models.Topic.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    result = []
    for topic, message_count in topics:
        topic_dict = {
            "id": topic.id,
            "title": topic.title,
            "username": topic.author.username,
            "message_count": message_count,
            "created_at": topic.created_at
        }
        result.append(topic_dict)
    
    return result

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.TopicResponse)
def create_topic(
    topic: schemas.TopicCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Создаем новую тему
    db_topic = models.Topic(
        title=topic.title,
        content=topic.content,
        author_id=current_user.id
    )
    db.add(db_topic)
    db.commit()
    db.refresh(db_topic)
    
    # Добавляем username для ответа
    response = schemas.TopicResponse.from_orm(db_topic)
    response.username = current_user.username
    return response

@router.get("/{topic_id}", response_model=schemas.TopicDetailResponse)
def get_topic(
    topic_id: int,
    db: Session = Depends(get_db)
):
    # Получаем тему
    topic = db.query(models.Topic).filter(models.Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Тема не найдена"
        )
    
    # Получаем все сообщения темы с именами авторов
    posts = db.query(
        models.Post
    ).filter(
        models.Post.topic_id == topic_id
    ).order_by(
        models.Post.created_at.asc()
    ).all()
    
    # Преобразуем в ответ
    response = schemas.TopicDetailResponse.from_orm(topic)
    response.username = topic.author.username
    response.posts = []
    
    for post in posts:
        post_response = schemas.PostResponse.from_orm(post)
        post_response.username = post.author.username
        response.posts.append(post_response)
    
    return response