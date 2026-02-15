from datetime import datetime, timezone
from app.models.session import Session


class SessionService:
    COLLECTION = 'sessions'

    def __init__(self, store):
        self.store = store

    def list_all(self) -> list[dict]:
        return self.store.read_all(self.COLLECTION)

    def list_by_enterprise(self, enterprise_id: str) -> list[dict]:
        return self.store.find_by_field(self.COLLECTION, 'enterprise_id', enterprise_id)

    def list_by_employee(self, employee_id: str) -> list[dict]:
        all_sessions = self.store.read_all(self.COLLECTION)
        return [s for s in all_sessions if employee_id in s.get('assigned_employee_ids', [])]

    def get_by_id(self, session_id: str) -> dict | None:
        return self.store.find_by_id(self.COLLECTION, session_id)

    def create(self, data: dict) -> tuple[dict | None, list[str]]:
        errors = Session.validate(data)
        if errors:
            return None, errors
        record = Session.create(**data)
        self.store.insert(self.COLLECTION, record)
        return record, []

    def update(self, session_id: str, data: dict) -> tuple[dict | None, list[str]]:
        existing = self.get_by_id(session_id)
        if not existing:
            return None, ['Session not found']
        data['updated_at'] = datetime.now(timezone.utc).isoformat()
        updated = self.store.update(self.COLLECTION, session_id, data)
        return updated, []

    def delete(self, session_id: str) -> bool:
        return self.store.delete(self.COLLECTION, session_id)

    def assign_employees(self, session_id: str, employee_ids: list[str]) -> tuple[dict | None, list[str]]:
        existing = self.get_by_id(session_id)
        if not existing:
            return None, ['Session not found']
        updates = {
            'assigned_employee_ids': employee_ids,
            'updated_at': datetime.now(timezone.utc).isoformat(),
        }
        updated = self.store.update(self.COLLECTION, session_id, updates)
        return updated, []
