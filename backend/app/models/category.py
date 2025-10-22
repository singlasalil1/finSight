from sqlalchemy import Column, Integer, String, JSON, Enum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from ..database import Base


class CategoryType(str, enum.Enum):
    INCOME = "INCOME"
    INVESTMENT = "INVESTMENT"
    GENERAL = "GENERAL"


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    keywords = Column(JSON, default=list)  # List of keywords for auto-tagging
    color = Column(String, default="#3B82F6")  # Hex color for UI
    type = Column(Enum(CategoryType), default=CategoryType.GENERAL, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship
    transactions = relationship("Transaction", back_populates="category")
