from sqlalchemy.orm import Session
from app.core.security import get_password_hash, verify_password
from app.users.models import Staff, UserRole
from app.users.schemas import StaffCreate, StaffUpdate
from typing import Optional

def get_staff_by_username(db: Session, username: str) -> Optional[Staff]:
    return db.query(Staff).filter(Staff.username == username).first()

def get_staff_by_id(db: Session, staff_id: int) -> Optional[Staff]:
    return db.query(Staff).filter(Staff.id == staff_id).first()

def get_staffs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Staff).offset(skip).limit(limit).all()

def create_staff(db: Session, staff: StaffCreate, created_by: int = None) -> Staff:
    hashed_password = get_password_hash(staff.password)
    db_staff = Staff(
        username=staff.username,
        email=staff.email,
        hashed_password=hashed_password,
        full_name=staff.full_name,
        role=staff.role,
        created_by=created_by
    )
    db.add(db_staff)
    db.commit()
    db.refresh(db_staff)
    return db_staff

def update_staff(db: Session, staff_id: int, staff_update: StaffUpdate) -> Optional[Staff]:
    db_staff = get_staff_by_id(db, staff_id)
    if db_staff:
        update_data = staff_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_staff, field, value)
        db.commit()
        db.refresh(db_staff)
    return db_staff

def authenticate_staff(db: Session, username: str, password: str) -> Optional[Staff]:
    staff = get_staff_by_username(db, username)
    if not staff:
        return None
    if not verify_password(password, staff.hashed_password):
        return None
    return staff