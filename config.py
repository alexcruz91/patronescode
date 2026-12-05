"""Configuración centralizada.

Antes, el token estaba "quemado" en cuatro archivos distintos y con valores
diferentes ('abcd12345' en products/categories/auth y 'abcd1234' en favorites).
Ahora existe un único lugar; se puede sobrescribir con variables de entorno.
"""
import os

API_TOKEN = os.environ.get("API_TOKEN", "abcd12345")
AUTH_USERNAME = os.environ.get("AUTH_USERNAME", "student")
AUTH_PASSWORD = os.environ.get("AUTH_PASSWORD", "desingp")
