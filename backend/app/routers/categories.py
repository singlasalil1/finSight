from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from ..database import get_db
from ..models import Category


class CategoryCreate(BaseModel):
    name: str
    keywords: List[str] = []
    color: str = "#3B82F6"
    type: str = "GENERAL"


class CategoryUpdate(BaseModel):
    name: str = None
    keywords: List[str] = None
    color: str = None
    type: str = None

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("/")
def get_categories(type: str = None, db: Session = Depends(get_db)):
    """Get all categories, optionally filtered by type (INCOME, INVESTMENT, GENERAL)."""
    query = db.query(Category)

    if type:
        query = query.filter(Category.type == type.upper())

    categories = query.order_by(Category.name).all()

    return {
        "categories": [
            {
                "id": c.id,
                "name": c.name,
                "color": c.color,
                "keywords": c.keywords,
                "type": c.type,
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
        "type": category.type,
    }


@router.post("/")
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
):
    """Create a new category (income source, investment platform, or general)."""

    # Validate type
    valid_types = ["INCOME", "INVESTMENT", "GENERAL"]
    if category_data.type.upper() not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid category type. Must be one of: {', '.join(valid_types)}"
        )

    # Check if category already exists
    existing = db.query(Category).filter(Category.name == category_data.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")

    category = Category(
        name=category_data.name,
        keywords=category_data.keywords,
        color=category_data.color,
        type=category_data.type.upper()
    )
    db.add(category)
    db.commit()
    db.refresh(category)

    return {
        "id": category.id,
        "name": category.name,
        "color": category.color,
        "keywords": category.keywords,
        "type": category.type,
    }


@router.patch("/{category_id}")
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
):
    """Update a category."""
    category = db.query(Category).filter(Category.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if category_data.name:
        category.name = category_data.name
    if category_data.keywords is not None:
        category.keywords = category_data.keywords
    if category_data.color:
        category.color = category_data.color
    if category_data.type:
        valid_types = ["INCOME", "INVESTMENT", "GENERAL"]
        if category_data.type.upper() not in valid_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid category type. Must be one of: {', '.join(valid_types)}"
            )
        category.type = category_data.type.upper()

    db.commit()
    db.refresh(category)

    return {
        "id": category.id,
        "name": category.name,
        "color": category.color,
        "keywords": category.keywords,
        "type": category.type,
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
