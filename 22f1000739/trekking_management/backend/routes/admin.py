from datetime import datetime
from flask import Blueprint, request, jsonify

from extensions import db
from models import User, Trek, Booking
from decorators import role_required
from cache import invalidate_trek_cache

admin_bp = Blueprint("admin", __name__)

VALID_DIFFICULTIES = ["Easy", "Moderate", "Hard"]
# Full lifecycle per spec. Admin creates a trek directly as "Open"
# since Admin is the superuser - Pending/Approved exist in the schema
# for a fuller workflow but aren't forced on anyone.
VALID_TREK_STATUSES = ["Pending", "Approved", "Open", "Closed", "Completed"]


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


# ---------------- Dashboard ----------------

@admin_bp.route("/dashboard", methods=["GET"])
@role_required("admin")
def dashboard():
    """
    Spec requirement: "Admin dashboard showing: total number of
    treks, total number of users and staffs, total number of
    bookings." The status breakdowns below go a bit further to also
    satisfy "view reports and trekking statistics."
    """
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role="trekker").count()
    total_staff = User.query.filter_by(role="staff").count()
    total_bookings = Booking.query.count()

    return jsonify({
        "total_treks": total_treks,
        "total_users": total_users,
        "total_staff": total_staff,
        "total_bookings": total_bookings,
        "treks_by_status": {
            status: Trek.query.filter_by(status=status).count()
            for status in VALID_TREK_STATUSES
        },
        "bookings_by_status": {
            status: Booking.query.filter_by(status=status).count()
            for status in ["Booked", "Cancelled", "Completed"]
        },
    }), 200


# ---------------- Trek CRUD ----------------

@admin_bp.route("/treks", methods=["POST"])
@role_required("admin")
def create_trek():
    data = request.get_json() or {}

    name = (data.get("name") or "").strip()
    location = (data.get("location") or "").strip()
    difficulty = data.get("difficulty")
    duration_days = data.get("duration_days")
    available_slots = data.get("available_slots")
    start_date = parse_date(data.get("start_date"))
    end_date = parse_date(data.get("end_date"))
    description = (data.get("description") or "").strip()

    if not name or not location:
        return jsonify({"error": "Trek name and location are required"}), 400

    if difficulty not in VALID_DIFFICULTIES:
        return jsonify({"error": f"Difficulty must be one of {VALID_DIFFICULTIES}"}), 400

    if not isinstance(duration_days, int) or duration_days <= 0:
        return jsonify({"error": "Duration (days) must be a positive whole number"}), 400

    if not isinstance(available_slots, int) or available_slots < 0:
        return jsonify({"error": "Available slots must be zero or a positive whole number"}), 400

    if not start_date or not end_date:
        return jsonify({"error": "Start date and end date must be in YYYY-MM-DD format"}), 400

    if end_date < start_date:
        return jsonify({"error": "End date cannot be before start date"}), 400

    trek = Trek(
        name=name,
        location=location,
        difficulty=difficulty,
        duration_days=duration_days,
        available_slots=available_slots,
        start_date=start_date,
        end_date=end_date,
        description=description,
        status="Open",
    )
    db.session.add(trek)
    db.session.commit()
    invalidate_trek_cache()

    return jsonify({"message": "Trek created", "trek": trek.to_dict()}), 201


@admin_bp.route("/treks", methods=["GET"])
@role_required("admin")
def list_treks():
    """Supports ?search= for the 'search treks' requirement."""
    search = request.args.get("search", "").strip()
    query = Trek.query
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(Trek.name.ilike(like), Trek.location.ilike(like)))
    treks = query.order_by(Trek.start_date.desc()).all()
    return jsonify([t.to_dict() for t in treks]), 200


@admin_bp.route("/treks/<int:trek_id>", methods=["GET"])
@role_required("admin")
def get_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404
    return jsonify(trek.to_dict()), 200


@admin_bp.route("/treks/<int:trek_id>", methods=["PUT"])
@role_required("admin")
def update_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json() or {}

    if "name" in data:
        trek.name = data["name"].strip()
    if "location" in data:
        trek.location = data["location"].strip()
    if "difficulty" in data:
        if data["difficulty"] not in VALID_DIFFICULTIES:
            return jsonify({"error": f"Difficulty must be one of {VALID_DIFFICULTIES}"}), 400
        trek.difficulty = data["difficulty"]
    if "duration_days" in data:
        trek.duration_days = data["duration_days"]
    if "available_slots" in data:
        trek.available_slots = data["available_slots"]
    if "start_date" in data:
        d = parse_date(data["start_date"])
        if not d:
            return jsonify({"error": "start_date must be YYYY-MM-DD"}), 400
        trek.start_date = d
    if "end_date" in data:
        d = parse_date(data["end_date"])
        if not d:
            return jsonify({"error": "end_date must be YYYY-MM-DD"}), 400
        trek.end_date = d
    if "description" in data:
        trek.description = data["description"]
    if "status" in data:
        if data["status"] not in VALID_TREK_STATUSES:
            return jsonify({"error": f"Status must be one of {VALID_TREK_STATUSES}"}), 400
        trek.status = data["status"]

    if trek.end_date < trek.start_date:
        return jsonify({"error": "End date cannot be before start date"}), 400

    db.session.commit()
    invalidate_trek_cache(trek.id)
    return jsonify({"message": "Trek updated", "trek": trek.to_dict()}), 200


