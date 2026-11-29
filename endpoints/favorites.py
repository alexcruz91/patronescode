from flask_restful import Resource, reqparse

from utils.auth_decorators import token_required
from utils.database_connection import DatabaseConnection


class FavoritesResource(Resource):
    # Decorator: la autenticación se aplica a todos los métodos del recurso.
    # Además se corrige el token distinto ('abcd1234') que este archivo usaba
    # y que hacía imposible acceder a /favorites.
    method_decorators = [token_required]

    def __init__(self):
        self.db = DatabaseConnection.get_instance()
        self.favorites = self.db.get_favorites()

    def get(self):
        return self.db.get_favorites(), 200

    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')

        args = parser.parse_args()
        new_favorite = {
            'user_id': args['user_id'],
            'product_id': args['product_id']
        }

        self.db.add_favorite(new_favorite)
        return {'message': 'Product added to favorites', 'favorite': new_favorite}, 201

    def delete(self):
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')

        args = parser.parse_args()
        user_id = args['user_id']
        product_id = args['product_id']

        self.db.remove_favorite(user_id, product_id)

        return {'message': 'Product removed from favorites'}, 200
