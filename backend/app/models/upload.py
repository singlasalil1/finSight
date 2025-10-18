from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from ..database import Base


class UploadStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Upload(Base):
    __tablename__ = "uploads"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # pdf, csv
    bank_name = Column(String, nullable=True)
    upload_date = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum(UploadStatus), default=UploadStatus.PENDING)
    total_transactions = Column(Integer, default=0)
    error_message = Column(String, nullable=True)

    # Relationship
    transactions = relationship("Transaction", back_populates="upload", cascade="all, delete-orphan")
