from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt


def role_required(*allowed_roles):
    """
    Use this on any route that should only be accessible to certain
    roles. Example:

        @app.route("/api/admin/treks")
        @role_required("admin")
        def create_trek():
            ...

    It checks the JWT token's "role" claim (we add that claim
    ourselves when the token is created in routes/auth.py).
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            if claims.get("role") not in allowed_roles:
                return jsonify({"error": "You are not allowed to access this"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator
