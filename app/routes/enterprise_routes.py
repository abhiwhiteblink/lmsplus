from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash, current_app, g
from app.middleware.auth_middleware import login_required, roles_required

bp = Blueprint('enterprises', __name__)


# --- UI Routes ---

@bp.route('/enterprises')
@login_required
@roles_required('admin')
def list_enterprises():
    enterprises = current_app.enterprise_service.list_all()
    return render_template('enterprises/list.html', enterprises=enterprises)


@bp.route('/enterprises/new', methods=['GET'])
@login_required
@roles_required('admin')
def new_enterprise():
    return render_template('enterprises/form.html', enterprise=None)


@bp.route('/enterprises', methods=['POST'])
@login_required
@roles_required('admin')
def create_enterprise():
    data = {
        'name': request.form.get('name', '').strip(),
        'contact_email': request.form.get('contact_email', '').strip(),
        'contact_phone': request.form.get('contact_phone', '').strip(),
        'address': request.form.get('address', '').strip(),
        'plan': request.form.get('plan', 'basic'),
        'plan_details': {
            'max_employees': int(request.form.get('max_employees', 50)),
            'max_sessions_per_month': int(request.form.get('max_sessions_per_month', 20)),
            'start_date': request.form.get('start_date', ''),
            'end_date': request.form.get('end_date', ''),
        },
    }
    record, errors = current_app.enterprise_service.create(data)
    if errors:
        flash(' '.join(errors), 'danger')
        return render_template('enterprises/form.html', enterprise=data), 400
    flash('Enterprise created successfully.', 'success')
    return redirect(url_for('enterprises.view_enterprise', enterprise_id=record['id']))


@bp.route('/enterprises/<enterprise_id>')
@login_required
@roles_required('admin', 'enterprise_manager')
def view_enterprise(enterprise_id):
    enterprise = current_app.enterprise_service.get_by_id(enterprise_id)
    if not enterprise:
        flash('Enterprise not found.', 'danger')
        return redirect(url_for('enterprises.list_enterprises'))
    if g.current_user['role'] == 'enterprise_manager' and g.current_user.get('enterprise_id') != enterprise_id:
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard.index'))
    employees = current_app.employee_service.list_by_enterprise(enterprise_id)
    sessions = current_app.session_service.list_by_enterprise(enterprise_id)
    return render_template('enterprises/detail.html', enterprise=enterprise, employees=employees, sessions=sessions)


@bp.route('/enterprises/<enterprise_id>/edit', methods=['GET'])
@login_required
@roles_required('admin')
def edit_enterprise(enterprise_id):
    enterprise = current_app.enterprise_service.get_by_id(enterprise_id)
    if not enterprise:
        flash('Enterprise not found.', 'danger')
        return redirect(url_for('enterprises.list_enterprises'))
    return render_template('enterprises/form.html', enterprise=enterprise)


@bp.route('/enterprises/<enterprise_id>/edit', methods=['POST'])
@login_required
@roles_required('admin')
def update_enterprise(enterprise_id):
    data = {
        'name': request.form.get('name', '').strip(),
        'contact_email': request.form.get('contact_email', '').strip(),
        'contact_phone': request.form.get('contact_phone', '').strip(),
        'address': request.form.get('address', '').strip(),
        'plan': request.form.get('plan', 'basic'),
        'plan_details': {
            'max_employees': int(request.form.get('max_employees', 50)),
            'max_sessions_per_month': int(request.form.get('max_sessions_per_month', 20)),
            'start_date': request.form.get('start_date', ''),
            'end_date': request.form.get('end_date', ''),
        },
    }
    record, errors = current_app.enterprise_service.update(enterprise_id, data)
    if errors:
        flash(' '.join(errors), 'danger')
        return render_template('enterprises/form.html', enterprise=data), 400
    flash('Enterprise updated successfully.', 'success')
    return redirect(url_for('enterprises.view_enterprise', enterprise_id=enterprise_id))


@bp.route('/enterprises/<enterprise_id>/delete', methods=['POST'])
@login_required
@roles_required('admin')
def delete_enterprise(enterprise_id):
    current_app.enterprise_service.delete(enterprise_id)
    flash('Enterprise deleted.', 'success')
    return redirect(url_for('enterprises.list_enterprises'))


# --- API Routes ---

@bp.route('/api/enterprises', methods=['GET'])
@login_required
@roles_required('admin')
def api_list_enterprises():
    return jsonify(current_app.enterprise_service.list_all())


@bp.route('/api/enterprises', methods=['POST'])
@login_required
@roles_required('admin')
def api_create_enterprise():
    data = request.get_json() or {}
    record, errors = current_app.enterprise_service.create(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record), 201


@bp.route('/api/enterprises/<enterprise_id>', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_get_enterprise(enterprise_id):
    if g.current_user['role'] == 'enterprise_manager' and g.current_user.get('enterprise_id') != enterprise_id:
        return jsonify({'error': 'Forbidden'}), 403
    record = current_app.enterprise_service.get_by_id(enterprise_id)
    if not record:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(record)


@bp.route('/api/enterprises/<enterprise_id>', methods=['PUT'])
@login_required
@roles_required('admin')
def api_update_enterprise(enterprise_id):
    data = request.get_json() or {}
    record, errors = current_app.enterprise_service.update(enterprise_id, data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record)


@bp.route('/api/enterprises/<enterprise_id>', methods=['DELETE'])
@login_required
@roles_required('admin')
def api_delete_enterprise(enterprise_id):
    deleted = current_app.enterprise_service.delete(enterprise_id)
    if not deleted:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'message': 'Deleted'}), 200
