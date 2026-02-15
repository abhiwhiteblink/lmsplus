from flask import Blueprint, render_template, g, redirect, url_for, current_app
from app.middleware.auth_middleware import login_required

bp = Blueprint('dashboard', __name__)


@bp.route('/')
@login_required
def index():
    role = g.current_user['role']

    if role == 'admin':
        enterprises = current_app.enterprise_service.list_all()
        employees = current_app.employee_service.list_all()
        sessions = current_app.session_service.list_all()
        progress_records = current_app.progress_service.list_all()
        return render_template('dashboard/admin_dashboard.html',
                               enterprises=enterprises,
                               employees=employees,
                               sessions=sessions,
                               progress_records=progress_records)

    elif role == 'enterprise_manager':
        eid = g.current_user.get('enterprise_id')
        enterprise = current_app.enterprise_service.get_by_id(eid) if eid else None
        employees = current_app.employee_service.list_by_enterprise(eid) if eid else []
        sessions = current_app.session_service.list_by_enterprise(eid) if eid else []
        return render_template('dashboard/enterprise_dashboard.html',
                               enterprise=enterprise,
                               employees=employees,
                               sessions=sessions)

    elif role == 'employee':
        user = current_app.auth_service.get_user_by_id(g.current_user['sub'])
        employee_id = user.get('employee_id') if user else None
        employee = current_app.employee_service.get_by_id(employee_id) if employee_id else None
        sessions = current_app.session_service.list_by_employee(employee_id) if employee_id else []
        progress_records = current_app.progress_service.list_by_employee(employee_id) if employee_id else []
        return render_template('dashboard/employee_dashboard.html',
                               employee=employee,
                               sessions=sessions,
                               progress_records=progress_records)

    return redirect(url_for('auth.login'))
