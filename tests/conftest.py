import os
import pytest
from app import create_app
from config import Config


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = 'test-secret-key'


@pytest.fixture
def app(tmp_path):
    """Create a Flask app with a temporary data directory."""
    config = TestConfig()
    config.DATA_DIR = str(tmp_path / 'data')
    os.makedirs(config.DATA_DIR, exist_ok=True)
    app = create_app(config)
    return app


@pytest.fixture
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture
def admin_token(app):
    """Create an admin user and return a valid JWT token."""
    with app.app_context():
        user, errors = app.auth_service.create_user(
            data={'email': 'admin@test.com', 'name': 'Test Admin', 'role': 'admin'},
            password='password123',
        )
        assert not errors
        token = app.auth_service.create_token(user['id'], user['role'])
        return token


@pytest.fixture
def auth_headers(admin_token):
    """Authorization headers with admin JWT token."""
    return {'Authorization': f'Bearer {admin_token}'}
