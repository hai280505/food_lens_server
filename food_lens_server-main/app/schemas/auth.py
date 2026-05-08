"""
Authentication schemas — register, login, and token responses.
"""

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """Body for POST /auth/register."""
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=100)


class LoginRequest(BaseModel):
    """Body for POST /auth/login (JSON login)."""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., min_length=1, description="User password")


class GoogleLoginRequest(BaseModel):
    """Body for POST /auth/google-login."""
    id_token: str = Field(..., min_length=10)


class TokenResponse(BaseModel):
    """JWT token pair returned after login / register."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"