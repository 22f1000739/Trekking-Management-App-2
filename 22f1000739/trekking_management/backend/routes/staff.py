from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity

from extensions import db
from models import User, Trek, Booking
from decorators import role_required
from cache import invalidate_trek_cache

staff_bp = Blueprint("staff", __name__)

# Staff move a trek through its operational lifecycle. Pending/Approved
# are treated as admin-level workflow states, so staff can't set those -
# this is a simplifying assumption since the spec doesn't spell out who
# can set which status, and it keeps the permission model easy to explain.
STAFF_ALLOWED_STATUSES = ["Open", "Closed", "Completed"]
BOOKING_STATUSES = ["Booked", "Cancelled", "Completed"]


def current_staff_id():
    return int(get_jwt_identity())


def get_owned_trek(trek_id):
    """
    Returns the trek only if it exists AND is assigned to the
    logged-in staff member. Returns (trek, error_response) so
    callers can early-return on error.
    """
    trek = Trek.query.get(trek_id)
    if not trek:
        return None, (jsonify({"error": "Trek not found"}), 404)
    if trek.staff_id != current_staff_id():
        return None, (jsonify({"error": "You are not assigned to this trek"}), 403)
    return trek, None


# ---------------- Dashboard ----------------

@staff_bp.route("/dashboard", methods=["GET"])
@role_required("staff")
def dashboard():
    """
    Spec: "Staff dashboard should display: assigned treks by admin,
    number of registered user per trek."
    """
    treks = Trek.query.filter_by(staff_id=current_staff_id()).all()

    trek_summaries = []
    for trek in treks:
        registered_count = Booking.query.filter_by(
            trek_id=trek.id, status="Booked"
        ).count()
        trek_summaries.append({
            **trek.to_dict(),
            "registered_count": registered_count,
        })

    return jsonify({
        "assigned_trek_count": len(treks),
        "treks": trek_summaries,
    }), 200


# ---------------- Assigned treks ----------------

@staff_bp.route("/treks", methods=["GET"])
@role_required("staff")
def list_my_treks():
    treks = Trek.query.filter_by(staff_id=current_staff_id()).all()
    return jsonify([t.to_dict() for t in treks]), 200


@staff_bp.route("/treks/<int:trek_id>", methods=["GET"])
@role_required("staff")
def get_my_trek(trek_id):
    trek, error = get_owned_trek(trek_id)
    if error:
        return error
    return jsonify(trek.to_dict()), 200


@staff_bp.route("/treks/<int:trek_id>", methods=["PUT"])
@role_required("staff")
def update_my_trek(trek_id):
    """
    Spec: "Can manage trek details such as: Available slots, Trek
    status (Open/Closed)" plus "mark trek as started/completed."
    Ownership is enforced via get_owned_trek so staff can only touch
    treks admin actually assigned to them.
    """
    trek, error = get_owned_trek(trek_id)
    if error:
        return error

    data = request.get_json() or {}

    if "available_slots" in data:
        slots = data["available_slots"]
        if not isinstance(slots, int) or slots < 0:
            return jsonify({"error": "Available slots must be zero or a positive whole number"}), 400
        trek.available_slots = slots

    if "status" in data:
        if data["status"] not in STAFF_ALLOWED_STATUSES:
            return jsonify({
                "error": f"Status must be one of {STAFF_ALLOWED_STATUSES}"
            }), 400
        trek.status = data["status"]

    db.session.commit()
    invalidate_trek_cache(trek.id)
    return jsonify({"message": "Trek updated", "trek": trek.to_dict()}), 200


# ---------------- Participants ----------------

@staff_bp.route("/treks/<int:trek_id>/participants", methods=["GET"])
@role_required("staff")
def view_participants(trek_id):
    """Spec: "View list of registered users for their treks.\""""
    trek, error = get_owned_trek(trek_id)
    if error:
        return error

    bookings = Booking.query.filter_by(trek_id=trek.id).order_by(
        Booking.booking_date.desc()
    ).all()
    return jsonify([b.to_dict() for b in bookings]), 200


@staff_bp.route("/bookings/<int:booking_id>/status", methods=["PUT"])
@role_required("staff")
def update_booking_status(booking_id):
    """
    Spec: "manage participant list" - lets staff mark a trekker's
    booking as Completed (post-trek) or Cancelled, but only for
    bookings under a trek assigned to them.
    """
    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({"error": "Booking not found"}), 404

    if booking.trek.staff_id != current_staff_id():
        return jsonify({"error": "You are not assigned to this trek"}), 403

    data = request.get_json() or {}
    new_status = data.get("status")
    if new_status not in BOOKING_STATUSES:
        return jsonify({"error": f"Status must be one of {BOOKING_STATUSES}"}), 400

    booking.status = new_status
    db.session.commit()
    return jsonify({"message": "Booking status updated", "booking": booking.to_dict()}), 200
