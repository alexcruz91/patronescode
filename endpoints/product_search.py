from flask import request
from flask_restful import Resource
from utils.auth_decorators import token_required
from repositories.product_repository import ProductRepository
from services.product_search_service import ProductSearchService

class ProductSearchResource(Resource):
    method_decorators = [token_required]

    def get(self):
        args = request.args
        try:
            result = ProductSearchService(ProductRepository()).search(
                name=args.get('name'), category=args.get('category'),
                min_price=float(args['min_price']) if 'min_price' in args else None,
                max_price=float(args['max_price']) if 'max_price' in args else None,
                sort=args.get('sort', 'name_asc'), page=int(args.get('page', '1')),
                page_size=int(args.get('page_size', '10')))
        except ValueError as exc:
            return {'message': str(exc)}, 400
        return result, 200
