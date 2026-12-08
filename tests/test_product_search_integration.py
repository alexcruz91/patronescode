import json
import pytest
from config import API_TOKEN

HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}
URL = "/products/search"

def test_search_matches_database(client, db_path):
    before = db_path.read_bytes()
    products = json.loads(before)["products"]
    expected = sorted([p for p in products if p["category"].casefold() == "men" and 10 <= p["price"] <= 100], key=lambda p: p["price"])
    response = client.get(URL, query_string={"category":"men", "min_price":10, "max_price":100, "sort":"price_asc", "page_size":2}, headers=HEADERS)
    assert response.status_code == 200
    assert response.json["items"] == expected[:2]
    assert response.json["total"] == len(expected)
    assert db_path.read_bytes() == before

@pytest.mark.parametrize("headers", [{}, {"Authorization":"Bearer invalid-token"}])
def test_search_authentication(client, headers):
    assert client.get(URL, headers=headers).status_code == 401

@pytest.mark.parametrize("query", [{"min_price":"abc"}, {"min_price":"nan"}, {"max_price":-1}, {"min_price":50,"max_price":10}, {"page":0}, {"page_size":101}, {"sort":"invalid"}])
def test_search_invalid(client, query):
    assert client.get(URL, query_string=query, headers=HEADERS).status_code == 400

def test_search_empty(client):
    response = client.get(URL, query_string={"name":"__no_such_product__"}, headers=HEADERS)
    assert response.status_code == 200
    assert response.json == {"items":[], "total":0, "page":1, "page_size":10, "total_pages":0}

def test_original_products_route(client):
    response = client.get("/products", headers=HEADERS)
    assert response.status_code == 200
    assert isinstance(response.json, list)
