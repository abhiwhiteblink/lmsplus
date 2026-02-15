from datetime import datetime, timezone
from app.models.progress import Progress


class ProgressService:
    COLLECTION = 'progress'

    def __init__(self, store):
        self.store = store

    def list_all(self) -> list[dict]:
        return self.store.read_all(self.COLLECTION)

    def list_by_employee(self, employee_id: str) -> list[dict]:
        return self.store.find_by_field(self.COLLECTION, 'employee_id', employee_id)

    def list_by_session(self, session_id: str) -> list[dict]:
        return self.store.find_by_field(self.COLLECTION, 'session_id', session_id)

    def get_by_id(self, progress_id: str) -> dict | None:
        return self.store.find_by_id(self.COLLECTION, progress_id)

    def create(self, data: dict) -> tuple[dict | None, list[str]]:
        errors = Progress.validate(data)
        if errors:
            return None, errors
        record = Progress.create(**data)
        self.store.insert(self.COLLECTION, record)
        return record, []

    def update(self, progress_id: str, data: dict) -> tuple[dict | None, list[str]]:
        existing = self.get_by_id(progress_id)
        if not existing:
            return None, ['Progress record not found']
        data['updated_at'] = datetime.now(timezone.utc).isoformat()
        updated = self.store.update(self.COLLECTION, progress_id, data)
        return updated, []

    def upsert(self, session_id: str, employee_id: str, data: dict) -> dict:
        """Create or update a progress record for a session/employee pair."""
        all_records = self.store.read_all(self.COLLECTION)
        existing = next(
            (r for r in all_records if r['session_id'] == session_id and r['employee_id'] == employee_id),
            None,
        )
        if existing:
            data['updated_at'] = datetime.now(timezone.utc).isoformat()
            return self.store.update(self.COLLECTION, existing['id'], data)
        else:
            record = Progress.create(**data)
            self.store.insert(self.COLLECTION, record)
            return record

    def get_skill_progression(self, employee_id: str) -> dict:
        """Get skill ratings over time for an employee.
        Returns: { "python": [{"date": "...", "rating": 4}, ...], ... }
        """
        records = self.list_by_employee(employee_id)
        records.sort(key=lambda r: r.get('recorded_at', ''))
        skills: dict[str, list] = {}
        for r in records:
            for skill_name, rating in r.get('skill_ratings', {}).items():
                if skill_name not in skills:
                    skills[skill_name] = []
                skills[skill_name].append({
                    'date': r.get('recorded_at', ''),
                    'session_id': r.get('session_id', ''),
                    'rating': rating,
                })
        return skills

    def delete(self, progress_id: str) -> bool:
        return self.store.delete(self.COLLECTION, progress_id)
