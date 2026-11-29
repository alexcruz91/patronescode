from repositories.base_repository import BaseRepository


class ProductRepository(BaseRepository):
    collection_name = "products"

    def find_by_category(self, category):
        category = category.strip().lower()
        return self.find_by(lambda p: p.get("category", "").lower() == category)

    def create(self, name, category, price):
        return self.add({"name": name, "category": category, "price": price})
