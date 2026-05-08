from sqlalchemy.orm import Session
from app.crud.crud_user import get_by_email, create_user
from app.utils.security import hash_password, verify_password, create_access_token
from google.oauth2 import id_token
from google.auth.transport import requests
from sqlalchemy.ext.asyncio import AsyncSession


# ─── Register ─────────────────────────
async def register_service(db: AsyncSession, email: str, password: str, full_name: str):

    user = await get_by_email(db, email)

    if user:
        raise Exception("Email already exists")

    user = await create_user(
        db,
        email=email,
        password=password,
        full_name=full_name
    )

    return create_access_token({"user_id": user.id})


# ─── Login ────────────────────────────
async def login_service(db: AsyncSession, email: str, password: str):

    user = await get_by_email(db, email)

    if not user or not user.password_hash:
        raise Exception("Invalid credentials")

    try:
        if not verify_password(password, user.password_hash):
            raise Exception("Invalid credentials")
    except Exception:
        raise Exception("Invalid credentials")

    return create_access_token({"user_id": user.id})


# ─── Google Login ─────────────────────
def google_login_service(db: Session, id_token_str: str, client_id: str):
    idinfo = id_token.verify_oauth2_token(
        id_token_str,
        requests.Request(),
        client_id
    )

    email = idinfo["email"]
    name = idinfo.get("name")
    google_id = idinfo["sub"]

    user = get_by_email(db, email)

    if not user:
        user = create_user(db, email, None, name)
        user.google_id = google_id
        db.commit()

    return create_access_token({"user_id": user.id})