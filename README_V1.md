# Versión 1 — Patrón Singleton

**Objetivo:** una única conexión a la base de datos JSON para toda la aplicación.

Cambios respecto al código original:

- `utils/database_connection.py`: `DatabaseConnection` es ahora un Singleton seguro para hilos
  (`__new__` + doble verificación con `threading.Lock`). Se accede con `DatabaseConnection.get_instance()`.
- La lectura y escritura del archivo se centralizan en `connect()` / `_save()` (escritura atómica);
  los métodos `add_*` / `remove_*` ya no repiten el mismo bloque de código.
- Los getters devuelven copias, lo que elimina el error que duplicaba cada producto o categoría creados.
- `FavoritesResource` usa la misma instancia y el mismo `db.json` (antes apuntaba a `favorites.json`, que no existía).
- Se agregan `remove_favorite` y `save_favorites` (este último se invocaba pero no existía).
- `app.py`: se elimina la lectura de `db.json` que nunca se usaba.

Pendiente para la versión 2: la validación del token sigue duplicada en cada método y el token de
`favorites.py` sigue siendo distinto (`abcd1234`), por lo que `/favorites` todavía responde 401.

## Ejecución
```
pip install -r requirements.txt
python app.py
```

## Pruebas
```
python -m pytest -v tests
```
