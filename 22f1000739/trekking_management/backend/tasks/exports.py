import os
import csv
from datetime import datetime

from celery_app import celery
from models import Booking
from config import Config
from tasks.mailer import send_email

os.makedirs(Config.EXPORT_DIR, exist_ok=True)


@celery.task(name="tasks.exports.export_booking_history")
def export_booking_history(user_id, user_email, user_name):
    """
    Spec: "User Triggered Async Job - Export Booking History as CSV.
    CSV should include: User ID, Trek Name, Location, Booking Status,
    Dates. Triggered from user dashboard... should trigger a batch
    job and send an alert once done."
    """
    bookings = Booking.query.filter_by(user_id=user_id).all()

    filename = f"booking_history_user{user_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.csv"
    filepath = os.path.join(Config.EXPORT_DIR, filename)

    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["User ID", "Trek Name", "Location", "Booking Status", "Booking Date"])
        for b in bookings:
            writer.writerow([
                b.user_id,
                b.trek.name if b.trek else "",
                b.trek.location if b.trek else "",
                b.status,
                b.booking_date.strftime("%Y-%m-%d") if b.booking_date else "",
            ])

    # "send an alert once done" - the alert is an email notification
    send_email(
        user_email,
        "Your trekking history export is ready",
        f"<p>Hi {user_name},</p><p>Your booking history CSV export has finished."
        f" You can now download it from your dashboard.</p>",
    )

    print(f"CSV export complete for user {user_id}: {filepath}")
    return {"filename": filename, "row_count": len(bookings)}
