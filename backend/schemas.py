from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: UUID
    total_area_owned: float
    created_at: datetime
    is_active: bool = True

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class GPSLogCreate(BaseModel):
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    speed: Optional[float] = None

class TerritoryResponse(BaseModel):
    id: UUID
    owner_id: UUID
    area_size: float
    created_at: datetime
    last_captured_at: datetime

    class Config:
        from_attributes = True

class AchievementResponse(BaseModel):
    id: UUID
    achievement_type: str
    earned_at: datetime

    class Config:
        from_attributes = True
