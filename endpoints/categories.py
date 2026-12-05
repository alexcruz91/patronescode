from flask_restful import Resource, reqparse

from repositories import CategoryRepository
from utils.auth_decorators import token_required

category_parser = reqparse.RequestParser()
category_parser.add_argument('name', type=str, required=True, help='Name of the category')


class CategoriesResource(Resource):
    method_decorators = [token_required]          # Decorator (versión 2)

    def __init__(self, repository=None):
        self.categories = repository or CategoryRepository()   # Repository (versión 3)

    def get(self, category_id=None):
        if category_id is not None:
            category = self.categories.find_by_id(category_id)
            if category is None:
                return {'message': 'Category not found'}, 404
            return category, 200
        return self.categories.list_all(), 200

    def post(self):
        name = (category_parser.parse_args()['name'] or '').strip()
        if not name:
            return {'message': 'Category name is required'}, 400

        # Antes se comparaba un texto contra una lista de diccionarios,
        # por lo que nunca detectaba duplicados.
        if self.categories.exists_by_name(name):
            return {'message': 'Category already exists'}, 409

        new_category = self.categories.create(name)
        return {'message': 'Category added successfully', 'category': new_category}, 201

    def delete(self):
        name = (category_parser.parse_args()['name'] or '').strip()
        if not name:
            return {'message': 'Category name is required'}, 400

        if self.categories.delete_by_name(name) == 0:
            return {'message': 'Category not found'}, 404
        return {'message': 'Category removed successfully'}, 200
