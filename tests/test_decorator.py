"""Pruebas de la versión 2 (Decorator)."""
import pytest

from conftest import TOKEN

PROTEGIDOS = [
    ("get", "/products", None),
    ("get", "/products/1", None),
    ("post", "/products", {"name": "X", "category": "kids", "price": 1}),
    ("get", "/categories", None),
    ("post", "/categories", {"name": "nueva"}),
    ("delete", "/categories", {"name": "men"}),
    ("get", "/favorites", None),
    ("post", "/favorites", {"user_id": 1, "product_id": 1}),
    ("delete", "/favorites", {"user_id": 1, "product_id": 1}),
]


@pytest.mark.parametrize("method,url,body", PROTEGIDOS)
def test_sin_token_responde_401(client, method, url, body):
    r = getattr(client, method)(url, json=body)
    assert r.status_code == 401
    assert r.get_json()["message"] == "Unauthorized access token not found"


@pytest.mark.parametrize("method,url,body", PROTEGIDOS)
def test_token_invalido_responde_401(client, method, url, body):
    r = getattr(client, method)(url, json=body, headers={"Authorization": "malo"})
    assert r.status_code == 401
    assert r.get_json()["message"] == "Unauthorized invalid token"


def test_acepta_formato_bearer(client):
    r = client.get("/products", headers={"Authorization": "Bearer abcd12345"})
    assert r.status_code == 200


def test_favoritos_funcionan_con_el_token_unico(client):
    assert client.get("/favorites", headers=TOKEN).status_code == 200


def test_login_devuelve_el_token_de_config(client):
    r = client.post("/auth", json={"username": "student", "password": "desingp"})
    assert r.status_code == 200 and r.get_json()["token"] == "abcd12345"
    assert client.post("/auth").status_code == 401   # sin cuerpo: ya no es error 500
