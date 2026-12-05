"""Pruebas del Singleton (heredado de la versión 1, adaptado a la API genérica)."""
from conftest import TOKEN, read_db
from utils.database_connection import DatabaseConnection


def test_siempre_es_la_misma_instancia(db_path):
    a = DatabaseConnection.get_instance()
    b = DatabaseConnection()
    c = DatabaseConnection("otro_archivo.json")  # se ignora: ya existe la instancia
    assert a is b is c
    assert a.json_file_path == str(db_path)


def test_getters_devuelven_copias(db_path):
    db = DatabaseConnection.get_instance()
    productos = db.get_collection("products")
    productos.append({"id": 999})
    assert {"id": 999} not in db.get_collection("products")


def test_crear_producto_no_lo_duplica(client, db_path):
    antes = len(read_db(db_path)["products"])
    r = client.post("/products", headers=TOKEN, json={"name": "Gorra", "category": "kids", "price": 5})
    assert r.status_code == 201
    assert len(read_db(db_path)["products"]) == antes + 1   # en el original quedaba +2


def test_favoritos_usan_el_mismo_archivo(db_path):
    db = DatabaseConnection.get_instance()
    db.save_collection("favorites", [{"user_id": 1, "product_id": 2}])
    assert read_db(db_path)["favorites"] == [{"user_id": 1, "product_id": 2}]
    db.save_collection("favorites", [])
    assert read_db(db_path)["favorites"] == []
