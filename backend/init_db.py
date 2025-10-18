"""
Database initialization script for FinSight.
This script creates all database tables.
"""

from app.database import engine, Base
from app.models import Upload, Transaction, Category, Person

def init_database():
    """Initialize the database by creating all tables."""
    print("Creating database tables...")

    try:
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully!")
        print("\nCreated tables:")
        print("  - uploads")
        print("  - transactions")
        print("  - categories")
        print("  - people")

    except Exception as e:
        print(f"✗ Error creating database tables: {str(e)}")
        raise

if __name__ == "__main__":
    init_database()
