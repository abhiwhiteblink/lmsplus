import uuid
from datetime import datetime, timezone


VALID_ROLES = ('admin', 'enterprise_manager', 'employee')


class User:
    REQUIRED_FIELDS = ['email', 'name', 'role']

    @classmethod
    def create(cls, email, name, password_hash, role='admin', **kwargs):
        now = datetime.now(timezone.utc).isoformat()
        return {
            'id': str(uuid.uuid4()),
            'email': email,
            'password_hash': password_hash,
            'role': role,
            'enterprise_id': kwargs.get('enterprise_id'),
            'employee_id': kwargs.get('employee_id'),
            'name': name,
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
        if data.get('role') and data['role'] not in VALID_ROLES:
            errors.append(f'role must be one of: {VALID_ROLES}')
        return errors

    @classmethod
    def to_response(cls, record):
        if not record:
            return None
        resp = dict(record)
        resp.pop('password_hash', None)
        return resp
