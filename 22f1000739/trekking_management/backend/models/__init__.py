from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(db.Model):
    """
    Unified user model. The 'role' column decides whether this row is
    an Admin, Trek Staff, or Trekker. This satisfies the spec's
    requirement of "a unified user model to differentiate all types
    of user roles" instead of having 3 separate tables.
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin / staff / trekker
    contact = db.Column(db.String(50))  # used mainly for staff contact details
    status = db.Column(db.String(20), default="active")  # active / blacklisted
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # a staff user can have many treks assigned to them
    treks_assigned = db.relationship(
        "Trek", backref="staff", foreign_keys="Trek.staff_id"
    )
    # a trekker can have many bookings
    bookings = db.relationship(
        "Booking", backref="user", foreign_keys="Booking.user_id"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "contact": self.contact,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(150), nullable=False)
    difficulty = db.Column(db.String(20), nullable=False)  # Easy / Moderate / Hard
    duration_days = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default="Open")  # Pending/Approved/Open/Closed/Completed
    description = db.Column(db.Text)

    # which staff member manages this trek (nullable - admin may not
    # have assigned anyone yet)
    staff_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    bookings = db.relationship(
        "Booking", backref="trek", foreign_keys="Booking.trek_id"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "location": self.location,
            "difficulty": self.difficulty,
            "duration_days": self.duration_days,
            "available_slots": self.available_slots,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "status": self.status,
            "description": self.description,
            "staff_id": self.staff_id,
            "staff_name": self.staff.name if self.staff else None,
        }


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="Booked")  # Booked/Cancelled/Completed
    payment_status = db.Column(db.String(20), default="Pending")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user.name if self.user else None,
            "trek_id": self.trek_id,
            "trek_name": self.trek.name if self.trek else None,
            "booking_date": self.booking_date.isoformat() if self.booking_date else None,
            "status": self.status,
            "payment_status": self.payment_status,
        }
