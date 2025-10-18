#!/usr/bin/env python3
"""
Update person_name field for all existing transactions using improved extraction.
"""

from app.database import SessionLocal
from app.models.transaction import Transaction
from app.parsers.bank_patterns import extract_person_name

def update_all_person_names():
    """Re-extract person names for all transactions."""
    db = SessionLocal()

    try:
        # Get all transactions
        transactions = db.query(Transaction).all()
        total = len(transactions)

        print(f"Found {total} transactions to update")
        print("=" * 80)

        updated_count = 0
        unchanged_count = 0

        for i, transaction in enumerate(transactions, 1):
            old_name = transaction.person_name
            new_name = extract_person_name(transaction.description)

            if old_name != new_name:
                transaction.person_name = new_name
                updated_count += 1

                if i <= 20:  # Show first 20 updates
                    print(f"\n{i}. {transaction.date} - {transaction.description[:60]}...")
                    print(f"   Old: {old_name if old_name else '(None)'}")
                    print(f"   New: {new_name if new_name else '(None)'}")
            else:
                unchanged_count += 1

            # Commit in batches of 100
            if i % 100 == 0:
                db.commit()
                print(f"\nProcessed {i}/{total} transactions...")

        # Final commit
        db.commit()

        print("\n" + "=" * 80)
        print("Update Summary:")
        print(f"  Total transactions: {total}")
        print(f"  Updated: {updated_count}")
        print(f"  Unchanged: {unchanged_count}")
        print("=" * 80)

    except Exception as e:
        print(f"Error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    update_all_person_names()
