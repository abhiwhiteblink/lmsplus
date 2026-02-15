from flask import Flask
from config import Config
from app.services.json_store import JsonStore
from app.services.auth_service import AuthService
from app.services.enterprise_service import EnterpriseService
from app.services.employee_service import EmployeeService
from app.services.session_service import SessionService
from app.services.progress_service import ProgressService
from app.services.dashboard_service import DashboardService


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    store = JsonStore(app.config['DATA_DIR'])

    app.auth_service = AuthService(store, app.config['SECRET_KEY'], app.config['JWT_EXPIRY_HOURS'])
    app.enterprise_service = EnterpriseService(store)
    app.employee_service = EmployeeService(store)
    app.session_service = SessionService(store)
    app.progress_service = ProgressService(store)
    app.dashboard_service = DashboardService(store)

    from app.routes import register_blueprints
    register_blueprints(app)

    return app
