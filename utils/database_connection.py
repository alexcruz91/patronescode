"""Capa de persistencia de la API.

PATRÓN APLICADO: Singleton (creacional).

Problema original:
    Cada recurso (ProductsResource, CategoriesResource, FavoritesResource) creaba
    su propia ``DatabaseConnection`` en cada petición HTTP y volvía a leer el
    archivo JSON. Existían varias "fuentes de verdad" en memoria a la vez y el
    recurso de favoritos apuntaba por error a un archivo distinto
    (``favorites.json``) que no existe.

Solución:
    ``DatabaseConnection`` garantiza una única instancia por proceso. Todos los
    recursos comparten la misma conexión, el archivo se carga una sola vez y la
    escritura en disco se centraliza en un único método (``_save``), con lo que
    desaparece el código duplicado de los métodos ``add_*`` / ``remove_*``.
"""
import copy
import json
import logging
import os
import threading

logger = logging.getLogger(__name__)

# Ruta por defecto: db.json en la raíz del proyecto, independiente del
# directorio desde el que se ejecute ``python app.py``.
DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db.json"
)

COLLECTIONS = ("products", "categories", "favorites")


class DatabaseConnection:
    """Conexión única (Singleton) al almacenamiento JSON."""

    _instance = None
    _instance_lock = threading.Lock()

    def __new__(cls, json_file_path=None):
        # Doble verificación con candado: segura cuando Flask atiende
        # peticiones en varios hilos.
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialize(json_file_path or DEFAULT_DB_PATH)
                    cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls):
        """Punto de acceso global y explícito a la instancia única."""
        return cls()

    @classmethod
    def reset_instance(cls):
        """Descarta la instancia (útil solo en pruebas automatizadas)."""
        with cls._instance_lock:
            cls._instance = None

    # ------------------------------------------------------------------ #
    # Inicialización y persistencia (un solo lugar para leer y escribir)  #
    # ------------------------------------------------------------------ #
    def _initialize(self, json_file_path):
        self.json_file_path = json_file_path
        self._write_lock = threading.Lock()
        self.data = {}
        self.connect()

    def connect(self):
        """Carga (o recarga) el archivo JSON en memoria."""
        try:
            with open(self.json_file_path, "r", encoding="utf-8") as json_file:
                self.data = json.load(json_file)
        except FileNotFoundError:
            logger.warning("Archivo %s no encontrado; se crea vacío.", self.json_file_path)
            self.data = {}
        for name in COLLECTIONS:
            self.data.setdefault(name, [])

    def _save(self):
        """Escritura atómica: primero a un temporal y luego se reemplaza."""
        tmp_path = self.json_file_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as json_file:
            json.dump(self.data, json_file, indent=4, ensure_ascii=False)
        os.replace(tmp_path, self.json_file_path)

    def _get(self, collection):
        # Se devuelve una COPIA: quien llama no puede alterar el estado interno
        # por accidente (en el original, el recurso hacía append sobre la misma
        # lista y luego add_* volvía a agregarla -> registros duplicados).
        return copy.deepcopy(self.data.get(collection, []))

    def _add(self, collection, item):
        with self._write_lock:
            self.data.setdefault(collection, []).append(copy.deepcopy(item))
            self._save()

    def _replace(self, collection, items):
        with self._write_lock:
            self.data[collection] = copy.deepcopy(items)
            self._save()

    # ------------------------------------------------------------------ #
    # API pública (se conservan los nombres originales)                   #
    # ------------------------------------------------------------------ #
    def get_products(self):
        return self._get("products")

    def add_product(self, new_product):
        self._add("products", new_product)

    def get_categories(self):
        return self._get("categories")

    def add_category(self, new_category):
        self._add("categories", new_category)

    def remove_category(self, category_name):
        remaining = [c for c in self.data["categories"] if c["name"] != category_name]
        self._replace("categories", remaining)

    def get_favorites(self):
        return self._get("favorites")

    def add_favorite(self, new_favorite):
        self._add("favorites", new_favorite)

    def remove_favorite(self, user_id, product_id):
        remaining = [
            f for f in self.data["favorites"]
            if not (f["user_id"] == user_id and f["product_id"] == product_id)
        ]
        self._replace("favorites", remaining)

    def save_favorites(self, favorites):
        """Método que el recurso original invocaba pero no existía."""
        self._replace("favorites", favorites)
