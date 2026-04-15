from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# Request schema for updating profile
class UserUpdate(BaseModel):
    location: Optional[str] = None
    interests: Optional[List[str]] = None
    name: Optional[str] = None
    mobile: Optional[str] = None

# Event Schemas
class EventCreate(BaseModel):
    name: str
    description: str
    date: datetime
    has_time: bool = True  # Default to True for organizer events
    city: str
    venue: str
    language: str
    genre: str
    category: str
    is_free: bool = True
    price: Optional[float] = None
    is_online: bool = False
    organizer_name: str
    poster_url: Optional[str] = None

class EventRead(BaseModel):
    id: str
    name: str
    description: str
    date: datetime
    has_time: bool = False  # NEW: Indicates if time is specified
    city: str
    venue: str
    language: str
    genre: str
    category: str
    is_free: bool
    price: Optional[float]
    is_online: bool
    organizer_name: str
    poster_url: Optional[str]
    source: str
    created_at: datetime

    class Config:
        populate_by_name = True

class EventFilter(BaseModel):
    city: Optional[str] = None
    genre: Optional[str] = None
    language: Optional[str] = None
    category: Optional[str] = None
    is_free: Optional[bool] = None
    is_online: Optional[bool] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    search: Optional[str] = None
