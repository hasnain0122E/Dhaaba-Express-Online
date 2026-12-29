"""Supplementary Milestone 6 kitchen & services contract tests (supplements tests/test_6_kitchen.py)."""

import asyncio

import httpx2
from helpers import place, signup, staff_headers

from app import kitchen, services


def test_weather_client_lifespan_closes_on_exit():
    async def run():
        gen = services.weather_client()
        client = await anext(gen)
        assert isinstance(client, httpx2.AsyncClient)
        assert not client.is_closed
        try:
            await anext(gen)
        except StopAsyncIteration:
            pass
        assert client.is_closed

    asyncio.run(run())


def test_delivery_minutes_handles_non_numeric_rain():
    async def check(payload):
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(lambda req: httpx2.Response(200, json=payload))
        ) as fake:
            return await services.delivery_minutes(fake)

    assert asyncio.run(check({"current": {"rain": "not-a-number"}})) == 30
    assert asyncio.run(check({"current": {"rain": None}})) == 30


def test_kitchen_cook_records_transitions_in_order(client, monkeypatch):
    seen = []
    real_set_status = kitchen.set_status

    def spy_set_status(order_id: int, status: str, minutes: int | None = None) -> None:
        seen.append((order_id, status, minutes))
        real_set_status(order_id, status, minutes=minutes)

    monkeypatch.setattr(kitchen, "set_status", spy_set_status)
    sara = signup(client, "sara")
    order_id = place(client, sara, {1: 1}).json()["id"]
    r = client.post("/kitchen/cook", headers=staff_headers(client))
    assert r.status_code == 202
    assert seen == [
        (order_id, "paid", None),
        (order_id, "cooking", None),
        (order_id, "delivered", 30),
    ]


def test_cook_with_no_waiting_orders_skips_background_batch(client, monkeypatch):
    called = []

    async def spy_process_all(claimed, http_client):
        called.append(claimed)

    monkeypatch.setattr("app.routers.kitchen.process_all", spy_process_all)
    r = client.post("/kitchen/cook", headers=staff_headers(client))
    assert r.status_code == 202
    assert r.json() == {"waiting": 0}
    assert called == []
