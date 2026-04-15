from enum import Enum
from typing import Optional, List
from datetime import datetime
from beanie import Document, Indexed
from pydantic import EmailStr, BaseModel, Field

class RoleEnum(str, Enum):
    user = "user"
    organizer = "organizer"
    admin = "admin"

class User(Document):
    email: EmailStr = Indexed(unique=True)
    hashed_password: str
    name: Optional[str] = None
    mobile: Optional[str] = None
    role: RoleEnum = RoleEnum.user
    
    # Profile fields
    location: Optional[str] = None
    interests: List[str] = [] 

    class Settings:
        name = "users"

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: Optional[str] = None
    mobile: Optional[str] = None
    role: RoleEnum = RoleEnum.user

class UserRead(BaseModel):
    id: str 
    email: EmailStr
    name: Optional[str] = None
    mobile: Optional[str] = None
    role: RoleEnum
    location: Optional[str]
    interests: List[str] = []

    class Config:
        populate_by_name = True

class Token(BaseModel):
    access_token: str
    token_type: str

# Event Models
class Event(Document):
    name: str
    description: str
    date: datetime
    has_time: bool = False  # NEW: Indicates if time is specified (not just date)
    city: str
    venue: str
    language: str
    genre: str  # Music, Tech, Sports, Arts, Comedy, Education, Business
    category: str  # Workshop, Concert, Meetup, Festival
    is_free: bool = True
    price: Optional[float] = None
    is_online: bool = False
    organizer_name: str
    organizer_id: Optional[str] = None  # If created by platform organizer
    poster_url: Optional[str] = None
    source: str = "platform"  # "platform" or "eventbrite" or "ticketmaster"
    external_id: Optional[str] = None  # ID from external API
    query_scopes: List[str] = Field(default_factory=lambda: ["base"])  # Scopes this event belongs to
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Enrichment tracking
    data_sources: List[str] = Field(default_factory=list)  # Empty by default, set explicitly
    enrichment_attempted: bool = False
    enrichment_timestamp: Optional[datetime] = None
    
    class Settings:
        name = "events"

# User Interaction Tracking
class UserInteraction(Document):
    user_id: str
    event_id: str
    viewed: bool = False
    saved: bool = False
    search_query: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Denormalized fields for faster analytics
    event_genre: Optional[str] = None
    event_category: Optional[str] = None
    
    class Settings:
        name = "user_interactions"

