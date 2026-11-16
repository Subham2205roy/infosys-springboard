"""Sample CRUD endpoints for Items using SQLAlchemy ORM and PostgreSQL."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.database import get_db
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse

router = APIRouter()


@router.post(
    "/items",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new Item",
    description="Inserts a new Item record into the PostgreSQL database using SQLAlchemy ORM.",
    tags=["Items"],
)
def create_item(
    item_in: ItemCreate,
    db: Session = Depends(get_db),
) -> Item:
    """Create a new item in the database."""
    item = Item(
        title=item_in.title,
        description=item_in.description,
        is_active=item_in.is_active,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get(
    "/items",
    response_model=List[ItemResponse],
    status_code=status.HTTP_200_OK,
    summary="List Items",
    description="Retrieves a list of Items from PostgreSQL with optional pagination.",
    tags=["Items"],
)
def list_items(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
) -> List[Item]:
    """Retrieve all items."""
    stmt = select(Item).offset(skip).limit(limit)
    items = db.scalars(stmt).all()
    return list(items)


@router.get(
    "/items/{item_id}",
    response_model=ItemResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Item by ID",
    description="Fetches a single Item from PostgreSQL by its primary key.",
    tags=["Items"],
)
def get_item(
    item_id: int,
    db: Session = Depends(get_db),
) -> Item:
    """Retrieve an item by ID."""
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found",
        )
    return item
