from repositories.base_repository import BaseRepository


def _same_name(a, b):
    return a.strip().lower() == b.strip().lower()


class CategoryRepository(BaseRepository):
    collection_name = "categories"

    def find_by_name(self, name):
        return self.find_first(lambda c: _same_name(c.get("name", ""), name))

    def exists_by_name(self, name):
        return self.find_by_name(name) is not None

    def create(self, name):
        return self.add({"name": name.strip()})

    def delete_by_name(self, name):
        return self.delete_where(lambda c: _same_name(c.get("name", ""), name))
