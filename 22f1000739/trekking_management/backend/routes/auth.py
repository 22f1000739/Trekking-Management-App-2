import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt

from extensions import db
from models import User

auth_bp = Blueprint("auth", __name__)

EMAIL_REGEX = r"^[\w\.-]+@[\w\.-]+\.\w+$"


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Public self-registration. Per the spec, ONLY trekkers can
    self-register - admin and staff accounts are created by the
    admin (see routes/admin.py in a later phase). So we always force
    role = "trekker" here, no matter what the client sends.
    """
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    contact = (data.get("contact") or "").strip()

    # ---- validation ----
    if not name or not email or not password:
        return jsonify({"error": "Name, email and password are required"}), 400

    if not re.match(EMAIL_REGEX, email):
        return jsonify({"error": "Please enter a valid email address"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists"}), 409

    # ---- create user ----
    user = User(name=name, email=email, role="trekker", contact=contact, status="active")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registration successful. Please log in."}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Login for all 3 roles (admin, staff, trekker). Returns a JWT
    access token with the user's role embedded as a claim, so the
    frontend and backend both know the role without a second lookup.
    """
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    if user.status == "blacklisted":
        return jsonify({"error": "Your account has been blocked. Contact admin."}), 403

    # identity must be a string for flask-jwt-extended
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role, "name": user.name},
    )

    return jsonify({
        "access_token": access_token,
        "user": user.to_dict(),
    }), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """Returns the currently logged in user's own details."""
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict()), 200
