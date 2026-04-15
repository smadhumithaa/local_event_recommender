from fastapi import APIRouter, Depends, HTTPException
from models import User, UserRead
from auth import get_current_user
from schemas import UserUpdate

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me", response_model=UserRead)
async def read_users_me(current_user: User = Depends(get_current_user)):
    return UserRead(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        mobile=current_user.mobile,
        role=current_user.role,
        location=current_user.location,
        interests=current_user.interests
    )

@router.patch("/me", response_model=UserRead)
async def update_user_me(user_update: UserUpdate, current_user: User = Depends(get_current_user)):
    if user_update.location is not None:
        current_user.location = user_update.location
    if user_update.interests is not None:
        current_user.interests = user_update.interests
    if user_update.name is not None:
        current_user.name = user_update.name
    if user_update.mobile is not None:
        current_user.mobile = user_update.mobile
    
    await current_user.save()
    
    return UserRead(
        id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        mobile=current_user.mobile,
        role=current_user.role,
        location=current_user.location,
        interests=current_user.interests
    )
