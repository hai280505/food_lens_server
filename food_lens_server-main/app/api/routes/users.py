"""
User routes — profile management (protected).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.crud import crud_user
from app.models.user import User
from app.schemas.user import (
    UserResponse,
    UserProfileResponse,
    UserProfileUpdate,
    UserWithProfile,
)

router = APIRouter()


@router.get(
    "/me",
    response_model=UserWithProfile,
    summary="Get current user with profile",
)
async def get_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return the authenticated user's info and profile."""
    profile = await crud_user.get_profile_by_user_id(db, current_user.id)
    return UserWithProfile(
        user=UserResponse.model_validate(current_user),
        profile=UserProfileResponse.model_validate(profile) if profile else None,
    )


@router.get(
    "/me/profile",
    response_model=UserProfileResponse,
    summary="Get current user's profile",
)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return just the profile data for the authenticated user."""
    profile = await crud_user.get_profile_by_user_id(db, current_user.id)
    if profile is None:
        # Auto-create if somehow missing
        profile = await crud_user.update_profile(
            db, user_id=current_user.id, data=UserProfileUpdate()
        )
    return UserProfileResponse.model_validate(profile)


@router.put(
    "/me/profile",
    response_model=UserProfileResponse,
    summary="Update current user's profile",
)
async def update_my_profile(
    body: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update profile fields (only non-None fields are written)."""
    profile = await crud_user.update_profile(
        db, user_id=current_user.id, data=body
    )
    return UserProfileResponse.model_validate(profile)
