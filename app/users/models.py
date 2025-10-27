from sqlalchemy import Column, Integer, String, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base
import enum

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    ORGANIZATION = "organization"
    BUYER = "buyer"

class Staff(Base):
    __tablename__ = "staff"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(100))
    role = Column(SQLEnum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    created_by = Column(Integer, nullable=True)  # برای پیگیری چه کاربری این کاربر رو ایجاد کرده
    
    # Relationships
    purchase_requests = relationship("PurchaseRequest", back_populates="buyer")
    owned_certificates = relationship("Certificate", back_populates="current_owner")