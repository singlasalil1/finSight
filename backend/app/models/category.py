from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.orm import relationship
from ..database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    keywords = Column(JSON, default=list)  # List of keywords for auto-tagging
    color = Column(String, default="#3B82F6")  # Hex color for UI

    # Relationship
    transactions = relationship("Transaction", back_populates="category")
