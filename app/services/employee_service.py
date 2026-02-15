from datetime import datetime, timezone
from app.models.employee import Employee


class EmployeeService:
    COLLECTION = 'employees'

    def __init__(self, store):
        self.store = store

    def list_all(self) -> list[dict]:
        return self.store.read_all(self.COLLECTION)

    def list_by_enterprise(self, enterprise_id: str) -> list[dict]:
        return self.store.find_by_field(self.COLLECTION, 'enterprise_id', enterprise_id)

    def get_by_id(self, employee_id: str) -> dict | None:
        return self.store.find_by_id(self.COLLECTION, employee_id)

    def create(self, data: dict) -> tuple[dict | None, list[str]]:
        errors = Employee.validate(data)
        if errors:
            return None, errors
        record = Employee.create(**data)
        self.store.insert(self.COLLECTION, record)
        return record, []

    def update(self, employee_id: str, data: dict) -> tuple[dict | None, list[str]]:
        existing = self.get_by_id(employee_id)
        if not existing:
            return None, ['Employee not found']
        data['updated_at'] = datetime.now(timezone.utc).isoformat()
        updated = self.store.update(self.COLLECTION, employee_id, data)
        return updated, []

    def delete(self, employee_id: str) -> bool:
        return self.store.delete(self.COLLECTION, employee_id)
