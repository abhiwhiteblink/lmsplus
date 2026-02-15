from functools import wraps
from flask import request, redirect, url_for, jsonify, g, current_app


def login_required(f):
    """Verify JWT token is present and valid. Sets g.current_user."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
        if not token:
            token = request.cookies.get('access_token')

        if not token:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            return redirect(url_for('auth.login'))

        payload = current_app.auth_service.decode_token(token)
        if not payload:
            if request.path.startswith('/api/'):
                return jsonify({'error': 'Invalid or expired token'}), 401
            return redirect(url_for('auth.login'))

        g.current_user = payload
        return f(*args, **kwargs)
    return decorated


def roles_required(*allowed_roles):
    """Check that the authenticated user has one of the allowed roles."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if g.current_user['role'] not in allowed_roles:
                if request.path.startswith('/api/'):
                    return jsonify({'error': 'Forbidden'}), 403
                return redirect(url_for('dashboard.index'))
            return f(*args, **kwargs)
        return decorated
    return decorator
