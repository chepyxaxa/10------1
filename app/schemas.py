from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List

# ---------- User схемы ----------
class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# ---------- Token схемы ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None

# ---------- Post схемы ----------
class PostBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)

class PostCreate(PostBase):
    pass

class PostResponse(PostBase):
    id: int
    author_id: int
    topic_id: int
    created_at: datetime
    username: str  # Добавляем имя автора для ответа
    
    class Config:
        from_attributes = True

# ---------- Topic схемы ----------
class TopicBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    content: str = Field(..., min_length=1, max_length=50000)

class TopicCreate(TopicBase):
    pass

class TopicResponse(TopicBase):
    id: int
    author_id: int
    created_at: datetime
    updated_at: datetime
    username: str  # Имя автора
    
    class Config:
        from_attributes = True

class TopicListResponse(BaseModel):
    id: int
    title: str
    username: str
    message_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class TopicDetailResponse(TopicBase):
    id: int
    author_id: int
    created_at: datetime
    updated_at: datetime
    username: str
    posts: List[PostResponse]
    
    class Config:
        from_attributes = True