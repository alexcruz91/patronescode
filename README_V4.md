# V4 – Búsqueda avanzada de productos

Extiende el commit 0066f82 de `dev` sin alterar los endpoints existentes. Strategy encapsula filtros y Service Layer organiza búsqueda, orden y paginación. Se reutilizan Repository, Decorator y Singleton. No modifica db.json.

## Ejecución
`python -m pip install -r requirements.txt`

`python app.py`

`python -m pytest -v tests`

GET `/products/search` con Authorization Bearer del login existente. Parámetros opcionales: `name`, `category`, `min_price`, `max_price`, `sort` (name_asc, name_desc, price_asc, price_desc), `page` (>=1), `page_size` (1–100). Los filtros se combinan con AND; los límites son inclusivos. Respuesta: items, total, page, page_size, total_pages. 400 para parámetros inválidos; 401 sin autenticación. La paginación fuera de rango devuelve lista vacía. Los duplicados históricos se conservan.

Importar `postman/ProductSearch.postman_collection.json` y configurar token obtenido de POST /auth. No subir tokens reales.

## Límites
Filtrado en memoria, almacenamiento JSON y autenticación académica existentes; no se afirma escalabilidad distribuida ni seguridad de producción. Las pruebas de integración y regresión se deben ejecutar en el entorno del equipo. UML y secuencia en docs/.
