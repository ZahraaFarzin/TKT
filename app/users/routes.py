from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.users.models import Staff, UserRole
from app.users.schemas import StaffCreate, StaffResponse, StaffUpdate
from app.users import crud

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=StaffResponse)
def create_user(
    staff: StaffCreate,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_user)
):
    # فقط ادمین می‌تواند کاربر جدید ایجاد کند
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can create users"
        )
    
    # فقط خریدار می‌تواند ثبت نام کند (از طریق auth)
    if staff.role != UserRole.BUYER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only buyer registration is allowed through this endpoint"
        )
    
    db_staff = crud.get_staff_by_username(db, username=staff.username)
    if db_staff:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    return crud.create_staff(db, staff, created_by=current_user.id)

@router.get("/", response_model=list[StaffResponse])
def read_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_user)
):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can view all users"
        )
    return crud.get_staffs(db, skip=skip, limit=limit)

@router.get("/me", response_model=StaffResponse)
def read_user_me(current_user: Staff = Depends(get_current_user)):
    return current_user