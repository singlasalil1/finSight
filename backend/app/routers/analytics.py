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


@router.get("/income-investments")
def get_income_investment_summary(db: Session = Depends(get_db)):
    """Get summary of income and investments based on user-defined categories."""
    from ..models import Transaction, Category
    from sqlalchemy import func, and_

    # Get all income categories with their keywords
    income_categories = db.query(Category).filter(Category.type == "INCOME").all()

    # Get all investment categories with their keywords
    investment_categories = db.query(Category).filter(Category.type == "INVESTMENT").all()

    def match_transactions(categories_list):
        """Match transactions based on keywords in description or person_name."""
        results = []
        global_matched_ids = set()  # Track IDs across all categories to prevent double-counting

        for category in categories_list:
            # Build query to match any keyword
            total_amount = 0
            transaction_count = 0
            matched_transactions = []
            yearly_breakdown = {}  # Track year-wise totals

            for keyword in category.keywords:
                # Case-insensitive search in description or person_name
                transactions = db.query(Transaction).filter(
                    and_(
                        Transaction.type == "CREDIT",  # Income is always credit
                        func.lower(Transaction.description).contains(keyword.lower())
                        | func.lower(Transaction.person_name).contains(keyword.lower())
                    )
                ).all() if category.type == "INCOME" else db.query(Transaction).filter(
                    and_(
                        Transaction.type == "DEBIT",  # Investment is always debit
                        func.lower(Transaction.description).contains(keyword.lower())
                        | func.lower(Transaction.person_name).contains(keyword.lower())
                    )
                ).all()

                for t in transactions:
                    # Skip if already matched in this category OR in another category
                    if t.id not in [mt['id'] for mt in matched_transactions] and t.id not in global_matched_ids:
                        matched_transactions.append({
                            'id': t.id,
                            'date': t.date,
                            'description': t.description,
                            'amount': t.amount,
                            'person_name': t.person_name
                        })
                        total_amount += t.amount
                        transaction_count += 1
                        global_matched_ids.add(t.id)  # Mark as matched globally

                        # Track year-wise breakdown
                        year = t.date.year
                        if year not in yearly_breakdown:
                            yearly_breakdown[year] = {
                                'year': year,
                                'total_amount': 0,
                                'transaction_count': 0,
                                'transaction_ids': []
                            }
                        yearly_breakdown[year]['total_amount'] += t.amount
                        yearly_breakdown[year]['transaction_count'] += 1
                        yearly_breakdown[year]['transaction_ids'].append(t.id)

            if transaction_count > 0:
                results.append({
                    "category_name": category.name,
                    "total_amount": total_amount,
                    "transaction_count": transaction_count,
                    "keywords": category.keywords,
                    "transaction_ids": [mt['id'] for mt in matched_transactions],  # Include IDs for filtering
                    "yearly_breakdown": sorted(yearly_breakdown.values(), key=lambda x: x['year'], reverse=True)
                })

        return results

    income_summary = match_transactions(income_categories)
    investment_summary = match_transactions(investment_categories)

    # Calculate totals
    total_income = sum(item['total_amount'] for item in income_summary)
    total_investments = sum(item['total_amount'] for item in investment_summary)

    return {
        "income": {
            "total": total_income,
            "categories": income_summary,
            "category_count": len(income_summary)
        },
        "investments": {
            "total": total_investments,
            "categories": investment_summary,
            "category_count": len(investment_summary)
        }
    }
