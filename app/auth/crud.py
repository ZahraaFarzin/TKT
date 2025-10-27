from sqlalchemy.orm import Session
from app.users import crud as user_crud
from app.users.models import UserRole
from app.auth.schemas import BuyerRegister

def register_buyer(db: Session, buyer: BuyerRegister):
    # بررسی وجود کاربر
    existing_user = user_crud.get_staff_by_username(db, buyer.username)
    if existing_user:
        return None
    
    # ایجاد کاربر خریدار
    staff_data = user_crud.StaffCreate(
        username=buyer.username,
        password=buyer.password,
        email=buyer.email,
        full_name=buyer.full_name,
        role=UserRole.BUYER
    )
    
    return user_crud.create_staff(db, staff_data)