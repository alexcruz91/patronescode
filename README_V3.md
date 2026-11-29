# Versión 3 — Patrón Repository (sobre las versiones 1 y 2)

**Objetivo:** sacar de los recursos HTTP la lógica de acceso a datos y dejar cada clase con una sola responsabilidad.

Estructura por capas:

```
endpoints/      -> Presentación: recibe la petición HTTP y responde (Flask-RESTful)
repositories/   -> Acceso a datos por entidad (Repository)
utils/          -> Infraestructura: DatabaseConnection (Singleton) y @token_required (Decorator)
config.py       -> Configuración (token y credenciales)
```

Cambios respecto a la versión 2:

- `repositories/base_repository.py`: CRUD genérico (`list_all`, `find_by_id`, `find_by`, `add`, `delete_where`).
- `ProductRepository`, `CategoryRepository` y `FavoriteRepository` agregan las consultas propias de cada entidad.
- `DatabaseConnection` (Singleton) queda solo con `get_collection` / `save_collection`.
- Errores corregidos:
  - IDs con `max(id)+1` en lugar de `len()+1` (ya no se repiten después de borrar).
  - Categorías duplicadas: ahora se detectan sin distinguir mayúsculas y minúsculas (`409 Conflict`).
  - `DELETE /categories` ya no hace `parse_args()` antes de definir el argumento.
  - Favoritos: no se permiten duplicados (409), se valida que el producto exista (404) y borrar uno inexistente responde 404.
  - Se valida precio no negativo y nombre/categoría no vacíos.
  - Los parsers se definen una vez por módulo; se eliminan el `print` de depuración y los imports sin uso.
  - La respuesta de `POST /products` usa la clave `message` (antes `mensaje`), igual que el resto de la API.

## Ejecución
```
pip install -r requirements.txt
python app.py
```

## Pruebas
```
python -m pytest -v tests
```
