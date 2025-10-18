from pydantic import BaseModel
from datetime import date
from typing import Optional, Dict, Any
from ..models.transaction import TransactionType


class TransactionCreate(BaseModel):
    upload_id: int
    date: date
    description: str
    amount: float
    type: TransactionType
    balance: Optional[float] = None
    category_id: Optional[int] = None
    person_name: Optional[str] = None
    raw_data: Optional[Dict[str, Any]] = None


class TransactionResponse(BaseModel):
    id: int
    upload_id: int
    date: date
    description: str
    amount: float
    type: TransactionType
    balance: Optional[float] = None
    category_id: Optional[int] = None
    person_name: Optional[str] = None
    phone_number: Optional[str] = None

    class Config:
        from_attributes = True


class TransactionFilter(BaseModel):
    year: Optional[int] = None
    month: Optional[int] = None
    person_name: Optional[str] = None
    category_id: Optional[int] = None
    type: Optional[TransactionType] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
