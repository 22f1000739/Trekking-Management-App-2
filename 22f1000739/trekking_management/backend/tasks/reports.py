from datetime import date
from collections import Counter

from celery_app import celery
from models import Trek, Booking
from config import Config
from tasks.mailer import send_email


@celery.task(name="tasks.reports.send_monthly_report")
def send_monthly_report():
    """
    Spec: "Scheduled Job - Monthly Activity Report: devise a monthly
    report for the Admin, created using HTML and sent via mail.
    Includes: number of treks conducted, number of users participated,
    popular treks. Generated on the first day of every month."
    """
    treks_conducted = Trek.query.filter_by(status="Completed").count()

    completed_bookings = Booking.query.filter_by(status="Completed").all()
    users_participated = len({b.user_id for b in completed_bookings})

    # "Popular treks" = the treks with the most bookings overall
    all_bookings = Booking.query.all()
    booking_counts = Counter(b.trek_id for b in all_bookings)
    top_trek_ids = [trek_id for trek_id, _ in booking_counts.most_common(5)]
    popular_treks = (
        Trek.query.filter(Trek.id.in_(top_trek_ids)).all() if top_trek_ids else []
    )

    rows = "".join(
        f"<tr><td>{t.name}</td><td>{t.location}</td><td>{booking_counts[t.id]}</td></tr>"
        for t in popular_treks
    )
    if not rows:
        rows = '<tr><td colspan="3">No bookings yet</td></tr>'

    body = f"""
    <h2>Monthly Trekking Activity Report - {date.today().strftime('%B %Y')}</h2>
    <p><b>Treks conducted:</b> {treks_conducted}</p>
    <p><b>Users participated:</b> {users_participated}</p>
    <h3>Popular Treks</h3>
    <table border="1" cellpadding="6" cellspacing="0">
        <tr><th>Trek Name</th><th>Location</th><th>Bookings</th></tr>
        {rows}
    </table>
    """

    send_email(
        Config.ADMIN_EMAIL,
        f"Monthly Trekking Report - {date.today().strftime('%B %Y')}",
        body,
    )
    print("Monthly report sent to admin.")
    return {"treks_conducted": treks_conducted, "users_participated": users_participated}
