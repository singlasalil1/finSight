from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import os
import shutil
from ..database import get_db
from ..config import get_settings
from ..services.parser_service import ParserService
from ..models.upload import Upload

router = APIRouter(prefix="/api/uploads", tags=["uploads"])
settings = get_settings()


@router.post("/")
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload and parse a bank statement file (PDF or CSV)."""

    # Validate file type
    file_ext = file.filename.split(".")[-1].lower()

    if file_ext not in ["pdf", "csv"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Only PDF and CSV files are supported.",
        )

    # Ensure upload directory exists
    os.makedirs(settings.upload_dir, exist_ok=True)

    # Save uploaded file temporarily
    file_path = os.path.join(settings.upload_dir, file.filename)

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving file: {str(e)}")

    # Parse file
    try:
        parser_service = ParserService(db)
        upload = await parser_service.process_file(file_path, file.filename, file_ext)

        return {
            "id": upload.id,
            "filename": upload.filename,
            "bank_name": upload.bank_name,
            "status": upload.status,
            "total_transactions": upload.total_transactions,
            "upload_date": upload.upload_date,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing file: {str(e)}")


@router.get("/")
def get_uploads(db: Session = Depends(get_db)):
    """Get all uploaded files."""
    uploads = db.query(Upload).order_by(Upload.upload_date.desc()).all()

    return [
        {
            "id": u.id,
            "filename": u.filename,
            "file_type": u.file_type,
            "bank_name": u.bank_name,
            "status": u.status,
            "total_transactions": u.total_transactions,
            "upload_date": u.upload_date,
            "error_message": u.error_message,
        }
        for u in uploads
    ]


@router.get("/{upload_id}")
def get_upload(upload_id: int, db: Session = Depends(get_db)):
    """Get details of a specific upload."""
    upload = db.query(Upload).filter(Upload.id == upload_id).first()

    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    return {
        "id": upload.id,
        "filename": upload.filename,
        "file_type": upload.file_type,
        "bank_name": upload.bank_name,
        "status": upload.status,
        "total_transactions": upload.total_transactions,
        "upload_date": upload.upload_date,
        "error_message": upload.error_message,
    }


@router.delete("/{upload_id}")
def delete_upload(upload_id: int, db: Session = Depends(get_db)):
    """Delete an upload and all its transactions."""
    upload = db.query(Upload).filter(Upload.id == upload_id).first()

    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")

    # Store filename for file deletion
    filename = upload.filename
    transactions_count = upload.total_transactions

    # Delete from database (cascade will delete all transactions)
    db.delete(upload)
    db.commit()

    # Delete the physical file if it exists
    file_path = os.path.join(settings.upload_dir, filename)
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"[INFO] Deleted file: {file_path}")
    except Exception as e:
        print(f"[WARNING] Could not delete file {file_path}: {str(e)}")

    # Update person summaries
    from ..services.person_service import PersonService
    person_service = PersonService(db)
    person_service.update_all_summaries()

    return {
        "message": "Upload deleted successfully",
        "filename": filename,
        "transactions_deleted": transactions_count,
    }
