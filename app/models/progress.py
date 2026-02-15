import uuid
from datetime import datetime, timezone


VALID_ATTENDANCE = ('present', 'absent', 'late', 'excused')
VALID_COMPLETION = ('not_started', 'in_progress', 'completed')


class Progress:
    REQUIRED_FIELDS = ['session_id', 'employee_id']

    @classmethod
    def create(cls, **kwargs):
        now = datetime.now(timezone.utc).isoformat()
        return {
            'id': str(uuid.uuid4()),
            'session_id': kwargs.get('session_id', ''),
            'employee_id': kwargs.get('employee_id', ''),
            'enterprise_id': kwargs.get('enterprise_id', ''),
            'attendance': kwargs.get('attendance', 'absent'),
            'score': kwargs.get('score'),
            'max_score': kwargs.get('max_score', 100),
            'completion_status': kwargs.get('completion_status', 'not_started'),
            'feedback': kwargs.get('feedback', ''),
            'notes': kwargs.get('notes', ''),
            'skill_ratings': kwargs.get('skill_ratings', {}),
            'recorded_at': now,
            'created_at': now,
            'updated_at': now,
        }

    @classmethod
    def validate(cls, data):
        errors = []
        for field in cls.REQUIRED_FIELDS:
            if not data.get(field):
                errors.append(f'{field} is required')
        if data.get('attendance') and data['attendance'] not in VALID_ATTENDANCE:
            errors.append(f'attendance must be one of: {VALID_ATTENDANCE}')
        if data.get('completion_status') and data['completion_status'] not in VALID_COMPLETION:
            errors.append(f'completion_status must be one of: {VALID_COMPLETION}')
        return errors
