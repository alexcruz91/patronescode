"""PATRÓN APLICADO: Repository (Fowler, 2002).

Problema original:
    Los recursos HTTP (capa de presentación) hacían todo: leían la base de
    datos, buscaban con ``next(...)``, calculaban IDs con ``len(lista) + 1``,
    validaban duplicados y filtraban. Ese código estaba repetido en cada
    recurso, con errores (IDs repetidos, duplicados no detectados) y atado al
    formato JSON concreto.

Solución:
    Un repositorio por entidad actúa como una "colección en memoria" de
    objetos de dominio. Los recursos solo piden ``repo.find_by_id(3)`` o
    ``repo.add(...)`` sin saber cómo ni dónde se guardan los datos. Cambiar
    el JSON por SQLite o PostgreSQL implicaría reescribir solo esta capa.
"""
from utils.database_connection import DatabaseConnection


class BaseRepository:
    """Operaciones comunes (CRUD) para cualquier colección del almacenamiento."""

    collection_name = None   # lo define cada subclase
    has_id = True            # False para colecciones sin campo 'id'

    def __init__(self, db=None):
        # Inyección de dependencia opcional: por defecto, el Singleton.
        self.db = db or DatabaseConnection.get_instance()

    # Lectura -----------------------------------------------------------
    def list_all(self):
        return self.db.get_collection(self.collection_name)

    def find_by(self, predicate):
        return [item for item in self.list_all() if predicate(item)]

    def find_first(self, predicate):
        return next((item for item in self.list_all() if predicate(item)), None)

    def find_by_id(self, entity_id):
        return self.find_first(lambda item: item.get("id") == entity_id)

    def exists(self, predicate):
        return self.find_first(predicate) is not None

    # Escritura ---------------------------------------------------------
    def _next_id(self, items):
        # max + 1 en lugar de len + 1: no repite IDs después de un borrado.
        return max((item.get("id", 0) for item in items), default=0) + 1

    def add(self, entity):
        with self.db.lock:
            items = self.list_all()
            new_entity = dict(entity)
            if self.has_id:
                new_entity = {"id": self._next_id(items), **new_entity}
            items.append(new_entity)
            self.db.save_collection(self.collection_name, items)
            return new_entity

    def delete_where(self, predicate):
        """Elimina los elementos que cumplan ``predicate``; devuelve cuántos."""
        with self.db.lock:
            items = self.list_all()
            remaining = [item for item in items if not predicate(item)]
            removed = len(items) - len(remaining)
            if removed:
                self.db.save_collection(self.collection_name, remaining)
            return removed
