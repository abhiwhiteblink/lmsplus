from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash, make_response, current_app, g
from app.middleware.auth_middleware import login_required
from app.models.user import User

bp = Blueprint('auth', __name__)


@bp.route('/auth/login', methods=['GET'])
def login():
    return render_template('auth/login.html')


@bp.route('/auth/login', methods=['POST'])
def login_post():
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')

    user, token = current_app.auth_service.authenticate(email, password)
    if not user:
        flash('Invalid email or password.', 'danger')
        return render_template('auth/login.html'), 401

    response = make_response(redirect(url_for('dashboard.index')))
    response.set_cookie('access_token', token, httponly=True, samesite='Lax', max_age=86400)
    return response


@bp.route('/auth/logout')
def logout():
    response = make_response(redirect(url_for('auth.login')))
    response.delete_cookie('access_token')
    return response


@bp.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    password = data.get('password', '')

    user, token = current_app.auth_service.authenticate(email, password)
    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401

    return jsonify({
        'token': token,
        'user': User.to_response(user),
    })


@bp.route('/api/auth/me')
@login_required
def api_me():
    user = current_app.auth_service.get_user_by_id(g.current_user['sub'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    return jsonify(User.to_response(user))
