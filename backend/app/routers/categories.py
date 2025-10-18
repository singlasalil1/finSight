from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Category

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("/")
def get_categories(db: Session = Depends(get_db)):
    """Get all categories."""
    categories = db.query(Category).order_by(Category.name).all()

    return {
        "categories": [
            {
                "id": c.id,
                "name": c.name,
                "color": c.color,
                "keywords": c.keywords,
            }
            for c in categories
        ]
    }


@router.get("/{category_id}")
def get_category(category_id: int, db: Session = Depends(get_db)):
    """Get a specific category."""
    category = db.query(Category).filter(Category.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return {
        "id": category.id,
        "name": category.name,
        "color": category.color,
        "keywords": category.keywords,
    }


@router.post("/")
def create_category(
    name: str,
    keywords: List[str] = [],
    color: str = "#3B82F6",
    db: Session = Depends(get_db),
):
    """Create a new category."""

    # Check if category already exists
    existing = db.query(Category).filter(Category.name == name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")

    category = Category(name=name, keywords=keywords, color=color)
    db.add(category)
    db.commit()
    db.refresh(category)

    return {
        "id": category.id,
        "name": category.name,
        "color": category.color,
        "keywords": category.keywords,
    }


@router.patch("/{category_id}")
def update_category(
    category_id: int,
    name: str = None,
    keywords: List[str] = None,
    color: str = None,
    db: Session = Depends(get_db),
):
    """Update a category."""
    category = db.query(Category).filter(Category.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if name:
        category.name = name
    if keywords is not None:
        category.keywords = keywords
    if color:
        category.color = color

    db.commit()
    db.refresh(category)

    return {
        "id": category.id,
        "name": category.name,
        "color": category.color,
        "keywords": category.keywords,
    }


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """Delete a category."""
    category = db.query(Category).filter(Category.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Set transactions with this category to None
    from ..models import Transaction

    db.query(Transaction).filter(Transaction.category_id == category_id).update(
        {"category_id": None}
    )

    db.delete(category)
    db.commit()

    return {"message": "Category deleted successfully"}
