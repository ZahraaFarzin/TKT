from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime
from app.certificates.models import TransferStatus, PaymentStatus, PurchaseRequestStatus

# Certificate Schemas
class CertificateBase(BaseModel):
    serial_farsode: Optional[str] = None
    tarh: Optional[str] = None
    certificate_production_date: Optional[str] = None
    current_owner_id: Optional[int] = None
    unique_certificate_id: str
    old_identifier: Optional[str] = None
    transfer_status: TransferStatus = TransferStatus.READY_FOR_TRANSFER
    farsode_usage: Optional[str] = None
    vin: Optional[str] = None
    pelak_usage: Optional[str] = None
    waste_center: Optional[str] = None
    certificate_detail_status: Optional[str] = None
    payment_status: PaymentStatus = PaymentStatus.PENDING

class CertificateCreate(CertificateBase):
    @validator('unique_certificate_id')
    def validate_unique_id(cls, v):
        if len(v) != 13 or not v.isdigit():
            raise ValueError('شناسه یکتا باید دقیقاً 13 رقمی باشد')
        return v

class CertificateUpdate(BaseModel):
    serial_farsode: Optional[str] = None
    tarh: Optional[str] = None
    certificate_production_date: Optional[str] = None
    old_identifier: Optional[str] = None
    farsode_usage: Optional[str] = None
    vin: Optional[str] = None
    pelak_usage: Optional[str] = None
    waste_center: Optional[str] = None
    certificate_detail_status: Optional[str] = None

class CertificateResponse(CertificateBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Purchase Request Schemas
class PurchaseRequestBase(BaseModel):
    certificate_id: int
    buyer_name: str

class PurchaseRequestCreate(PurchaseRequestBase):
    pass

class PurchaseRequestUpdate(BaseModel):
    status: PurchaseRequestStatus

class PurchaseRequestResponse(BaseModel):
    id: int
    certificate_id: int
    buyer_id: int
    buyer_name: str
    status: PurchaseRequestStatus
    requested_at: datetime
    processed_at: Optional[datetime] = None
    processed_by: Optional[int] = None
    
    class Config:
        from_attributes = True

# Excel Import
class ExcelImportResponse(BaseModel):
    imported_count: int
    failed_rows: List[dict]
    message: str