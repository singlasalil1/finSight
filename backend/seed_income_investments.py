#!/usr/bin/env python3
"""Seed some sample income sources and investment platforms."""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from app.database import SessionLocal
from app.models.category import Category

def seed_categories():
    """Create sample income and investment categories."""
    db = SessionLocal()

    try:
        # Check if categories already exist
        existing = db.query(Category).filter(
            Category.type.in_(["INCOME", "INVESTMENT"])
        ).count()

        if existing > 0:
            print(f"Found {existing} income/investment categories already.")
            response = input("Do you want to add more? (yes/no): ").strip().lower()
            if response != 'yes':
                print("Skipping seed.")
                return

        # Sample income sources (based on actual transaction data)
        income_sources = [
            {
                "name": "Salary Income",
                "keywords": ["razorpay", "nference", "vgpy", "vegapay", "salary"],
                "type": "INCOME",
                "color": "#10B981"
            },
            {
                "name": "Freelance Income",
                "keywords": ["freelance", "upwork", "fiverr", "consulting"],
                "type": "INCOME",
                "color": "#059669"
            }
        ]

        # Sample investment platforms
        investment_platforms = [
            {
                "name": "Groww",
                "keywords": ["groww"],
                "type": "INVESTMENT",
                "color": "#3B82F6"
            },
            {
                "name": "Zerodha",
                "keywords": ["zerodha", "kite"],
                "type": "INVESTMENT",
                "color": "#2563EB"
            }
        ]

        print("\nAdding income sources...")
        for source in income_sources:
            # Check if already exists
            existing = db.query(Category).filter(Category.name == source["name"]).first()
            if existing:
                print(f"  ✓ {source['name']} already exists")
                continue

            category = Category(**source)
            db.add(category)
            print(f"  ✓ Added {source['name']}")

        print("\nAdding investment platforms...")
        for platform in investment_platforms:
            # Check if already exists
            existing = db.query(Category).filter(Category.name == platform["name"]).first()
            if existing:
                print(f"  ✓ {platform['name']} already exists")
                continue

            category = Category(**platform)
            db.add(category)
            print(f"  ✓ Added {platform['name']}")

        db.commit()

        print("\n" + "="*60)
        print("SEED COMPLETED!")
        print("="*60)

        # Show all income/investment categories
        income_cats = db.query(Category).filter(Category.type == "INCOME").all()
        investment_cats = db.query(Category).filter(Category.type == "INVESTMENT").all()

        print(f"\nIncome Sources ({len(income_cats)}):")
        for cat in income_cats:
            print(f"  - {cat.name}: {', '.join(cat.keywords)}")

        print(f"\nInvestment Platforms ({len(investment_cats)}):")
        for cat in investment_cats:
            print(f"  - {cat.name}: {', '.join(cat.keywords)}")

        print("\n" + "="*60)

    except Exception as e:
        db.rollback()
        print(f"\n[ERROR] Seed failed: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    seed_categories()
