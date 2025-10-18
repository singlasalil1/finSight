from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import extract, or_, and_, case
from typing import Optional, List
from datetime import date
from ..database import get_db
from ..models import Transaction, Category
from ..schemas.transaction import TransactionResponse

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


@router.get("/", response_model=List[TransactionResponse])
def get_transactions(
    year: Optional[int] = None,
    month: Optional[int] = None,
    person_name: Optional[str] = None,
    category_id: Optional[int] = None,
    transaction_type: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    search: Optional[str] = None,
    limit: int = Query(default=1000, le=5000),
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """Get transactions with optional filters."""

    query = db.query(Transaction)

    # Apply filters
    if year:
        query = query.filter(extract("year", Transaction.date) == year)

    if month:
        query = query.filter(extract("month", Transaction.date) == month)

    if person_name:
        query = query.filter(Transaction.person_name.ilike(f"%{person_name}%"))

    if category_id:
        query = query.filter(Transaction.category_id == category_id)

    if transaction_type:
        query = query.filter(Transaction.type == transaction_type)

    if start_date:
        query = query.filter(Transaction.date >= start_date)

    if end_date:
        query = query.filter(Transaction.date <= end_date)

    if search:
        query = query.filter(
            or_(
                Transaction.description.ilike(f"%{search}%"),
                Transaction.person_name.ilike(f"%{search}%"),
            )
        )

    # Order by date descending
    query = query.order_by(Transaction.date.desc())

    # Apply pagination
    transactions = query.limit(limit).offset(offset).all()

    return transactions


@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Get a specific transaction by ID."""
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    return transaction


@router.get("/person/{person_name}")
def get_person_transactions(
    person_name: str,
    db: Session = Depends(get_db),
):
    """Get all transactions for a specific person."""

    transactions = (
        db.query(Transaction)
        .filter(Transaction.person_name == person_name)
        .order_by(Transaction.date.desc())
        .all()
    )

    return {
        "person_name": person_name,
        "total_transactions": len(transactions),
        "transactions": [
            {
                "id": t.id,
                "date": t.date,
                "description": t.description,
                "amount": t.amount,
                "type": t.type,
                "balance": t.balance,
            }
            for t in transactions
        ],
    }


@router.patch("/{transaction_id}/category")
def update_transaction_category(
    transaction_id: int,
    category_id: int,
    db: Session = Depends(get_db),
):
    """Update the category of a transaction."""

    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()

    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")

    # Verify category exists
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    transaction.category_id = category_id
    db.commit()

    return {"message": "Transaction category updated successfully"}


@router.get("/stats/summary")
def get_transaction_stats(db: Session = Depends(get_db)):
    """Get basic transaction statistics."""
    from sqlalchemy import func
    from ..models.transaction import TransactionType

    total_count = db.query(func.count(Transaction.id)).scalar() or 0

    total_inflow = (
        db.query(func.sum(Transaction.amount))
        .filter(Transaction.type == TransactionType.CREDIT)
        .scalar() or 0.0
    )

    total_outflow = (
        db.query(func.sum(Transaction.amount))
        .filter(Transaction.type == TransactionType.DEBIT)
        .scalar() or 0.0
    )

    return {
        "total_transactions": total_count,
        "total_inflow": total_inflow,
        "total_outflow": total_outflow,
        "net_balance": total_inflow - total_outflow,
    }


@router.get("/vendors/summary")
def get_vendor_summary(db: Session = Depends(get_db)):
    """Get summary of all vendors with transaction counts and amounts."""
    from sqlalchemy import func
    from ..models.transaction import TransactionType

    # Get vendors with their transaction stats
    vendor_stats = (
        db.query(
            Transaction.person_name,
            func.count(Transaction.id).label('transaction_count'),
            func.sum(
                case(
                    (Transaction.type == TransactionType.DEBIT, Transaction.amount),
                    else_=0
                )
            ).label('total_debit'),
            func.sum(
                case(
                    (Transaction.type == TransactionType.CREDIT, Transaction.amount),
                    else_=0
                )
            ).label('total_credit'),
            func.sum(Transaction.amount).label('total_amount')
        )
        .filter(Transaction.person_name.isnot(None))
        .group_by(Transaction.person_name)
        .order_by(func.count(Transaction.id).desc())
        .all()
    )

    return [
        {
            "vendor": stat.person_name,
            "transaction_count": stat.transaction_count,
            "total_debit": float(stat.total_debit or 0),
            "total_credit": float(stat.total_credit or 0),
            "total_amount": float(stat.total_amount or 0),
        }
        for stat in vendor_stats
    ]


@router.get("/vendors/list")
def get_vendors_list(db: Session = Depends(get_db)):
    """Get list of unique vendors for dropdown."""
    vendors = (
        db.query(Transaction.person_name)
        .filter(Transaction.person_name.isnot(None))
        .distinct()
        .order_by(Transaction.person_name)
        .all()
    )

    return [{"name": v[0]} for v in vendors]
