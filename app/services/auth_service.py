from sqlalchemy.orm import Session
from app.crud.crud_user import get_by_email, create_user
from app.utils.security import hash_password, verify_password, create_access_token
from google.oauth2 import id_token
from google.auth.transport import requests


# ─── Register ─────────────────────────
def register_service(db: Session, email: str, password: str, full_name: str):
    if get_by_email(db, email):
        raise Exception("Email already exists")

    hashed = hash_password(password)
    user = create_user(db, email, hashed, full_name)

    token = create_access_token({"user_id": user.id})
    return token


# ─── Login ────────────────────────────
def login_service(db: Session, email: str, password: str):
    user = get_by_email(db, email)
    if not user or not verify_password(password, user.password_hash):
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