import os

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auth import COOKIE_NAME, SESSION_MAX_AGE, create_session_token, get_current_user, verify_password
from ..models import User
from ..schemas import LoginRequest, LoginResponse, UserRead
from .dependencies import database_session

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(database_session)):
    user = db.scalar(select(User).where(User.email == payload.email.strip().lower()))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    response.set_cookie(
        COOKIE_NAME,
        create_session_token(user.id),
        httponly=True,
        secure=os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true",
        samesite="lax",
        max_age=SESSION_MAX_AGE,
        path="/",
    )
    token = create_session_token(user.id)
    return {"id": user.id, "name": user.name, "email": user.email, "token": token}


@router.get("/me", response_model=UserRead)
def me(request: Request, db: Session = Depends(database_session)):
    return get_current_user(request, db)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME, path="/", httponly=True, samesite="lax")
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
