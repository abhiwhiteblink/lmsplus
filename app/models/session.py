import uuid
from datetime import datetime, timezone


VALID_STATUSES = ('scheduled', 'in_progress', 'completed', 'cancelled')


class Session:
    REQUIRED_FIELDS = ['enterprise_id', 'title', 'scheduled_date']

    @classmethod
    def create(cls, **kwargs):
        now = datetime.now(timezone.utc).isoformat()
        return {
            'id': str(uuid.uuid4()),
            'enterprise_id': kwargs.get('enterprise_id', ''),
            'title': kwargs.get('title', ''),
            'description': kwargs.get('description', ''),
            'topic_tags': kwargs.get('topic_tags', []),
            'scheduled_date': kwargs.get('scheduled_date', ''),
            'scheduled_time': kwargs.get('scheduled_time', ''),
            'duration_minutes': kwargs.get('duration_minutes', 90),
            'location': kwargs.get('location', ''),
            'materials_url': kwargs.get('materials_url', ''),
            'status': 'scheduled',
            'assigned_employee_ids': kwargs.get('assigned_employee_ids', []),
            'max_participants': kwargs.get('max_participants', 15),
            'created_at': now,
            'updated_at': now,
        }

    @classmethod
    def validate(cls, data):
        errors = []
        for field in cls.REQUIRED_FIELDS:
            if not data.get(field):
                errors.append(f'{field} is required')
        if data.get('status') and data['status'] not in VALID_STATUSES:
            errors.append(f'status must be one of: {VALID_STATUSES}')
        return errors
