from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    authenticate_staff, create_access_token, get_password_hash,
    get_current_user, verify_password
)
from app.auth.schemas import Token, BuyerRegister, LoginRequest
from app.users import crud as user_crud
from app.users.models import Staff, UserRole
from app.auth import crud as auth_crud

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/login/admin", response_model=Token)
def login_admin(
    form_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = user_crud.authenticate_staff(db, form_data.username, form_data.password)
    if not user or user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password or not admin"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

@router.post("/login/organization", response_model=Token)
def login_organization(
    form_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = user_crud.authenticate_staff(db, form_data.username, form_data.password)
    if not user or user.role != UserRole.ORGANIZATION:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password or not organization"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

@router.post("/login/buyer", response_model=Token)
def login_buyer(
    form_data: LoginRequest,
    db: Session = Depends(get_db)
):
    user = user_crud.authenticate_staff(db, form_data.username, form_data.password)
    if not user or user.role != UserRole.BUYER:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password or not buyer"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

@router.post("/register/buyer", response_model=Token)
def register_buyer(
    buyer_data: BuyerRegister,
    db: Session = Depends(get_db)
):
    # ثبت نام فقط برای خریداران
    user = auth_crud.register_buyer(db, buyer_data)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }