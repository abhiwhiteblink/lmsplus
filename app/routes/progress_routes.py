from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash, current_app, g
from app.middleware.auth_middleware import login_required, roles_required

bp = Blueprint('progress', __name__)


# --- UI Routes ---

@bp.route('/progress/session/<session_id>', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def track_session(session_id):
    session = current_app.session_service.get_by_id(session_id)
    if not session:
        flash('Session not found.', 'danger')
        return redirect(url_for('sessions.list_sessions'))
    employees = []
    for eid in session.get('assigned_employee_ids', []):
        emp = current_app.employee_service.get_by_id(eid)
        if emp:
            employees.append(emp)
    existing_progress = current_app.progress_service.list_by_session(session_id)
    progress_map = {p['employee_id']: p for p in existing_progress}
    return render_template('progress/track.html', session=session, employees=employees, progress_map=progress_map)


@bp.route('/progress/session/<session_id>', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def save_session_progress(session_id):
    session = current_app.session_service.get_by_id(session_id)
    if not session:
        flash('Session not found.', 'danger')
        return redirect(url_for('sessions.list_sessions'))

    for eid in session.get('assigned_employee_ids', []):
        attendance = request.form.get(f'attendance_{eid}', 'absent')
        score_str = request.form.get(f'score_{eid}', '')
        score = int(score_str) if score_str else None
        max_score_str = request.form.get(f'max_score_{eid}', '100')
        max_score = int(max_score_str) if max_score_str else 100
        feedback = request.form.get(f'feedback_{eid}', '').strip()
        notes = request.form.get(f'notes_{eid}', '').strip()
        completion_status = request.form.get(f'completion_status_{eid}', 'not_started')

        skill_ratings = {}
        skill_keys = request.form.getlist(f'skill_name_{eid}')
        skill_vals = request.form.getlist(f'skill_rating_{eid}')
        for name, val in zip(skill_keys, skill_vals):
            if name.strip() and val.strip():
                skill_ratings[name.strip()] = int(val)

        data = {
            'session_id': session_id,
            'employee_id': eid,
            'enterprise_id': session.get('enterprise_id'),
            'attendance': attendance,
            'score': score,
            'max_score': max_score,
            'completion_status': completion_status,
            'feedback': feedback,
            'notes': notes,
            'skill_ratings': skill_ratings,
        }
        current_app.progress_service.upsert(session_id, eid, data)

    flash('Progress saved successfully.', 'success')
    return redirect(url_for('progress.track_session', session_id=session_id))


@bp.route('/progress/employee/<employee_id>')
@login_required
def employee_report(employee_id):
    employee = current_app.employee_service.get_by_id(employee_id)
    if not employee:
        flash('Employee not found.', 'danger')
        return redirect(url_for('employees.list_employees'))
    if g.current_user['role'] == 'employee':
        user = current_app.auth_service.get_user_by_id(g.current_user['sub'])
        if not user or user.get('employee_id') != employee_id:
            flash('Access denied.', 'danger')
            return redirect(url_for('dashboard.index'))
    progress_records = current_app.progress_service.list_by_employee(employee_id)
    sessions_map = {}
    for p in progress_records:
        sid = p['session_id']
        if sid not in sessions_map:
            sessions_map[sid] = current_app.session_service.get_by_id(sid)
    skill_progression = current_app.progress_service.get_skill_progression(employee_id)
    return render_template('progress/employee_report.html', employee=employee,
                           progress_records=progress_records, sessions_map=sessions_map,
                           skill_progression=skill_progression)


@bp.route('/progress/session/<session_id>/report')
@login_required
@roles_required('admin', 'enterprise_manager')
def session_report(session_id):
    session = current_app.session_service.get_by_id(session_id)
    if not session:
        flash('Session not found.', 'danger')
        return redirect(url_for('sessions.list_sessions'))
    progress_records = current_app.progress_service.list_by_session(session_id)
    employees_map = {}
    for p in progress_records:
        eid = p['employee_id']
        if eid not in employees_map:
            employees_map[eid] = current_app.employee_service.get_by_id(eid)
    return render_template('progress/session_report.html', session=session,
                           progress_records=progress_records, employees_map=employees_map)


# --- API Routes ---

@bp.route('/api/progress', methods=['GET'])
@login_required
def api_list_progress():
    employee_id = request.args.get('employee_id')
    session_id = request.args.get('session_id')
    if employee_id:
        return jsonify(current_app.progress_service.list_by_employee(employee_id))
    if session_id:
        return jsonify(current_app.progress_service.list_by_session(session_id))
    return jsonify(current_app.progress_service.list_all())


@bp.route('/api/progress', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_create_progress():
    data = request.get_json() or {}
    record, errors = current_app.progress_service.create(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record), 201


@bp.route('/api/progress/<progress_id>', methods=['PUT'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_update_progress(progress_id):
    data = request.get_json() or {}
    record, errors = current_app.progress_service.update(progress_id, data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record)


@bp.route('/api/progress/employee/<employee_id>/skills')
@login_required
def api_skill_progression(employee_id):
    return jsonify(current_app.progress_service.get_skill_progression(employee_id))
