from flask_restful import Resource, reqparse

from repositories import FavoriteRepository, ProductRepository
from utils.auth_decorators import token_required

favorite_parser = reqparse.RequestParser()
favorite_parser.add_argument('user_id', type=int, required=True, help='User ID')
favorite_parser.add_argument('product_id', type=int, required=True, help='Product ID')


class FavoritesResource(Resource):
    method_decorators = [token_required]          # Decorator (versión 2)

    def __init__(self, favorites=None, products=None):
        self.favorites = favorites or FavoriteRepository()    # Repository (versión 3)
        self.products = products or ProductRepository()

    def get(self):
        return self.favorites.list_all(), 200

    def post(self):
        args = favorite_parser.parse_args()
        user_id, product_id = args['user_id'], args['product_id']

        if self.products.find_by_id(product_id) is None:
            return {'message': 'Product not found'}, 404
        if self.favorites.exists_pair(user_id, product_id):
            return {'message': 'Product already in favorites'}, 409

        favorite = self.favorites.create(user_id, product_id)
        return {'message': 'Product added to favorites', 'favorite': favorite}, 201

    def delete(self):
        args = favorite_parser.parse_args()
        if self.favorites.delete_pair(args['user_id'], args['product_id']) == 0:
            return {'message': 'Favorite not found'}, 404
        return {'message': 'Product removed from favorites'}, 200
