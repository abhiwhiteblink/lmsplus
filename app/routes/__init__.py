def register_blueprints(app):
    from .auth_routes import bp as auth_bp
    from .dashboard_routes import bp as dashboard_bp
    from .enterprise_routes import bp as enterprise_bp
    from .employee_routes import bp as employee_bp
    from .session_routes import bp as session_bp
    from .progress_routes import bp as progress_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(enterprise_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(session_bp)
    app.register_blueprint(progress_bp)
