"""Supplementary Milestone 2 schema contract tests (supplements tests/test_2_schemas.py)."""

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.schemas import (
    CookStarted,
    DishPublic,
    MenuFilter,
    OrderCreate,
    OrderItemIn,
    OrderItemPublic,
    SalesReport,
    StatusEvent,
    Token,
)

ADDRESS = "House 12, Street 4, Gulshan, Karachi"


def test_token_defaults_and_override():
    token = Token(access_token="jwt-token-value")
    assert token.model_dump() == {"access_token": "jwt-token-value", "token_type": "bearer"}
    custom = Token(access_token="jwt-token-value", token_type="custom")
    assert custom.token_type == "custom"


def test_dish_public_hides_available_field():
    row = SimpleNamespace(id=7, name="Karahi", price=1200, spicy=True, available=True)
    data = DishPublic.model_validate(row).model_dump()
    assert data == {"id": 7, "name": "Karahi", "price": 1200, "spicy": True}
    assert "available" not in data


def test_menu_filter_defaults_and_search_limit():
    empty = MenuFilter()
    assert empty.max_price is None and empty.spicy is None and empty.search is None
    valid = MenuFilter.model_validate({"search": "a" * 30})
    assert valid.search == "a" * 30
    with pytest.raises(ValidationError):
        MenuFilter.model_validate({"search": "a" * 31})


def test_order_item_in_dish_id_and_default_quantity():
    item = OrderItemIn(dish_id=1)
    assert item.quantity == 1
    with pytest.raises(ValidationError):
        OrderItemIn(dish_id=0)


def test_order_create_address_strip_and_max_length():
    with pytest.raises(ValidationError):
        OrderCreate(items=[{"dish_id": 1}], address="   short  ")
    with pytest.raises(ValidationError):
        OrderCreate(items=[{"dish_id": 1}], address="x" * 201)
    # Extra price/total fields from untrusted clients must be ignored, not rejected
    order = OrderCreate.model_validate(
        {"items": [{"dish_id": 1, "quantity": 1, "price": 1}], "address": ADDRESS, "total": 1}
    )
    assert order.items[0].dish_id == 1


def test_order_item_public_from_attributes():
    row = SimpleNamespace(id=99, order_id=5, dish_id=1, dish_name="Chai", quantity=2, unit_price=80, line_total=160)
    data = OrderItemPublic.model_validate(row).model_dump()
    assert data == {"dish_id": 1, "dish_name": "Chai", "quantity": 2, "unit_price": 80, "line_total": 160}


def test_status_event_delivery_minutes_default_and_value():
    placed = StatusEvent(order_id=1, status="placed")
    assert placed.delivery_minutes is None
    delivered = StatusEvent(order_id=1, status="delivered", delivery_minutes=50)
    assert delivered.delivery_minutes == 50


def test_cook_started_schema():
    assert CookStarted(waiting=2).model_dump() == {"waiting": 2}
    assert CookStarted(waiting=0).waiting == 0
    with pytest.raises(ValidationError):
        CookStarted(waiting=-1)


def test_sales_report_schema():
    report = SalesReport(
        orders=4,
        by_status={"cancelled": 1, "delivered": 1, "failed": 1, "placed": 1},
        revenue=1360,
        best_seller="Chai",
    )
    assert report.model_dump() == {
        "orders": 4,
        "by_status": {"cancelled": 1, "delivered": 1, "failed": 1, "placed": 1},
        "revenue": 1360,
        "best_seller": "Chai",
    }
    empty = SalesReport(orders=0, by_status={}, revenue=0, best_seller=None)
    assert empty.best_seller is None
