import uuid
from datetime import datetime, timezone


class Enterprise:
    REQUIRED_FIELDS = ['name', 'contact_email']
    PLAN_TYPES = ['basic', 'standard', 'premium']

    @classmethod
    def create(cls, **kwargs):
        now = datetime.now(timezone.utc).isoformat()
        return {
            'id': str(uuid.uuid4()),
            'name': kwargs.get('name', ''),
            'contact_email': kwargs.get('contact_email', ''),
            'contact_phone': kwargs.get('contact_phone', ''),
            'address': kwargs.get('address', ''),
            'plan': kwargs.get('plan', 'basic'),
            'plan_details': kwargs.get('plan_details', {}),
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
        if data.get('plan') and data['plan'] not in cls.PLAN_TYPES:
            errors.append(f'plan must be one of: {cls.PLAN_TYPES}')
        return errors
