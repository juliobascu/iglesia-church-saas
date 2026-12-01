import os

from flask import Flask, render_template, request, redirect, url_for
from flask_login import current_user
from flask_wtf.csrf import generate_csrf

from .config import Config
from .extensions import db, migrate, login_manager, csrf, limiter
from .security import init_security_headers
from .models import User, Church


def create_app(config_class: type[Config] = Config) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Asegurar carpeta instance
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    # Extensiones
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Seguridad (headers)
    init_security_headers(app)

    # Login loader
    @login_manager.user_loader
    def load_user(user_id: str):
        return User.query.get(int(user_id))

    login_manager.login_view = "auth.login"

    # Blueprints
    from .auth.routes import auth_bp
    from .tenants.routes import tenants_bp
    from .members.routes import members_bp
    from .finance.routes import finance_bp
    from .events.routes import events_bp
    from .ministries.routes import ministries_bp
    from .reports.routes import reports_bp
    from .settings.routes import settings_bp
    from .users.routes import users_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(tenants_bp)
    app.register_blueprint(members_bp)
    app.register_blueprint(finance_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(ministries_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(settings_bp)
    app.register_blueprint(users_bp)

    # Página principal / dashboard
    @app.route("/")
    def index():
        if not current_user.is_authenticated:
            return redirect(url_for("auth.login"))
        # Dashboard simple con algunos KPIs calculados en templates por ahora
        return render_template("dashboard.html")

    # Errores
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        # En producción podrías loguear más detalles
        return render_template("errors/500.html"), 500

    # Context processor para info de iglesia actual y CSRF
    @app.context_processor
    def inject_church():
        church = None
        if current_user.is_authenticated and current_user.church_id:
            church = Church.query.get(current_user.church_id)
        
        # Helper para CSRF token en formularios simples
        def csrf_token():
            return generate_csrf()
        
        return {"current_church": church, "csrf_token": csrf_token}

    # Registrar comandos CLI
    from .cli import register_commands
    register_commands(app)

    return app

