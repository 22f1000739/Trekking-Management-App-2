from datetime import date, timedelta

from celery_app import celery
from models import Trek, Booking
from tasks.mailer import send_email


@celery.task(name="tasks.reminders.send_daily_reminders")
def send_daily_reminders():
    """
    Spec: "Scheduled Job - Daily Reminders: send reminders to users
    on upcoming treks, including trek start date, instructions etc.
    Can be sent via email/SMS/webhook. Runs daily at a chosen time."

    We email every trekker with an active (Booked) booking on a trek
    starting within the next 3 days.
    """
    cutoff = date.today() + timedelta(days=3)

    upcoming_treks = Trek.query.filter(
        Trek.start_date >= date.today(),
        Trek.start_date <= cutoff,
        Trek.status == "Open",
    ).all()

    reminders_sent = 0

    for trek in upcoming_treks:
        bookings = Booking.query.filter_by(trek_id=trek.id, status="Booked").all()
        for booking in bookings:
            user = booking.user
            body = f"""
            <h3>Upcoming Trek Reminder</h3>
            <p>Hi {user.name},</p>
            <p>This is a reminder about your upcoming trek:</p>
            <ul>
                <li><b>Trek:</b> {trek.name}</li>
                <li><b>Location:</b> {trek.location}</li>
                <li><b>Start Date:</b> {trek.start_date}</li>
                <li><b>Duration:</b> {trek.duration_days} day(s)</li>
            </ul>
            <p>Please be prepared and arrive on time. Safe travels!</p>
            """
            send_email(user.email, f"Reminder: {trek.name} is coming up", body)
            reminders_sent += 1

    print(f"Daily reminders task complete. Sent {reminders_sent} reminder(s).")
    return {"reminders_sent": reminders_sent}
