from repositories.base_repository import BaseRepository


class FavoriteRepository(BaseRepository):
    collection_name = "favorites"
    has_id = False  # un favorito se identifica por (user_id, product_id)

    @staticmethod
    def _matches(user_id, product_id):
        return lambda f: f.get("user_id") == user_id and f.get("product_id") == product_id

    def find_by_user(self, user_id):
        return self.find_by(lambda f: f.get("user_id") == user_id)

    def exists_pair(self, user_id, product_id):
        return self.exists(self._matches(user_id, product_id))

    def create(self, user_id, product_id):
        return self.add({"user_id": user_id, "product_id": product_id})

    def delete_pair(self, user_id, product_id):
        return self.delete_where(self._matches(user_id, product_id))
