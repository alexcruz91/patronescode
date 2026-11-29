"""Autenticación por token.

PATRÓN APLICADO: Decorator (estructural).

Problema original:
    Cada método HTTP (get, post, delete) de cada recurso repetía el mismo
    bloque de 5 líneas para leer y validar el encabezado ``Authorization``
    (7 copias en total), cada archivo tenía su propia función
    ``is_valid_token`` y ``POST /products`` se había quedado sin validar.

Solución:
    ``token_required`` envuelve cualquier método y le agrega la validación del
    token sin modificar su código. Los recursos lo aplican a todos sus
    métodos con ``method_decorators = [token_required]`` (mecanismo nativo de
    Flask-RESTful), de modo que es imposible "olvidar" proteger un endpoint.
"""
from functools import wraps

from flask import request

import config

BEARER_PREFIX = "Bearer "


def extract_token(header_value):
    """Acepta 'abcd12345' (formato original) o 'Bearer abcd12345'."""
    if not header_value:
        return None
    if header_value.startswith(BEARER_PREFIX):
        return header_value[len(BEARER_PREFIX):].strip()
    return header_value.strip()


def is_valid_token(token):
    return token == config.API_TOKEN


def token_required(func):
    """Decorador: ejecuta ``func`` solo si la petición trae un token válido."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        token = extract_token(request.headers.get("Authorization"))
        if not token:
            return {"message": "Unauthorized access token not found"}, 401
        if not is_valid_token(token):
            return {"message": "Unauthorized invalid token"}, 401
        return func(*args, **kwargs)

    return wrapper
