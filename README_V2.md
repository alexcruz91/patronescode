# Versión 2 — Patrón Decorator (sobre la versión 1)

**Objetivo:** quitar la validación del token, copiada en cada método, y aplicarla en un solo lugar.

Cambios respecto a la versión 1:

- `utils/auth_decorators.py`: decorador `@token_required`, que envuelve cualquier método y valida
  el encabezado `Authorization` (acepta `abcd12345` o `Bearer abcd12345`).
- Los recursos lo aplican a todos sus métodos con `method_decorators = [token_required]`.
  Se eliminan las 7 copias del bloque de validación y las 3 funciones `is_valid_token`.
- `POST /products`, que antes no estaba protegido, ahora exige token.
- `config.py`: el token y las credenciales están en un único lugar (se pueden cambiar con variables de entorno).
  Así se corrige el token distinto de `favorites.py`: `/favorites` vuelve a funcionar.
- `auth.py` usa `request.get_json(silent=True)`: un cuerpo vacío ya no provoca un error 500.

Pendiente para la versión 3: la lógica de datos sigue mezclada con los recursos (IDs con `len()+1`,
validación de categorías duplicadas que no funciona, parsers redefinidos en cada llamada).

## Ejecución
```
pip install -r requirements.txt
python app.py
```

## Pruebas
```
python -m pytest -v tests
```
