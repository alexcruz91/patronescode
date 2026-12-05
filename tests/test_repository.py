"""Pruebas de la versión 3 (Repository)."""
from conftest import TOKEN, read_db
from repositories import CategoryRepository, FavoriteRepository, ProductRepository


def test_ids_no_se_repiten_tras_borrar(db_path):
    repo = CategoryRepository()
    a = repo.create("temporal-a")
    repo.delete_by_name("temporal-a")
    b = repo.create("temporal-b")
    ids = [c["id"] for c in repo.list_all()]
    assert b["id"] not in ids[:-1]
    assert b["id"] == max(ids) and b["id"] >= a["id"]


def test_producto_nuevo_usa_max_mas_uno(client, db_path):
    max_id = max(p["id"] for p in read_db(db_path)["products"])
    r = client.post("/products", headers=TOKEN, json={"name": "Bufanda", "category": "kids", "price": 12})
    assert r.status_code == 201 and r.get_json()["product"]["id"] == max_id + 1


def test_categoria_duplicada_se_rechaza(client):
    assert client.post("/categories", headers=TOKEN, json={"name": "Sports"}).status_code == 201
    assert client.post("/categories", headers=TOKEN, json={"name": "sports"}).status_code == 409


def test_borrar_categoria(client, db_path):
    client.post("/categories", headers=TOKEN, json={"name": "sports"})
    assert client.delete("/categories", headers=TOKEN, json={"name": "sports"}).status_code == 200
    assert all(c["name"] != "sports" for c in read_db(db_path)["categories"])
    assert client.delete("/categories", headers=TOKEN, json={"name": "sports"}).status_code == 404


def test_filtro_por_categoria(db_path):
    assert all(p["category"] == "kids" for p in ProductRepository().find_by_category("KIDS"))


def test_precio_negativo_se_rechaza(client):
    r = client.post("/products", headers=TOKEN, json={"name": "X", "category": "kids", "price": -1})
    assert r.status_code == 400


def test_ciclo_de_favoritos(client, db_path):
    body = {"user_id": 1, "product_id": 2}
    assert client.post("/favorites", headers=TOKEN, json=body).status_code == 201
    assert client.post("/favorites", headers=TOKEN, json=body).status_code == 409
    assert FavoriteRepository().find_by_user(1) == [body]
    assert client.delete("/favorites", headers=TOKEN, json=body).status_code == 200
    assert client.delete("/favorites", headers=TOKEN, json=body).status_code == 404


def test_favorito_de_producto_inexistente(client):
    r = client.post("/favorites", headers=TOKEN, json={"user_id": 1, "product_id": 9999})
    assert r.status_code == 404
