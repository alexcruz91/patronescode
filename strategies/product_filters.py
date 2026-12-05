from abc import ABC, abstractmethod

class FilterStrategy(ABC):
    @abstractmethod
    def matches(self, product):
        pass

class NameFilter(FilterStrategy):
    def __init__(self, name):
        self.name = name.strip().casefold()
    def matches(self, product):
        return self.name in product['name'].casefold()

class CategoryFilter(FilterStrategy):
    def __init__(self, category):
        self.category = category.strip().casefold()
    def matches(self, product):
        return self.category == product['category'].strip().casefold()

class PriceRangeFilter(FilterStrategy):
    def __init__(self, minimum=None, maximum=None):
        self.minimum, self.maximum = minimum, maximum
    def matches(self, product):
        price = product['price']
        return (self.minimum is None or price >= self.minimum) and (self.maximum is None or price <= self.maximum)
