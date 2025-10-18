from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..services.analytics_service import AnalyticsService
from ..services.person_service import PersonService
from ..schemas.analytics import YearlySummary, MonthlySummary, PersonSummary, CategorySummary

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    """Get overall dashboard summary."""
    analytics_service = AnalyticsService(db)
    return analytics_service.get_dashboard_summary()


@router.get("/yearly/{year}", response_model=YearlySummary)
def get_yearly_summary(year: int, db: Session = Depends(get_db)):
    """Get yearly summary with monthly breakdown."""
    analytics_service = AnalyticsService(db)
    return analytics_service.get_yearly_summary(year)


@router.get("/monthly/{year}/{month}", response_model=MonthlySummary)
def get_monthly_summary(year: int, month: int, db: Session = Depends(get_db)):
    """Get monthly summary."""
    analytics_service = AnalyticsService(db)
    return analytics_service.get_monthly_summary(year, month)


@router.get("/years")
def get_available_years(db: Session = Depends(get_db)):
    """Get all years with transactions."""
    analytics_service = AnalyticsService(db)
    years = analytics_service.get_all_years()
    return {"years": years}


@router.get("/categories")
def get_category_summary(
    year: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """Get category-wise spending summary."""
    analytics_service = AnalyticsService(db)
    summaries = analytics_service.get_category_summary(year)
    return {"categories": summaries}


@router.get("/people")
def get_people_summary(db: Session = Depends(get_db)):
    """Get person-wise summary."""
    person_service = PersonService(db)
    persons = person_service.get_all_persons(order_by="net_balance")

    return {
        "people": [
            {
                "name": p.name,
                "total_given": p.total_given,
                "total_received": p.total_received,
                "net_balance": p.net_balance,
                "transaction_count": p.transaction_count,
            }
            for p in persons
        ]
    }


@router.get("/people/{person_name}")
def get_person_detail(person_name: str, db: Session = Depends(get_db)):
    """Get detailed summary for a specific person."""
    person_service = PersonService(db)
    person = person_service.get_person_by_name(person_name)

    if not person:
        return {"error": "Person not found"}, 404

    # Get transactions for this person
    from ..models import Transaction

    transactions = (
        db.query(Transaction)
        .filter(Transaction.person_name == person_name)
        .order_by(Transaction.date.desc())
        .all()
    )

    return {
        "name": person.name,
        "total_given": person.total_given,
        "total_received": person.total_received,
        "net_balance": person.net_balance,
        "transaction_count": person.transaction_count,
        "recent_transactions": [
            {
                "id": t.id,
                "date": t.date,
                "description": t.description,
                "amount": t.amount,
                "type": t.type,
            }
            for t in transactions[:10]  # Last 10 transactions
        ],
    }
