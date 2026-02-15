import bcrypt
import jwt
from datetime import datetime, timedelta, timezone

from app.models.user import User


class AuthService:
    COLLECTION = 'users'

    def __init__(self, store, secret_key, jwt_expiry_hours=24):
        self.store = store
        self.secret_key = secret_key
        self.jwt_expiry_hours = jwt_expiry_hours

    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

    def create_token(self, user_id: str, role: str, enterprise_id: str | None = None) -> str:
        payload = {
            'sub': user_id,
            'role': role,
            'enterprise_id': enterprise_id,
            'iat': datetime.now(timezone.utc),
            'exp': datetime.now(timezone.utc) + timedelta(hours=self.jwt_expiry_hours),
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')

    def decode_token(self, token: str) -> dict | None:
        try:
            return jwt.decode(token, self.secret_key, algorithms=['HS256'])
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
            return None

    def authenticate(self, email: str, password: str) -> tuple[dict | None, str | None]:
        """Authenticate user by email and password.
        Returns (user, token) on success, (None, None) on failure.
        """
        users = self.store.find_by_field(self.COLLECTION, 'email', email)
        if not users:
            return None, None
        user = users[0]
        if not user.get('is_active'):
            return None, None
        if not self.verify_password(password, user['password_hash']):
            return None, None
        token = self.create_token(user['id'], user['role'], user.get('enterprise_id'))
        return user, token

    def get_user_by_id(self, user_id: str) -> dict | None:
        return self.store.find_by_id(self.COLLECTION, user_id)

    def create_user(self, data: dict, password: str) -> tuple[dict | None, list[str]]:
        errors = User.validate(data)
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters')
        existing = self.store.find_by_field(self.COLLECTION, 'email', data.get('email', ''))
        if existing:
            errors.append('Email already registered')
        if errors:
            return None, errors
        password_hash = self.hash_password(password)
        record = User.create(
            email=data['email'],
            name=data['name'],
            password_hash=password_hash,
            role=data.get('role', 'admin'),
            enterprise_id=data.get('enterprise_id'),
            employee_id=data.get('employee_id'),
        )
        self.store.insert(self.COLLECTION, record)
        return record, []

    def list_users(self) -> list[dict]:
        return self.store.read_all(self.COLLECTION)

    def update_user(self, user_id: str, updates: dict) -> dict | None:
        updates['updated_at'] = datetime.now(timezone.utc).isoformat()
        return self.store.update(self.COLLECTION, user_id, updates)

    def delete_user(self, user_id: str) -> bool:
        return self.store.delete(self.COLLECTION, user_id)
