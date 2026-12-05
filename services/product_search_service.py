import math
from strategies.product_filters import NameFilter, CategoryFilter, PriceRangeFilter

class ProductSearchService:
    def __init__(self, repository):
        self.repository = repository

    def search(self, *, name=None, category=None, min_price=None, max_price=None,
               sort='name_asc', page=1, page_size=10):
        for value in (min_price, max_price):
            if value is not None and (not math.isfinite(value) or value < 0):
                raise ValueError('Invalid price')
        if min_price is not None and max_price is not None and min_price > max_price:
            raise ValueError('Invalid price range')
        if not isinstance(page, int) or not isinstance(page_size, int) or page < 1 or not 1 <= page_size <= 100:
            raise ValueError('Invalid pagination')
        orders = {'name_asc': ('name', False), 'name_desc': ('name', True),
                  'price_asc': ('price', False), 'price_desc': ('price', True)}
        if sort not in orders:
            raise ValueError('Invalid sort')
        filters = []
        if name: filters.append(NameFilter(name))
        if category: filters.append(CategoryFilter(category))
        if min_price is not None or max_price is not None:
            filters.append(PriceRangeFilter(min_price, max_price))
        products = [p for p in self.repository.list_all() if all(f.matches(p) for f in filters)]
        field, reverse = orders[sort]
        products.sort(key=lambda p: p[field].casefold() if field == 'name' else p[field], reverse=reverse)
        offset = (page - 1) * page_size
        return {'items': products[offset:offset+page_size], 'total': len(products),
                'page': page, 'page_size': page_size, 'total_pages': math.ceil(len(products)/page_size)}
