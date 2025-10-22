#!/usr/bin/env python3
"""Normalize existing vendor names in the database using fuzzy matching."""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.transaction import Transaction
from app.parsers.bank_patterns import normalize_vendor_name
from sqlalchemy import func

def normalize_vendors():
    """Normalize all vendor names in the database."""
    db = SessionLocal()

    try:
        # Get all unique vendor names and their counts
        vendor_stats = db.query(
            Transaction.person_name,
            func.count(Transaction.id).label('count')
        ).filter(
            Transaction.person_name.isnot(None)
        ).group_by(
            Transaction.person_name
        ).order_by(
            func.count(Transaction.id).desc()
        ).all()

        print(f"\n{'='*80}")
        print(f"Found {len(vendor_stats)} unique vendor names")
        print(f"{'='*80}\n")

        # Show before state
        print("BEFORE NORMALIZATION:")
        print(f"{'Vendor Name':<40} {'Count':<10} {'Will Become':<40}")
        print("-" * 90)

        changes = {}
        for vendor, count in vendor_stats[:30]:  # Show top 30
            normalized = normalize_vendor_name(vendor)
            if vendor != normalized:
                changes[vendor] = normalized
                print(f"{vendor:<40} {count:<10} -> {normalized:<40}")
            else:
                print(f"{vendor:<40} {count:<10} (no change)")

        if len(vendor_stats) > 30:
            print(f"\n... and {len(vendor_stats) - 30} more vendors")

        print(f"\n\nFound {len(changes)} vendor names that will be normalized")

        # Ask for confirmation
        response = input("\nDo you want to proceed with normalization? (yes/no): ").strip().lower()

        if response != 'yes':
            print("Normalization cancelled.")
            return

        # Perform normalization
        print("\n" + "="*80)
        print("NORMALIZING VENDORS...")
        print("="*80 + "\n")

        total_updated = 0
        for old_name, new_name in changes.items():
            result = db.query(Transaction).filter(
                Transaction.person_name == old_name
            ).update(
                {Transaction.person_name: new_name},
                synchronize_session=False
            )
            total_updated += result
            print(f"✓ Updated {result} transactions: '{old_name}' -> '{new_name}'")

        db.commit()

        print(f"\n{'='*80}")
        print(f"SUCCESS! Updated {total_updated} transactions")
        print(f"{'='*80}\n")

        # Show after state
        print("\nAFTER NORMALIZATION:")
        vendor_stats_after = db.query(
            Transaction.person_name,
            func.count(Transaction.id).label('count')
        ).filter(
            Transaction.person_name.isnot(None)
        ).group_by(
            Transaction.person_name
        ).order_by(
            func.count(Transaction.id).desc()
        ).all()

        print(f"{'Vendor Name':<40} {'Transaction Count':<20}")
        print("-" * 60)
        for vendor, count in vendor_stats_after[:30]:
            print(f"{vendor:<40} {count:<20}")

        if len(vendor_stats_after) > 30:
            print(f"\n... and {len(vendor_stats_after) - 30} more vendors")

        print(f"\n{'='*80}")
        print(f"Unique vendors BEFORE: {len(vendor_stats)}")
        print(f"Unique vendors AFTER: {len(vendor_stats_after)}")
        print(f"Vendors consolidated: {len(vendor_stats) - len(vendor_stats_after)}")
        print(f"{'='*80}\n")

    except Exception as e:
        db.rollback()
        print(f"\n[ERROR] Normalization failed: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    normalize_vendors()
