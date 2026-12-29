"""Supplementary Milestone 7 live SSE & sales report tests (supplements tests/test_7_live.py)."""

import json

from helpers import place, signup, staff_headers

from app import payment_company


def read_events(client, headers, order_id):
    with client.stream("GET", f"/orders/{order_id}/events", headers=headers) as r:
        assert r.status_code == 200
        text = r.read().decode()
    return [json.loads(line[5:]) for line in text.splitlines() if line.startswith("data:")]


def test_sales_report_empty_and_no_delivered_orders(client):
    staff = staff_headers(client)
    empty = client.get("/reports/sales", headers=staff).json()
    assert empty == {"orders": 0, "by_status": {}, "revenue": 0, "best_seller": None}

    sara = signup(client, "sara")
    oid = place(client, sara, {1: 2}).json()["id"]
    client.post(f"/orders/{oid}/cancel", headers=sara)
    place(client, sara, {7: 1})

    no_delivered = client.get("/reports/sales", headers=staff).json()
    assert no_delivered == {
        "orders": 2,
        "by_status": {"cancelled": 1, "placed": 1},
        "revenue": 0,
        "best_seller": None,
    }


def test_staff_can_watch_customer_order_events(client):
    sara = signup(client, "sara")
    order_id = place(client, sara, {1: 1}).json()["id"]
    staff = staff_headers(client)
    client.post("/kitchen/cook", headers=staff)
    events = read_events(client, staff, order_id)
    assert events == [{"order_id": order_id, "status": "delivered", "delivery_minutes": 30}]


def test_failed_order_stream_ends_immediately(client, monkeypatch):
    sara = signup(client, "sara")
    order_id = place(client, sara, {1: 1}).json()["id"]

    async def decline(oid, amount):
        raise ConnectionError("card declined")

    monkeypatch.setattr(payment_company, "charge", decline)
    client.post("/kitchen/cook", headers=staff_headers(client))
    events = read_events(client, sara, order_id)
    assert [e["status"] for e in events] == ["failed"]


def test_sales_report_requires_authentication(client):
    assert client.get("/reports/sales").status_code == 401


def test_openapi_contains_all_13_required_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]
    expected = {
        ("/health", "get"),
        ("/menu", "get"),
        ("/menu/{dish_id}", "get"),
        ("/auth/register", "post"),
        ("/auth/token", "post"),
        ("/auth/me", "get"),
        ("/orders", "post"),
        ("/orders", "get"),
        ("/orders/{order_id}", "get"),
        ("/orders/{order_id}/cancel", "post"),
        ("/orders/{order_id}/events", "get"),
        ("/kitchen/cook", "post"),
        ("/reports/sales", "get"),
    }
    actual = {(path, method) for path, methods in paths.items() for method in methods}
    assert expected <= actual
