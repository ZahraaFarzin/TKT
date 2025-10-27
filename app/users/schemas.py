from pydantic import BaseModel, EmailStr
from typing import Optional
from app.users.models import UserRole

# Base schemas
class StaffBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: UserRole

class StaffCreate(StaffBase):
    password: str

class StaffUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None

class StaffInDB(StaffBase):
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True

class StaffResponse(StaffInDB):
    pass