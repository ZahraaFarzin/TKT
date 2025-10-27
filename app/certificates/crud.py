from sqlalchemy.orm import Session
from typing import List, Optional
from app.certificates.models import Certificate, PurchaseRequest, TransferStatus, PurchaseRequestStatus
from app.certificates.schemas import CertificateCreate, CertificateUpdate, PurchaseRequestCreate
from app.users.models import UserRole

# Certificate CRUD
def get_certificate(db: Session, certificate_id: int) -> Optional[Certificate]:
    return db.query(Certificate).filter(Certificate.id == certificate_id).first()

def get_certificates(db: Session, skip: int = 0, limit: int = 100) -> List[Certificate]:
    return db.query(Certificate).offset(skip).limit(limit).all()

def get_certificate_by_unique_id(db: Session, unique_id: str) -> Optional[Certificate]:
    return db.query(Certificate).filter(Certificate.unique_certificate_id == unique_id).first()

def create_certificate(db: Session, certificate: CertificateCreate) -> Certificate:
    db_certificate = Certificate(**certificate.model_dump())
    db.add(db_certificate)
    db.commit()
    db.refresh(db_certificate)
    return db_certificate

def update_certificate(db: Session, certificate_id: int, certificate_update: CertificateUpdate) -> Optional[Certificate]:
    db_certificate = get_certificate(db, certificate_id)
    if db_certificate:
        # اگر وضعیت انتقال "انتقال یافته" باشد، اجازه تغییر نمی‌دهیم
        if db_certificate.transfer_status == TransferStatus.TRANSFERRED:
            return None
            
        update_data = certificate_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_certificate, field, value)
        db.commit()
        db.refresh(db_certificate)
    return db_certificate

def delete_certificate(db: Session, certificate_id: int) -> bool:
    db_certificate = get_certificate(db, certificate_id)
    if db_certificate:
        db.delete(db_certificate)
        db.commit()
        return True
    return False

# Purchase Request CRUD
def create_purchase_request(db: Session, purchase_request: PurchaseRequestCreate, buyer_id: int) -> PurchaseRequest:
    # بررسی اینکه گواهی برای انتقال آماده است
    certificate = get_certificate(db, purchase_request.certificate_id)
    if not certificate or certificate.transfer_status != TransferStatus.READY_FOR_TRANSFER:
        return None
    
    db_request = PurchaseRequest(
        certificate_id=purchase_request.certificate_id,
        buyer_id=buyer_id,
        buyer_name=purchase_request.buyer_name
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

def get_purchase_requests(db: Session, skip: int = 0, limit: int = 100) -> List[PurchaseRequest]:
    return db.query(PurchaseRequest).offset(skip).limit(limit).all()

def get_purchase_request(db: Session, request_id: int) -> Optional[PurchaseRequest]:
    return db.query(PurchaseRequest).filter(PurchaseRequest.id == request_id).first()

def update_purchase_request_status(
    db: Session, 
    request_id: int, 
    status: PurchaseRequestStatus,
    processed_by: int
) -> Optional[PurchaseRequest]:
    db_request = get_purchase_request(db, request_id)
    if db_request:
        db_request.status = status
        db_request.processed_by = processed_by
        
        if status == PurchaseRequestStatus.APPROVED:
            # تغییر وضعیت گواهی به انتقال یافته
            certificate = db_request.certificate
            certificate.transfer_status = TransferStatus.TRANSFERRED
            # در اینجا می‌توانید مالک جدید را تنظیم کنید
        
        db.commit()
        db.refresh(db_request)
    return db_request