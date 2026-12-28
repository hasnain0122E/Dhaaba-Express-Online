"""Supplementary Milestone 3 menu contract tests (supplements tests/test_3_menu.py)."""

from helpers import DISH


def test_combined_filters_max_price_and_spicy(client):
    r = client.get("/menu", params={"max_price": 400, "spicy": True})
    assert r.status_code == 200
    assert [dish["name"] for dish in r.json()] == ["Biryani"]


def test_spicy_false_returns_only_non_spicy_available_dishes(client):
    r = client.get("/menu", params={"spicy": False})
    assert r.status_code == 200
    assert [dish["name"] for dish in r.json()] == ["Chai", "Daal", "Lassi", "Naan"]


def test_search_combined_no_match_and_length_limit(client):
    combined = client.get("/menu", params={"search": "A", "max_price": 100})
    assert combined.status_code == 200
    assert [dish["name"] for dish in combined.json()] == ["Chai", "Naan"]

    empty = client.get("/menu", params={"search": "pizza"})
    assert empty.status_code == 200
    assert empty.json() == []

    too_long = client.get("/menu", params={"search": "x" * 31})
    assert too_long.status_code == 422


def test_one_dish_hides_available_and_rejects_negative_id(client):
    r = client.get(f"/menu/{DISH['Chai']}")
    assert r.status_code == 200
    assert set(r.json()) == {"id", "name", "price", "spicy"}
    assert client.get("/menu/-1").status_code == 422


def test_menu_routes_are_public_and_tagged_in_openapi(client):
    schema = client.get("/openapi.json").json()
    assert schema["paths"]["/menu"]["get"]["tags"] == ["menu"]
    assert schema["paths"]["/menu/{dish_id}"]["get"]["tags"] == ["menu"]
    assert "security" not in schema["paths"]["/menu"]["get"]
    assert "security" not in schema["paths"]["/menu/{dish_id}"]["get"]
