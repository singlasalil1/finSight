from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
import enum
from ..database import Base


class TransactionType(str, enum.Enum):
    CREDIT = "credit"
    DEBIT = "debit"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"), nullable=False)
    date = Column(Date, nullable=False, index=True)
    description = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    type = Column(Enum(TransactionType), nullable=False)
    balance = Column(Float, nullable=True)  # Account balance after transaction
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    person_name = Column(String, nullable=True, index=True)  # Extracted person/vendor name
    phone_number = Column(String, nullable=True, index=True)  # Extracted phone number from UPI
    raw_data = Column(JSON, nullable=True)  # Store original parsed data

    # Relationships
    upload = relationship("Upload", back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
