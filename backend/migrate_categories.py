#!/usr/bin/env python3
"""Add type, created_at, and updated_at columns to categories table."""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from app.database import SessionLocal
from sqlalchemy import text

def migrate_categories():
    """Add new columns to categories table."""
    db = SessionLocal()

    try:
        print("Adding new columns to categories table...")

        # Add type column with enum (values are case-sensitive, using uppercase as stored)
        db.execute(text("""
            ALTER TABLE categories
            ADD COLUMN IF NOT EXISTS type categorytype DEFAULT 'GENERAL' NOT NULL;
        """))

        # Add timestamp columns
        db.execute(text("""
            ALTER TABLE categories
            ADD COLUMN IF NOT EXISTS created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW();
        """))

        db.execute(text("""
            ALTER TABLE categories
            ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP WITH TIME ZONE;
        """))

        db.commit()
        print("✓ Migration successful!")

        # Show current categories
        result = db.execute(text("SELECT id, name, type FROM categories"))
        categories = result.fetchall()

        if categories:
            print(f"\nCurrent categories ({len(categories)}):")
            for cat in categories:
                print(f"  - {cat[1]} ({cat[2]})")
        else:
            print("\nNo categories found.")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Migration failed: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    migrate_categories()
