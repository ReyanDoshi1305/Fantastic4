from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class ReportBase(BaseModel):
    photo_url: str
    latitude: float
    longitude: float


class ReportCreate(ReportBase):
    pass


class Report(ReportBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    pass


class User(UserBase):
    id: int
    credits: int
    reports: List[Report] = []

    class Config:
        from_attributes = True
