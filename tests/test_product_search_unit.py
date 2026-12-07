import pytest
from strategies.product_filters import NameFilter, CategoryFilter, PriceRangeFilter
from services.product_search_service import ProductSearchService

PRODUCTS = [{'id': 1, 'name': 'Shirt', 'category': 'men', 'price': 20},
            {'id': 2, 'name': 'Shoes', 'category': 'men', 'price': 50},
            {'id': 3, 'name': 'Hat', 'category': 'kids', 'price': 10}]
class FakeRepository:
    def list_all(self): return PRODUCTS.copy()

@pytest.fixture
def service(): return ProductSearchService(FakeRepository())

def test_name(): assert NameFilter('SHI').matches(PRODUCTS[0])
def test_category(): assert CategoryFilter(' MEN ').matches(PRODUCTS[0])
def test_price(): assert PriceRangeFilter(20, 20).matches(PRODUCTS[0])
def test_combined(service): assert service.search(category='men', max_price=30)['total'] == 1
def test_sort(service): assert service.search(sort='price_desc')['items'][0]['id'] == 2
def test_page(service): assert service.search(sort='price_asc', page=2, page_size=1)['items'][0]['id'] == 1
def test_empty(service): assert service.search(name='missing')['items'] == []
@pytest.mark.parametrize('args', [{'min_price':-1},{'min_price':float('nan')},{'min_price':30,'max_price':10},{'page':0},{'page_size':101},{'sort':'bad'}])
def test_invalid(service,args):
    with pytest.raises(ValueError): service.search(**args)
