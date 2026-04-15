from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict
from auth import get_current_user
from models import User, RoleEnum
from analytics import analytics_service
from pydantic import BaseModel

router = APIRouter(prefix="/analytics", tags=["analytics"])

class TrendingGenre(BaseModel):
    genre: str
    count: int
    percentage: float



class UserPreference(BaseModel):
    genre: str
    count: int

class CategoryPreference(BaseModel):
    category: str
    count: int

class UserPreferences(BaseModel):
    top_genres: List[UserPreference]
    top_categories: List[CategoryPreference]

class OrganizerDistribution(BaseModel):
    genres: Dict[str, int]
    categories: Dict[str, int]
    total_events: int

class TrendingData(BaseModel):
    genres: List[TrendingGenre]

class Suggestion(BaseModel):
    type: str
    message: str
    genre: str = None
    category: str = None

class OrganizerInsights(BaseModel):
    organizer_distribution: OrganizerDistribution
    trending: TrendingData
    suggestions: List[Suggestion]

@router.get("/trending/genres", response_model=List[TrendingGenre])
async def get_trending_genres(
    days: int = 30,
    current_user: User = Depends(get_current_user)
):
    """Get trending genres based on user saves"""
    return await analytics_service.get_trending_genres(days=days)



@router.get("/organizer/insights", response_model=OrganizerInsights)
async def get_organizer_insights(
    current_user: User = Depends(get_current_user)
):
    """Get insights for organizer dashboard"""
    if current_user.role not in [RoleEnum.organizer, RoleEnum.admin]:
        raise HTTPException(status_code=403, detail="Organizers only")
    
    return await analytics_service.get_organizer_insights(str(current_user.id))

@router.get("/user/preferences", response_model=UserPreferences)
async def get_user_preferences(
    current_user: User = Depends(get_current_user)
):
    """Get current user's preferences based on saved events"""
    return await analytics_service.get_user_preferences(str(current_user.id))
