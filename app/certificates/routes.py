from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
from app.core.database import get_db
from app.core.security import get_current_active_user
from app.users.models import Staff, UserRole
from app.certificates import crud
from app.certificates.schemas import (
    CertificateCreate, CertificateResponse, CertificateUpdate,
    PurchaseRequestCreate, PurchaseRequestResponse, PurchaseRequestUpdate,
    ExcelImportResponse
)
from app.utils.excel_import import import_certificates_from_excel

router = APIRouter(prefix="/certificates", tags=["certificates"])

# Certificate Routes
@router.post("/", response_model=CertificateResponse)
def create_certificate(
    certificate: CertificateCreate,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # فقط ادمین می‌تواند گواهی ایجاد کند
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can create certificates"
        )
    
    # بررسی تکراری نبودن شناسه یکتا
    existing = crud.get_certificate_by_unique_id(db, certificate.unique_certificate_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Certificate with this unique ID already exists"
        )
    
    return crud.create_certificate(db, certificate)

@router.get("/", response_model=List[CertificateResponse])
def read_certificates(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # همه نقش‌ها می‌توانند گواهی‌ها را ببینند
    return crud.get_certificates(db, skip=skip, limit=limit)

@router.get("/{certificate_id}", response_model=CertificateResponse)
def read_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    certificate = crud.get_certificate(db, certificate_id)
    if certificate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    return certificate

@router.put("/{certificate_id}", response_model=CertificateResponse)
def update_certificate(
    certificate_id: int,
    certificate_update: CertificateUpdate,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # فقط ادمین می‌تواند گواهی‌ها را به‌روزرسانی کند
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can update certificates"
        )
    
    certificate = crud.update_certificate(db, certificate_id, certificate_update)
    if certificate is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found or cannot be updated"
        )
    return certificate

@router.delete("/{certificate_id}")
def delete_certificate(
    certificate_id: int,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # فقط ادمین می‌تواند گواهی‌ها را حذف کند
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can delete certificates"
        )
    
    success = crud.delete_certificate(db, certificate_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Certificate not found"
        )
    return {"message": "Certificate deleted successfully"}

# Excel Import Route
@router.post("/import-excel", response_model=ExcelImportResponse)
def import_excel(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # فقط ادمین می‌تواند از اکسل import کند
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can import certificates from Excel"
        )
    
    # ذخیره فایل موقت
    file_extension = file.filename.split('.')[-1]
    if file_extension not in ['xlsx', 'xls']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only Excel files are allowed"
        )
    
    temp_file_path = f"temp_{uuid.uuid4()}.{file_extension}"
    
    try:
        with open(temp_file_path, "wb") as buffer:
            buffer.write(file.file.read())
        
        # import از اکسل
        result = import_certificates_from_excel(db, temp_file_path)
        return result
        
    finally:
        # حذف فایل موقت
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

# Purchase Request Routes
@router.post("/purchase-requests", response_model=PurchaseRequestResponse)
def create_purchase_request(
    purchase_request: PurchaseRequestCreate,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # فقط خریدار می‌تواند درخواست خرید ایجاد کند
    if current_user.role != UserRole.BUYER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only buyers can create purchase requests"
        )
    
    request = crud.create_purchase_request(db, purchase_request, current_user.id)
    if request is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Certificate not found or not ready for transfer"
        )
    return request

@router.get("/purchase-requests", response_model=List[PurchaseRequestResponse])
def read_purchase_requests(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # سازمان و ادمین می‌توانند درخواست‌ها را ببینند
    if current_user.role not in [UserRole.ORGANIZATION, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organization and admin can view purchase requests"
        )
    
    return crud.get_purchase_requests(db, skip=skip, limit=limit)

@router.put("/purchase-requests/{request_id}", response_model=PurchaseRequestResponse)
def update_purchase_request(
    request_id: int,
    request_update: PurchaseRequestUpdate,
    db: Session = Depends(get_db),
    current_user: Staff = Depends(get_current_active_user)
):
    # فقط سازمان می‌تواند درخواست‌ها را تایید/ابطال کند
    if current_user.role != UserRole.ORGANIZATION:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organization can process purchase requests"
        )
    
    request = crud.update_purchase_request_status(
        db, request_id, request_update.status, current_user.id
    )
    if request is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Purchase request not found"
        )
    return request