"""Supplementary Milestone 5 order contract tests (supplements tests/test_5_orders.py)."""

from helpers import ADDRESS, DISH, place, signup, staff_headers
from sqlalchemy import event


def test_create_order_loads_dishes_in_one_query(client):
    from app.database import engine

    sara = signup(client, "sara")
    dish_selects = []

    def before_execute(conn, cursor, statement, parameters, context, executemany):
        sql = statement.lower()
        if sql.startswith("select") and "from dish" in sql:
            dish_selects.append(statement)

    event.listen(engine, "before_cursor_execute", before_execute)
    try:
        r = place(client, sara, {DISH["Chai"]: 1, DISH["Naan"]: 2, DISH["Biryani"]: 1})
        assert r.status_code == 201
    finally:
        event.remove(engine, "before_cursor_execute", before_execute)

    assert len(dish_selects) == 1


def test_invalid_order_id_path_returns_422(client):
    sara = signup(client, "sara")
    assert client.get("/orders/0", headers=sara).status_code == 422
    assert client.post("/orders/0/cancel", headers=sara).status_code == 422


def test_staff_cancel_and_claimed_order_cannot_be_cancelled(client):
    from sqlalchemy import update
    from sqlmodel import Session

    from app.database import engine
    from app.models import Order

    sara = signup(client, "sara")
    staff = staff_headers(client)
    first_id = place(client, sara, {DISH["Chai"]: 1}).json()["id"]
    second_id = place(client, sara, {DISH["Naan"]: 1}).json()["id"]

    assert client.post(f"/orders/{first_id}/cancel", headers=staff).json()["status"] == "cancelled"

    with Session(engine) as session:
        session.execute(update(Order).where(Order.id == second_id).values(status="paying"))
        session.commit()

    r = client.post(f"/orders/{second_id}/cancel", headers=sara)
    assert r.status_code == 409
    assert r.json() == {"detail": "Only placed orders can be cancelled"}


def test_list_orders_only_returns_callers_orders_without_user_id(client):
    sara = signup(client, "sara")
    staff = staff_headers(client)
    place(client, sara, {DISH["Chai"]: 1})
    assert client.get("/orders", headers=staff).json() == []
    mine = client.get("/orders", headers=sara).json()
    assert len(mine) == 1
    assert "user_id" not in mine[0]
