from datetime import datetime, timezone
from app.models.enterprise import Enterprise


class EnterpriseService:
    COLLECTION = 'enterprises'

    def __init__(self, store):
        self.store = store

    def list_all(self) -> list[dict]:
        return self.store.read_all(self.COLLECTION)

    def get_by_id(self, enterprise_id: str) -> dict | None:
        return self.store.find_by_id(self.COLLECTION, enterprise_id)

    def create(self, data: dict) -> tuple[dict | None, list[str]]:
        errors = Enterprise.validate(data)
        if errors:
            return None, errors
        record = Enterprise.create(**data)
        self.store.insert(self.COLLECTION, record)
        return record, []

    def update(self, enterprise_id: str, data: dict) -> tuple[dict | None, list[str]]:
        existing = self.get_by_id(enterprise_id)
        if not existing:
            return None, ['Enterprise not found']
        data['updated_at'] = datetime.now(timezone.utc).isoformat()
        updated = self.store.update(self.COLLECTION, enterprise_id, data)
        return updated, []

    def delete(self, enterprise_id: str) -> bool:
        return self.store.delete(self.COLLECTION, enterprise_id)
