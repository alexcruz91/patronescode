from flask import request
from flask_restful import Resource, reqparse

from repositories import ProductRepository
from utils.auth_decorators import token_required

# El parser se define una sola vez (antes se reconstruía en cada petición).
product_parser = reqparse.RequestParser()
product_parser.add_argument('name', type=str, required=True, help='Name of the product')
product_parser.add_argument('category', type=str, required=True, help='Category of the product')
product_parser.add_argument('price', type=float, required=True, help='Price of the product')


class ProductsResource(Resource):
    method_decorators = [token_required]          # Decorator (versión 2)

    def __init__(self, repository=None):
        self.products = repository or ProductRepository()   # Repository (versión 3)

    def get(self, product_id=None):
        if product_id is not None:
            product = self.products.find_by_id(product_id)
            if product is None:
                return {'message': 'Product not found'}, 404
            return product, 200

        category_filter = request.args.get('category')
        if category_filter:
            return self.products.find_by_category(category_filter), 200

        return self.products.list_all(), 200

    def post(self):
        args = product_parser.parse_args()
        name = (args['name'] or '').strip()
        category = (args['category'] or '').strip()

        if not name or not category:
            return {'message': 'Name and category are required'}, 400
        if args['price'] < 0:
            return {'message': 'Price must be greater than or equal to 0'}, 400

        new_product = self.products.create(name, category, args['price'])
        return {'message': 'Product added', 'product': new_product}, 201
