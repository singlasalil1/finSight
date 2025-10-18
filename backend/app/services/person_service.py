from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from ..models import Person, Transaction
from ..models.transaction import TransactionType


class PersonService:
    """Service for managing person summaries."""

    def __init__(self, db: Session):
        self.db = db

    def update_all_summaries(self):
        """Update summaries for all persons in the database."""

        # Get all unique person names from transactions
        person_names = (
            self.db.query(Transaction.person_name)
            .filter(Transaction.person_name.isnot(None))
            .distinct()
            .all()
        )

        for (person_name,) in person_names:
            self.update_person_summary(person_name)

    def update_person_summary(self, person_name: str):
        """Update summary for a specific person."""

        # Calculate totals
        debits = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                Transaction.person_name == person_name,
                Transaction.type == TransactionType.DEBIT,
            )
            .scalar() or 0.0
        )

        credits = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                Transaction.person_name == person_name,
                Transaction.type == TransactionType.CREDIT,
            )
            .scalar() or 0.0
        )

        transaction_count = (
            self.db.query(func.count(Transaction.id))
            .filter(Transaction.person_name == person_name)
            .scalar() or 0
        )

        # Get or create person record
        person = self.db.query(Person).filter(Person.name == person_name).first()

        if not person:
            person = Person(name=person_name)
            self.db.add(person)

        # Update values
        person.total_given = debits
        person.total_received = credits
        person.net_balance = credits - debits
        person.transaction_count = transaction_count

        self.db.commit()

    def get_all_persons(self, order_by: str = "net_balance") -> List[Person]:
        """Get all persons ordered by specified field."""

        query = self.db.query(Person)

        if order_by == "net_balance":
            query = query.order_by(Person.net_balance.desc())
        elif order_by == "total_given":
            query = query.order_by(Person.total_given.desc())
        elif order_by == "total_received":
            query = query.order_by(Person.total_received.desc())
        elif order_by == "name":
            query = query.order_by(Person.name)

        return query.all()

    def get_person_by_name(self, name: str) -> Person:
        """Get person by name."""
        return self.db.query(Person).filter(Person.name == name).first()
