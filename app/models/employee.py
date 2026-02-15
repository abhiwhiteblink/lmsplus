import uuid
from datetime import datetime, timezone


class Employee:
    REQUIRED_FIELDS = ['enterprise_id', 'first_name', 'last_name', 'email']

    @classmethod
    def create(cls, **kwargs):
        now = datetime.now(timezone.utc).isoformat()
        return {
            'id': str(uuid.uuid4()),
            'enterprise_id': kwargs.get('enterprise_id', ''),
            'first_name': kwargs.get('first_name', ''),
            'last_name': kwargs.get('last_name', ''),
            'email': kwargs.get('email', ''),
            'role_title': kwargs.get('role_title', ''),
            'department': kwargs.get('department', ''),
            'skills': kwargs.get('skills', []),
            'is_active': True,
            'created_at': now,
            'updated_at': now,
        }

    @classmethod
    def validate(cls, data):
        errors = []
        for field in cls.REQUIRED_FIELDS:
            if not data.get(field):
                errors.append(f'{field} is required')
        return errors
