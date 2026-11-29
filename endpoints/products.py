from flask import request
from flask_restful import Resource, reqparse

from utils.auth_decorators import token_required
from utils.database_connection import DatabaseConnection


class ProductsResource(Resource):
    # Decorator: todos los métodos (GET y también POST, que antes estaba
    # desprotegido) exigen un token válido.
    method_decorators = [token_required]

    def __init__(self):
        self.db = DatabaseConnection.get_instance()
        self.products = self.db.get_products()

    def get(self, product_id=None):
        category_filter = request.args.get('category')

        if category_filter:
            filtered_products = [p for p in self.products if p['category'].lower() == category_filter.lower()]
            return filtered_products

        if product_id is not None:
            product = next((p for p in self.products if p['id'] == product_id), None)
            if product is not None:
                return product
            else:
                return {'message': 'Product not found'}, 404

        return self.products

    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')

        args = parser.parse_args()
        new_product = {
            'id': len(self.products) + 1,
            'name': args['name'],
            'category': args['category'],
            'price': args['price']
        }

        self.db.add_product(new_product)
        return {'mensaje': 'Product added', 'product': new_product}, 201
