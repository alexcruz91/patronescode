"""Capa de persistencia de la API.

PATRONES: Singleton (versión 1) — en la versión 3 la clase queda reducida a su
única responsabilidad: leer y escribir colecciones del archivo JSON. La lógica
propia de cada entidad (productos, categorías, favoritos) se trasladó a los
repositorios (``repositories/``).
"""
import copy
import json
import logging
import os
import threading

logger = logging.getLogger(__name__)

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db.json"
)

COLLECTIONS = ("products", "categories", "favorites")


class DatabaseConnection:
    """Conexión única (Singleton) al almacenamiento JSON."""

    _instance = None
    _instance_lock = threading.Lock()

    def __new__(cls, json_file_path=None):
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialize(json_file_path or DEFAULT_DB_PATH)
                    cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls):
        return cls()

    @classmethod
    def reset_instance(cls):
        with cls._instance_lock:
            cls._instance = None

    def _initialize(self, json_file_path):
        self.json_file_path = json_file_path
        self._write_lock = threading.RLock()
        self.data = {}
        self.connect()

    def connect(self):
        try:
            with open(self.json_file_path, "r", encoding="utf-8") as json_file:
                self.data = json.load(json_file)
        except FileNotFoundError:
            logger.warning("Archivo %s no encontrado; se crea vacío.", self.json_file_path)
            self.data = {}
        for name in COLLECTIONS:
            self.data.setdefault(name, [])

    def _save(self):
        tmp_path = self.json_file_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as json_file:
            json.dump(self.data, json_file, indent=4, ensure_ascii=False)
        os.replace(tmp_path, self.json_file_path)

    # API genérica usada por los repositorios -------------------------------
    def get_collection(self, name):
        """Copia de la colección: nadie modifica el estado interno por accidente."""
        return copy.deepcopy(self.data.get(name, []))

    def save_collection(self, name, items):
        with self._write_lock:
            self.data[name] = copy.deepcopy(items)
            self._save()

    @property
    def lock(self):
        """Candado para operaciones de lectura-modificación-escritura."""
        return self._write_lock
