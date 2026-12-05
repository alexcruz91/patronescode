from flask import Flask
from flask_restful import Api

from endpoints.auth import AuthenticationResource
from endpoints.categories import CategoriesResource
from endpoints.favorites import FavoritesResource
from endpoints.products import ProductsResource
from endpoints.product_search import ProductSearchResource
from utils.database_connection import DatabaseConnection

app = Flask(__name__)
api = Api(app)

# Singleton: la conexión se crea una sola vez al arrancar la aplicación.
# (Se elimina la lectura de db.json que se hacía aquí y nunca se usaba.)
DatabaseConnection.get_instance()

api.add_resource(AuthenticationResource, '/auth')
api.add_resource(ProductsResource, '/products', '/products/<int:product_id>')
api.add_resource(CategoriesResource, '/categories', '/categories/<int:category_id>')
api.add_resource(FavoritesResource, '/favorites')
api.add_resource(ProductSearchResource, '/products/search')

if __name__ == '__main__':
    app.run(debug=True)
