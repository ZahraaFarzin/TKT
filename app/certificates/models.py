from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base
import enum

class TransferStatus(str, enum.Enum):
    READY_FOR_TRANSFER = "آماده انتقال"
    TRANSFERRED = "انتقال یافته"

class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"

class CertificateStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class Certificate(Base):
    __tablename__ = "certificates"
    
    id = Column(Integer, primary_key=True, index=True)
    serial_farsode = Column(String(100), index=True)
    tarh = Column(String(100))
    certificate_production_date = Column(String(50))
    current_owner_id = Column(Integer, ForeignKey("staff.id"))
    unique_certificate_id = Column(String(13), unique=True, index=True, nullable=False)
    old_identifier = Column(String(100))
    transfer_status = Column(SQLEnum(TransferStatus), default=TransferStatus.READY_FOR_TRANSFER)
    farsode_usage = Column(String(100))
    vin = Column(String(100))
    pelak_usage = Column(String(100))
    waste_center = Column(String(100))
    certificate_detail_status = Column(String(50))
    payment_status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    current_owner = relationship("Staff", back_populates="owned_certificates")
    purchase_requests = relationship("PurchaseRequest", back_populates="certificate")

class PurchaseRequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class PurchaseRequest(Base):
    __tablename__ = "purchase_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    certificate_id = Column(Integer, ForeignKey("certificates.id"))
    buyer_id = Column(Integer, ForeignKey("staff.id"))
    buyer_name = Column(String(100), nullable=False)  # نام خریدار که خودش وارد می‌کند
    status = Column(SQLEnum(PurchaseRequestStatus), default=PurchaseRequestStatus.PENDING)
    requested_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True))
    processed_by = Column(Integer, ForeignKey("staff.id"))  # سازمانی که درخواست رو پردازش کرده
    
    # Relationships
    certificate = relationship("Certificate", back_populates="purchase_requests")
    buyer = relationship("Staff", back_populates="purchase_requests")