@admin_bp.route("/treks/<int:trek_id>", methods=["DELETE"])
@role_required("admin")
def delete_trek(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    # Don't allow deleting a trek that already has bookings tied to it -
    # that would orphan booking history, which the spec requires we keep.
    if Booking.query.filter_by(trek_id=trek.id).count() > 0:
        return jsonify({
            "error": "This trek has existing bookings and cannot be deleted. Close it instead."
        }), 400

    db.session.delete(trek)
    db.session.commit()
    invalidate_trek_cache(trek_id)
    return jsonify({"message": "Trek deleted"}), 200


@admin_bp.route("/treks/<int:trek_id>/assign-staff", methods=["PUT"])
@role_required("admin")
def assign_staff(trek_id):
    trek = Trek.query.get(trek_id)
    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json() or {}
    staff = User.query.filter_by(id=data.get("staff_id"), role="staff").first()
    if not staff:
        return jsonify({"error": "Staff member not found"}), 404

    trek.staff_id = staff.id
    db.session.commit()
    invalidate_trek_cache(trek.id)
    return jsonify({
        "message": f"{staff.name} assigned to {trek.name}",
        "trek": trek.to_dict(),
    }), 200


# ---------------- Staff management ----------------

@admin_bp.route("/staff", methods=["POST"])
@role_required("admin")
def create_staff():
    """
    Staff cannot self-register. Admin creates the account directly
    with a starting password (shared with the staff member outside
    the app - e.g. verbally or by chat), matching "Trek Staff can log
    in only after being created by Admin."
    """
    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    contact = (data.get("contact") or "").strip()

    if not name or not email or not password:
        return jsonify({"error": "Name, email and password are required"}), 400

    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with this email already exists"}), 409

    staff = User(name=name, email=email, role="staff", contact=contact, status="active")
    staff.set_password(password)
    db.session.add(staff)
    db.session.commit()

    return jsonify({"message": "Staff account created", "staff": staff.to_dict()}), 201


@admin_bp.route("/staff", methods=["GET"])
@role_required("admin")
def list_staff():
    search = request.args.get("search", "").strip()
    query = User.query.filter_by(role="staff")
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(User.name.ilike(like), User.email.ilike(like)))
    return jsonify([s.to_dict() for s in query.all()]), 200


@admin_bp.route("/staff/<int:staff_id>", methods=["PUT"])
@role_required("admin")
def update_staff(staff_id):
    """Added alongside the frontend build - Phase 2 had create+list but
    no edit, and the Manage Staff page needs one."""
    staff = User.query.filter_by(id=staff_id, role="staff").first()
    if not staff:
        return jsonify({"error": "Staff member not found"}), 404

    data = request.get_json() or {}
    if "name" in data:
        name = data["name"].strip()
        if not name:
            return jsonify({"error": "Name cannot be empty"}), 400
        staff.name = name
    if "contact" in data:
        staff.contact = data["contact"].strip()

    db.session.commit()
    return jsonify({"message": "Staff updated", "staff": staff.to_dict()}), 200


# ---------------- Users: view / search / deactivate ----------------

@admin_bp.route("/users", methods=["GET"])
@role_required("admin")
def list_users():
    """?search= and ?role= (trekker/staff/admin) both optional."""
    search = request.args.get("search", "").strip()
    role_filter = request.args.get("role")

    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(User.name.ilike(like), User.email.ilike(like)))

    return jsonify([u.to_dict() for u in query.all()]), 200


@admin_bp.route("/users/<int:user_id>/status", methods=["PUT"])
@role_required("admin")
def update_user_status(user_id):
    """Deactivate or blacklist a user or staff member. Admin accounts are protected."""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    if user.role == "admin":
        return jsonify({"error": "Cannot change status of an admin account"}), 400

    data = request.get_json() or {}
    new_status = data.get("status")
    if new_status not in ["active", "blacklisted"]:
        return jsonify({"error": "Status must be 'active' or 'blacklisted'"}), 400

    user.status = new_status
    db.session.commit()
    return jsonify({
        "message": f"{user.name}'s status updated to {new_status}",
        "user": user.to_dict(),
    }), 200


# ---------------- Bookings: admin can view all ----------------

@admin_bp.route("/bookings", methods=["GET"])
@role_required("admin")
def list_all_bookings():
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return jsonify([b.to_dict() for b in bookings]), 200
