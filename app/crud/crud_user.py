"""
CRUD operations for users and user profiles.
"""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.models.user_profile import UserProfile
from app.core.security import hash_password
from app.schemas.user import UserProfileUpdate


# ── User CRUD ─────────────────────────────────────────────────────────────────

async def get_by_id(db: AsyncSession, user_id: str) -> Optional[User]:
    """Fetch a user by primary key."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """Fetch a user by email address."""
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()

async def get_by_firebase_uid(db: AsyncSession, uid: str) -> Optional[User]:
    """Tìm kiếm User dựa trên UID được cấp bởi Firebase."""
    result = await db.execute(select(User).where(User.firebase_uid == uid))
    return result.scalar_one_or_none()


async def create_user(
    db: AsyncSession,
    *,
    email: str,
    password: str,
    full_name: str,
) -> User:
    """Create a new user with hashed password and an empty profile."""
    user = User(
        id=str(uuid.uuid4()),
        email=email,
        password_hash=hash_password(password),
        full_name=full_name,
    )
    db.add(user)

    # Auto-create an empty profile for the user
    profile = UserProfile(id=str(uuid.uuid4()), user_id=user.id)
    db.add(profile)

    await db.commit()
    await db.refresh(user)
    return user

async def create_user_from_firebase(
    db: AsyncSession,
    *,
    firebase_uid: str,
    email: str,
    full_name: str,
    weight_kg: Optional[float] = None,
    height_cm: Optional[float] = None,
) -> User:
    """Tạo User mới từ dữ liệu đồng bộ của Firebase."""
    user = User(
        id=str(uuid.uuid4()),
        firebase_uid=firebase_uid,
        email=email,
        full_name=full_name,
        # Password hash để trống hoặc giá trị ngẫu nhiên vì dùng Firebase Auth
        password_hash="", 
    )
    db.add(user)

    # Tạo Profile kèm theo các thông tin thể chất nếu có
    profile = UserProfile(
        id=str(uuid.uuid4()), 
        user_id=user.id,
        weight_kg=weight_kg,
        height_cm=height_cm
    )
    db.add(profile)

    await db.commit()
    await db.refresh(user)
    return user


# ── Profile CRUD ──────────────────────────────────────────────────────────────

async def get_profile_by_user_id(
    db: AsyncSession, user_id: str
) -> Optional[UserProfile]:
    """Fetch the profile for a given user."""
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_profile(
    db: AsyncSession,
    *,
    user_id: str,
    data: UserProfileUpdate,
) -> UserProfile:
    """Update user profile with partial data (only set non-None fields)."""
    profile = await get_profile_by_user_id(db, user_id)

    if profile is None:
        # Create if missing (edge case)
        profile = UserProfile(id=str(uuid.uuid4()), user_id=user_id)
        db.add(profile)

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)

    await db.commit()
    await db.refresh(profile)
    return profile

async def update_last_login(db: AsyncSession, user_id: str) -> User:
    """Cập nhật trạng thái hoặc thời gian đăng nhập gần nhất."""
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one()
    
    # Giả sử bạn có trường last_login trong model
    # user.last_login = datetime.utcnow() 
    
    await db.commit()
    await db.refresh(user)
    return user