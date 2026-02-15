from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash, current_app, g
from app.middleware.auth_middleware import login_required, roles_required

bp = Blueprint('employees', __name__)


# --- UI Routes ---

@bp.route('/employees')
@login_required
@roles_required('admin', 'enterprise_manager')
def list_employees():
    if g.current_user['role'] == 'enterprise_manager':
        eid = g.current_user.get('enterprise_id')
        employees = current_app.employee_service.list_by_enterprise(eid)
    else:
        enterprise_id = request.args.get('enterprise_id')
        if enterprise_id:
            employees = current_app.employee_service.list_by_enterprise(enterprise_id)
        else:
            employees = current_app.employee_service.list_all()
    enterprises = current_app.enterprise_service.list_all()
    return render_template('employees/list.html', employees=employees, enterprises=enterprises)


@bp.route('/employees/new', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def new_employee():
    enterprises = current_app.enterprise_service.list_all()
    return render_template('employees/form.html', employee=None, enterprises=enterprises)


@bp.route('/employees', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def create_employee():
    if g.current_user['role'] == 'enterprise_manager':
        enterprise_id = g.current_user.get('enterprise_id')
    else:
        enterprise_id = request.form.get('enterprise_id')

    skills_raw = request.form.get('skills', '')
    skills = [s.strip() for s in skills_raw.split(',') if s.strip()]

    data = {
        'enterprise_id': enterprise_id,
        'first_name': request.form.get('first_name', '').strip(),
        'last_name': request.form.get('last_name', '').strip(),
        'email': request.form.get('email', '').strip(),
        'role_title': request.form.get('role_title', '').strip(),
        'department': request.form.get('department', '').strip(),
        'skills': skills,
    }
    record, errors = current_app.employee_service.create(data)
    if errors:
        flash(' '.join(errors), 'danger')
        enterprises = current_app.enterprise_service.list_all()
        return render_template('employees/form.html', employee=data, enterprises=enterprises), 400
    flash('Employee created successfully.', 'success')
    return redirect(url_for('employees.view_employee', employee_id=record['id']))


@bp.route('/employees/<employee_id>')
@login_required
def view_employee(employee_id):
    employee = current_app.employee_service.get_by_id(employee_id)
    if not employee:
        flash('Employee not found.', 'danger')
        return redirect(url_for('employees.list_employees'))
    if g.current_user['role'] == 'enterprise_manager' and g.current_user.get('enterprise_id') != employee.get('enterprise_id'):
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard.index'))
    if g.current_user['role'] == 'employee':
        user = current_app.auth_service.get_user_by_id(g.current_user['sub'])
        if not user or user.get('employee_id') != employee_id:
            flash('Access denied.', 'danger')
            return redirect(url_for('dashboard.index'))
    progress_records = current_app.progress_service.list_by_employee(employee_id)
    enterprise = current_app.enterprise_service.get_by_id(employee.get('enterprise_id'))
    return render_template('employees/detail.html', employee=employee, enterprise=enterprise, progress_records=progress_records)


@bp.route('/employees/<employee_id>/edit', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def edit_employee(employee_id):
    employee = current_app.employee_service.get_by_id(employee_id)
    if not employee:
        flash('Employee not found.', 'danger')
        return redirect(url_for('employees.list_employees'))
    enterprises = current_app.enterprise_service.list_all()
    return render_template('employees/form.html', employee=employee, enterprises=enterprises)


@bp.route('/employees/<employee_id>/edit', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def update_employee(employee_id):
    skills_raw = request.form.get('skills', '')
    skills = [s.strip() for s in skills_raw.split(',') if s.strip()]

    data = {
        'first_name': request.form.get('first_name', '').strip(),
        'last_name': request.form.get('last_name', '').strip(),
        'email': request.form.get('email', '').strip(),
        'role_title': request.form.get('role_title', '').strip(),
        'department': request.form.get('department', '').strip(),
        'skills': skills,
    }
    record, errors = current_app.employee_service.update(employee_id, data)
    if errors:
        flash(' '.join(errors), 'danger')
        enterprises = current_app.enterprise_service.list_all()
        return render_template('employees/form.html', employee=data, enterprises=enterprises), 400
    flash('Employee updated successfully.', 'success')
    return redirect(url_for('employees.view_employee', employee_id=employee_id))


@bp.route('/employees/<employee_id>/delete', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def delete_employee(employee_id):
    current_app.employee_service.delete(employee_id)
    flash('Employee deleted.', 'success')
    return redirect(url_for('employees.list_employees'))


# --- API Routes ---

@bp.route('/api/employees', methods=['GET'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_list_employees():
    enterprise_id = request.args.get('enterprise_id')
    if g.current_user['role'] == 'enterprise_manager':
        enterprise_id = g.current_user.get('enterprise_id')
    if enterprise_id:
        return jsonify(current_app.employee_service.list_by_enterprise(enterprise_id))
    return jsonify(current_app.employee_service.list_all())


@bp.route('/api/employees', methods=['POST'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_create_employee():
    data = request.get_json() or {}
    if g.current_user['role'] == 'enterprise_manager':
        data['enterprise_id'] = g.current_user.get('enterprise_id')
    record, errors = current_app.employee_service.create(data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record), 201


@bp.route('/api/employees/<employee_id>', methods=['GET'])
@login_required
def api_get_employee(employee_id):
    record = current_app.employee_service.get_by_id(employee_id)
    if not record:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(record)


@bp.route('/api/employees/<employee_id>', methods=['PUT'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_update_employee(employee_id):
    data = request.get_json() or {}
    record, errors = current_app.employee_service.update(employee_id, data)
    if errors:
        return jsonify({'errors': errors}), 400
    return jsonify(record)


@bp.route('/api/employees/<employee_id>', methods=['DELETE'])
@login_required
@roles_required('admin', 'enterprise_manager')
def api_delete_employee(employee_id):
    deleted = current_app.employee_service.delete(employee_id)
    if not deleted:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'message': 'Deleted'}), 200
