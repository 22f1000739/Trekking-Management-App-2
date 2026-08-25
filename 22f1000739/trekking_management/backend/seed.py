"""
Run this once before starting the server for the first time:

    python seed.py

It creates the SQLite database file with all tables (User, Trek,
Booking) and inserts the one Admin account, since the spec says
admin registration is not allowed and the admin must pre-exist.
"""

from app import app
from extensions import db
from models import User

ADMIN_EMAIL = "admin@trek.com"
ADMIN_PASSWORD = "admin123"


def seed():
    with app.app_context():
        db.create_all()

        existing_admin = User.query.filter_by(role="admin").first()
        if existing_admin:
            print(f"Admin already exists: {existing_admin.email}")
            return

        admin = User(
            name="Admin",
            email=ADMIN_EMAIL,
            role="admin",
            status="active",
        )
        admin.set_password(ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()

        print("Database created successfully.")
        print("Admin account created:")
        print(f"   email:    {ADMIN_EMAIL}")
        print(f"   password: {ADMIN_PASSWORD}")


if __name__ == "__main__":
    seed()
