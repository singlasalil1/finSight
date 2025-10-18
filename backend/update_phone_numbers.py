#!/usr/bin/env python3
"""
Update phone_number field for all existing transactions.
"""

from app.database import SessionLocal
from app.models.transaction import Transaction
from app.parsers.bank_patterns import extract_phone_number

def update_all_phone_numbers():
    """Extract phone numbers for all transactions."""
    db = SessionLocal()

    try:
        # Get all transactions
        transactions = db.query(Transaction).all()
        total = len(transactions)

        print(f"Found {total} transactions to update")
        print("=" * 80)

        updated_count = 0
        found_count = 0

        for i, transaction in enumerate(transactions, 1):
            phone = extract_phone_number(transaction.description)

            if phone:
                transaction.phone_number = phone
                updated_count += 1
                found_count += 1

                if found_count <= 20:  # Show first 20 extractions
                    print(f"\n{i}. {transaction.date} - {transaction.description[:60]}...")
                    print(f"   Phone: {phone}")

            # Commit in batches of 100
            if i % 100 == 0:
                db.commit()
                print(f"\nProcessed {i}/{total} transactions...")

        # Final commit
        db.commit()

        print("\n" + "=" * 80)
        print("Update Summary:")
        print(f"  Total transactions: {total}")
        print(f"  Phone numbers found: {found_count}")
        print(f"  Updated: {updated_count}")
        print("=" * 80)

        # Show phone number grouping
        print("\nPhone Number Grouping:")
        print("-" * 80)

        from sqlalchemy import text
        result = db.execute(text("""
            SELECT phone_number, COUNT(*) as transaction_count
            FROM transactions
            WHERE phone_number IS NOT NULL
            GROUP BY phone_number
            ORDER BY transaction_count DESC
        """))

        for row in result:
            print(f"  {row[0]}: {row[1]} transactions")

    except Exception as e:
        print(f"Error: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    update_all_phone_numbers()
