import pandas as pd
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.certificates.models import Certificate, TransferStatus, PaymentStatus
from app.certificates.schemas import CertificateCreate

def import_certificates_from_excel(db: Session, file_path: str) -> Dict[str, Any]:
    try:
        df = pd.read_excel(file_path)
        imported_count = 0
        failed_rows = []
        
        for index, row in df.iterrows():
            try:
                # تبدیل داده‌های اکسل به دیکشنری
                certificate_data = {
                    'serial_farsode': str(row.get('سریال فرسوده', '')),
                    'tarh': str(row.get('طرح', '')),
                    'certificate_production_date': str(row.get('تاریخ تولید گواهی', '')),
                    'current_owner_id': None,  # مالک فعلی در ابتدا null است
                    'unique_certificate_id': str(row.get('شناسه یکتا گواهی', '')).zfill(13),
                    'old_identifier': str(row.get('شناسه قدیم', '')),
                    'transfer_status': TransferStatus.READY_FOR_TRANSFER,
                    'farsode_usage': str(row.get('کاربری فرسوده', '')),
                    'vin': str(row.get('VIN', '')),
                    'pelak_usage': str(row.get('کاربری پلاک', '')),
                    'waste_center': str(row.get('مرکز اسقاط', '')),
                    'certificate_detail_status': str(row.get('وضعیت ریزگواهی', '')),
                    'payment_status': PaymentStatus.PENDING
                }
                
                # اعتبارسنجی شناسه یکتا
                if len(certificate_data['unique_certificate_id']) != 13:
                    raise ValueError("شناسه یکتا باید 13 رقمی باشد")
                
                # بررسی تکراری نبودن شناسه یکتا
                existing = db.query(Certificate).filter(
                    Certificate.unique_certificate_id == certificate_data['unique_certificate_id']
                ).first()
                if existing:
                    raise ValueError("شناسه یکتا تکراری است")
                
                # ایجاد گواهی جدید
                certificate = Certificate(**certificate_data)
                db.add(certificate)
                imported_count += 1
                
            except Exception as e:
                failed_rows.append({
                    'row_index': index + 2,  # +2 because Excel rows start from 1 and header is row 1
                    'data': row.to_dict(),
                    'error': str(e)
                })
        
        db.commit()
        
        return {
            'imported_count': imported_count,
            'failed_rows': failed_rows,
            'message': f'Successfully imported {imported_count} certificates'
        }
        
    except Exception as e:
        db.rollback()
        return {
            'imported_count': 0,
            'failed_rows': [],
            'message': f'Error importing file: {str(e)}'
        }