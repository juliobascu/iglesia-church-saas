from flask import Response, request
from functools import wraps
from flask_login import current_user
from .models import RoleEnum


def init_security_headers(app):
    @app.after_request
    def add_security_headers(response: Response):
        csp = (
            "default-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "script-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "font-src 'self' data:;"
        )
        response.headers["Content-Security-Policy"] = csp
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response


def roles_required(*roles: RoleEnum):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                from flask_login import login_required

                return login_required(func)(*args, **kwargs)
            if current_user.role not in roles:
                from flask import abort

                abort(403)
            return func(*args, **kwargs)

        return wrapper

    return decorator

