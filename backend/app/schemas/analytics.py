from pydantic import BaseModel
from typing import List, Dict, Any


class MonthlySummary(BaseModel):
    year: int
    month: int
    total_inflow: float
    total_outflow: float
    net_balance: float
    transaction_count: int


class YearlySummary(BaseModel):
    year: int
    total_inflow: float
    total_outflow: float
    net_balance: float
    transaction_count: int
    monthly_breakdown: List[MonthlySummary]
    top_recipients: List[Dict[str, Any]]  # [{name, amount}, ...]
    top_categories: List[Dict[str, Any]]


class PersonSummary(BaseModel):
    name: str
    total_given: float
    total_received: float
    net_balance: float
    transaction_count: int


class CategorySummary(BaseModel):
    category_name: str
    total_amount: float
    transaction_count: int
    percentage: float
