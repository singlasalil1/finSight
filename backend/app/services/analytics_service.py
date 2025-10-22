from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from typing import List, Dict, Any
from datetime import datetime
from ..models import Transaction, Category, Person
from ..models.transaction import TransactionType
from ..schemas.analytics import MonthlySummary, YearlySummary, PersonSummary, CategorySummary


class AnalyticsService:
    """Service for analytics and aggregations."""

    def __init__(self, db: Session):
        self.db = db

    def get_yearly_summary(self, year: int) -> YearlySummary:
        """Get summary for a specific year."""

        # Get yearly totals
        yearly_credits = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                extract("year", Transaction.date) == year,
                Transaction.type == TransactionType.CREDIT,
            )
            .scalar() or 0.0
        )

        yearly_debits = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                extract("year", Transaction.date) == year,
                Transaction.type == TransactionType.DEBIT,
            )
            .scalar() or 0.0
        )

        transaction_count = (
            self.db.query(func.count(Transaction.id))
            .filter(extract("year", Transaction.date) == year)
            .scalar() or 0
        )

        # Get monthly breakdown
        monthly_breakdown = []
        for month in range(1, 13):
            monthly_summary = self.get_monthly_summary(year, month)
            if monthly_summary.transaction_count > 0:
                monthly_breakdown.append(monthly_summary)

        # Get top recipients (people with highest debits)
        top_recipients = (
            self.db.query(
                Transaction.person_name,
                func.sum(Transaction.amount).label("total_amount"),
            )
            .filter(
                extract("year", Transaction.date) == year,
                Transaction.type == TransactionType.DEBIT,
                Transaction.person_name.isnot(None),
            )
            .group_by(Transaction.person_name)
            .order_by(func.sum(Transaction.amount).desc())
            .limit(5)
            .all()
        )

        top_recipients_list = [
            {"name": name, "amount": float(amount)}
            for name, amount in top_recipients
        ]

        # Get top categories
        top_categories = (
            self.db.query(
                Category.name,
                func.sum(Transaction.amount).label("total_amount"),
                func.count(Transaction.id).label("transaction_count"),
            )
            .join(Transaction)
            .filter(
                extract("year", Transaction.date) == year,
                Transaction.type == TransactionType.DEBIT,
            )
            .group_by(Category.name)
            .order_by(func.sum(Transaction.amount).desc())
            .limit(5)
            .all()
        )

        top_categories_list = [
            {"name": name, "amount": float(amount), "transaction_count": count}
            for name, amount, count in top_categories
        ]

        return YearlySummary(
            year=year,
            total_inflow=yearly_credits,
            total_outflow=yearly_debits,
            net_balance=yearly_credits - yearly_debits,
            transaction_count=transaction_count,
            monthly_breakdown=monthly_breakdown,
            top_recipients=top_recipients_list,
            top_categories=top_categories_list,
        )

    def get_monthly_summary(self, year: int, month: int) -> MonthlySummary:
        """Get summary for a specific month."""

        monthly_credits = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
                Transaction.type == TransactionType.CREDIT,
            )
            .scalar() or 0.0
        )

        monthly_debits = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
                Transaction.type == TransactionType.DEBIT,
            )
            .scalar() or 0.0
        )

        transaction_count = (
            self.db.query(func.count(Transaction.id))
            .filter(
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
            .scalar() or 0
        )

        return MonthlySummary(
            year=year,
            month=month,
            total_inflow=monthly_credits,
            total_outflow=monthly_debits,
            net_balance=monthly_credits - monthly_debits,
            transaction_count=transaction_count,
        )

    def get_all_years(self) -> List[int]:
        """Get all years that have transactions."""
        years = (
            self.db.query(extract("year", Transaction.date).label("year"))
            .distinct()
            .order_by(extract("year", Transaction.date).desc())
            .all()
        )
        return [int(year[0]) for year in years if year[0]]

    def get_category_summary(self, year: int = None) -> List[CategorySummary]:
        """Get category-wise spending summary."""

        query = (
            self.db.query(
                Category.name,
                func.sum(Transaction.amount).label("total_amount"),
                func.count(Transaction.id).label("transaction_count"),
            )
            .join(Transaction)
            .filter(Transaction.type == TransactionType.DEBIT)
        )

        if year:
            query = query.filter(extract("year", Transaction.date) == year)

        results = query.group_by(Category.name).all()

        # Calculate total for percentage
        total = sum(r.total_amount for r in results)

        summaries = []
        for row in results:
            summaries.append(
                CategorySummary(
                    category_name=row.name,
                    total_amount=float(row.total_amount),
                    transaction_count=row.transaction_count,
                    percentage=(row.total_amount / total * 100) if total > 0 else 0,
                )
            )

        return sorted(summaries, key=lambda x: x.total_amount, reverse=True)

    def get_person_summaries(self) -> List[PersonSummary]:
        """Get all person summaries."""
        persons = self.db.query(Person).order_by(Person.net_balance.desc()).all()

        return [
            PersonSummary(
                name=p.name,
                total_given=p.total_given,
                total_received=p.total_received,
                net_balance=p.net_balance,
                transaction_count=p.transaction_count,
            )
            for p in persons
        ]

    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Get overall dashboard summary."""

        # Total inflow/outflow
        total_inflow = (
            self.db.query(func.sum(Transaction.amount))
            .filter(Transaction.type == TransactionType.CREDIT)
            .scalar() or 0.0
        )

        total_outflow = (
            self.db.query(func.sum(Transaction.amount))
            .filter(Transaction.type == TransactionType.DEBIT)
            .scalar() or 0.0
        )

        total_transactions = self.db.query(func.count(Transaction.id)).scalar() or 0

        # Current month
        current_month = datetime.now().month
        current_year = datetime.now().year

        current_month_summary = self.get_monthly_summary(current_year, current_month)

        return {
            "total_inflow": total_inflow,
            "total_outflow": total_outflow,
            "net_balance": total_inflow - total_outflow,
            "total_transactions": total_transactions,
            "current_month": {
                "inflow": current_month_summary.total_inflow,
                "outflow": current_month_summary.total_outflow,
                "net": current_month_summary.net_balance,
            },
            "available_years": self.get_all_years(),
        }
