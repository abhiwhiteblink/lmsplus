from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash, current_app, g
from app.middleware.auth_middleware import login_required, roles_required

bp = Blueprint('sessions', __name__)


# --- UI Routes ---

@bp.route('/sessions')
@login_required
def list_sessions():
    role = g.current_user['role']
    if role == 'enterprise_manager':
        eid = g.current_user.get('enterprise_id')
        sessions = current_app.session_service.list_by_enterprise(eid)
    elif role == 'employee':
        user = current_app.auth_service.get_user_by_id(g.current_user['sub'])
        employee_id = user.get('employee_id') if user else None
        sessions = current_app.session_service.list_by_employee(employee_id) if employee_id else []
    else:
        enterprise_id = request.args.get('enterprise_id')
        if enterprise_id:
            sessions = current_app.session_service.list_by_enterprise(enterprise_id)
        else:
            sessions = current_app.session_service.list_all()
    enterprises = current_app.enterprise_service.list_all()
    return render_template('sessions/list.html', sessions=sessions, enterprises=enterprises)


@bp.route('/sessions/new', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def new_session():
    enterprises = current_app.enterprise_service.list_all()
    return render_template('sessions/form.html', session=None, enterprises=enterprises)


@bp.route('/sessions', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def create_session():
    if g.current_user['role'] == 'enterprise_manager':
        enterprise_id = g.current_user.get('enterprise_id')
    else:
        enterprise_id = request.form.get('enterprise_id')

    tags_raw = request.form.get('topic_tags', '')
    topic_tags = [t.strip() for t in tags_raw.split(',') if t.strip()]

    data = {
        'enterprise_id': enterprise_id,
        'title': request.form.get('title', '').strip(),
        'description': request.form.get('description', '').strip(),
        'topic_tags': topic_tags,
        'scheduled_date': request.form.get('scheduled_date', ''),
        'scheduled_time': request.form.get('scheduled_time', ''),
        'duration_minutes': int(request.form.get('duration_minutes', 90)),
        'location': request.form.get('location', '').strip(),
        'materials_url': request.form.get('materials_url', '').strip(),
        'max_participants': int(request.form.get('max_participants', 15)),
    }
    record, errors = current_app.session_service.create(data)
    if errors:
        flash(' '.join(errors), 'danger')
        enterprises = current_app.enterprise_service.list_all()
        return render_template('sessions/form.html', session=data, enterprises=enterprises), 400
    flash('Session created successfully.', 'success')
    return redirect(url_for('sessions.view_session', session_id=record['id']))


@bp.route('/sessions/<session_id>')
@login_required
def view_session(session_id):
    session = current_app.session_service.get_by_id(session_id)
    if not session:
        flash('Session not found.', 'danger')
        return redirect(url_for('sessions.list_sessions'))
    employees = []
    for eid in session.get('assigned_employee_ids', []):
        emp = current_app.employee_service.get_by_id(eid)
        if emp:
            employees.append(emp)
    progress_records = current_app.progress_service.list_by_session(session_id)
    enterprise = current_app.enterprise_service.get_by_id(session.get('enterprise_id'))
    return render_template('sessions/detail.html', session=session, employees=employees,
                           progress_records=progress_records, enterprise=enterprise)


@bp.route('/sessions/<session_id>/edit', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def edit_session(session_id):
    session = current_app.session_service.get_by_id(session_id)
    if not session:
        flash('Session not found.', 'danger')
        return redirect(url_for('sessions.list_sessions'))
    enterprises = current_app.enterprise_service.list_all()
    return render_template('sessions/form.html', session=session, enterprises=enterprises)


@bp.route('/sessions/<session_id>/edit', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def update_session(session_id):
    tags_raw = request.form.get('topic_tags', '')
    topic_tags = [t.strip() for t in tags_raw.split(',') if t.strip()]

    data = {
        'title': request.form.get('title', '').strip(),
        'description': request.form.get('description', '').strip(),
        'topic_tags': topic_tags,
        'scheduled_date': request.form.get('scheduled_date', ''),
        'scheduled_time': request.form.get('scheduled_time', ''),
        'duration_minutes': int(request.form.get('duration_minutes', 90)),
        'location': request.form.get('location', '').strip(),
        'materials_url': request.form.get('materials_url', '').strip(),
        'status': request.form.get('status', 'scheduled'),
        'max_participants': int(request.form.get('max_participants', 15)),
    }
    record, errors = current_app.session_service.update(session_id, data)
    if errors:
        flash(' '.join(errors), 'danger')
        enterprises = current_app.enterprise_service.list_all()
        return render_template('sessions/form.html', session=data, enterprises=enterprises), 400
    flash('Session updated successfully.', 'success')
    return redirect(url_for('sessions.view_session', session_id=session_id))


@bp.route('/sessions/<session_id>/delete', methods=['POST'])
@login_required
@roles_required('admin')
def delete_session(session_id):
    current_app.session_service.delete(session_id)
    flash('Session deleted.', 'success')
    return redirect(url_for('sessions.list_sessions'))


@bp.route('/sessions/<session_id>/assign', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def assign_employees_page(session_id):
    session = current_app.session_service.get_by_id(session_id)
    if not session:
        flash('Session not found.', 'danger')
        return redirect(url_for('sessions.list_sessions'))
    employees = current_app.employee_service.list_by_enterprise(session['enterprise_id'])
    return render_template('sessions/assign.html', session=session, employees=employees)


@bp.route('/sessions/<session_id>/assign', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def assign_employees(session_id):
    employee_ids = request.form.getlist('employee_ids')
    record, errors = current_app.session_service.assign_employees(session_id, employee_ids)
    if errors:
        flash(' '.join(errors), 'danger')
    else:
        flash('Employees assigned successfully.', 'success')
    return redirect(url_for('sessions.view_session', session_id=session_id))


# --- API Routes ---

@bp.route('/api/sessions', methods=['GET'])
@login_required
def api_list_sessions():
    enterprise_id = request.args.get('enterprise_id')
    if g.current_user['role'] == 'enterprise_manager':
        enterprise_id = g.current_user.get('enterprise_id')
    if enterprise_id:
        return jsonify(current_app.session_service.list_by_enterprise(enterprise_id))
    return jsonify(current_app.session_service.list_all())


@bp.route('/api/sessions', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_create_session():
    data = request.get_json() or {}
    if g.current_user['role'] == 'enterprise_manager':
        data['enterprise_id'] = g.current_user.get('enterprise_id')
    record, errors = current_app.session_service.create(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record), 201


@bp.route('/api/sessions/<session_id>', methods=['GET'])
@login_required
def api_get_session(session_id):
    record = current_app.session_service.get_by_id(session_id)
    if not record:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(record)


@bp.route('/api/sessions/<session_id>', methods=['PUT'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_update_session(session_id):
    data = request.get_json() or {}
    record, errors = current_app.session_service.update(session_id, data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record)


@bp.route('/api/sessions/<session_id>', methods=['DELETE'])
@login_required
@roles_required('admin')
def api_delete_session(session_id):
    deleted = current_app.session_service.delete(session_id)
    if not deleted:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'message': 'Deleted'}), 200


@bp.route('/api/sessions/<session_id>/assign', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_assign_employees(session_id):
    data = request.get_json() or {}
    employee_ids = data.get('employee_ids', [])
    record, errors = current_app.session_service.assign_employees(session_id, employee_ids)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record)
