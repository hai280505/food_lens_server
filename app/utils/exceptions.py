"""
Custom exception helpers.
Provides reusable HTTP error raisers to keep route handlers clean.
"""

from fastapi import HTTPException, status


def not_found(detail: str = "Resource not found") -> HTTPException:
    """404 Not Found."""
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def bad_request(detail: str = "Bad request") -> HTTPException:
    """400 Bad Request."""
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


def unauthorized(detail: str = "Not authenticated") -> HTTPException:
    """401 Unauthorized."""
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def conflict(detail: str = "Conflict") -> HTTPException:
    """409 Conflict."""
    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)


def forbidden(detail: str = "Forbidden") -> HTTPException:
    """403 Forbidden."""
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
