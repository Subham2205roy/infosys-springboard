"""Tests for SQLAlchemy ORM and PostgreSQL integration."""

from app.models.item import Item


def test_db_session_and_orm_operations(db_session):
    """Verify ORM model creation, query, and rollback in PostgreSQL."""
    # Create item
    new_item = Item(
        title="Test PostgreSQL Connection",
        description="Verifying SQLAlchemy ORM integration with PostgreSQL",
        is_active=True,
    )
    db_session.add(new_item)
    db_session.commit()
    db_session.refresh(new_item)

    assert new_item.id is not None
    assert new_item.title == "Test PostgreSQL Connection"
    assert new_item.created_at is not None

    # Query item
    queried_item = db_session.get(Item, new_item.id)
    assert queried_item is not None
    assert queried_item.id == new_item.id

    # Clean up test item
    db_session.delete(queried_item)
    db_session.commit()


def test_items_api_crud(client):
    """Verify Item CRUD via FastAPI HTTP endpoints."""
    # 1. Create item
    payload = {
        "title": "API Test Item",
        "description": "Created through FastAPI endpoint",
        "is_active": True,
    }
    create_resp = client.post("/api/v1/items", json=payload)
    assert create_resp.status_code == 201
    created_item = create_resp.json()
    item_id = created_item["id"]
    assert created_item["title"] == payload["title"]

    # 2. Get item by ID
    get_resp = client.get(f"/api/v1/items/{item_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == item_id

    # 3. List items
    list_resp = client.get("/api/v1/items")
    assert list_resp.status_code == 200
    items = list_resp.json()
    assert any(it["id"] == item_id for it in items)
