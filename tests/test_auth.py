import json


def test_login_page(client):
    response = client.get('/auth/login')
    assert response.status_code == 200
    assert b'Sign In' in response.data


def test_login_invalid_credentials(client):
    response = client.post('/auth/login', data={'email': 'bad@test.com', 'password': 'wrong'})
    assert response.status_code == 401


def test_api_login_success(client, app):
    with app.app_context():
        app.auth_service.create_user(
            data={'email': 'user@test.com', 'name': 'Test', 'role': 'admin'},
            password='pass123',
        )
    response = client.post('/api/auth/login',
                           data=json.dumps({'email': 'user@test.com', 'password': 'pass123'}),
                           content_type='application/json')
    assert response.status_code == 200
    data = response.get_json()
    assert 'token' in data
    assert data['user']['email'] == 'user@test.com'
    assert 'password_hash' not in data['user']


def test_api_login_invalid(client):
    response = client.post('/api/auth/login',
                           data=json.dumps({'email': 'bad@test.com', 'password': 'wrong'}),
                           content_type='application/json')
    assert response.status_code == 401


def test_api_me(client, auth_headers):
    response = client.get('/api/auth/me', headers=auth_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data['email'] == 'admin@test.com'


def test_protected_route_no_token(client):
    response = client.get('/api/auth/me')
    assert response.status_code == 401


def test_dashboard_redirect_without_auth(client):
    response = client.get('/')
    assert response.status_code == 302
    assert '/auth/login' in response.headers['Location']
