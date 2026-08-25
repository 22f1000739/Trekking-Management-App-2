from celery import Celery
from celery.schedules import crontab
from flask import Flask

from config import Config
from extensions import db


def make_celery_flask_app():
    """
    A separate, minimal Flask app just so Celery workers have an app
    context to run database queries in. This is intentionally NOT the
    same app object as app.py (which runs the actual API server) -
    Celery runs in its own process, so it can't share app.py's
    in-memory app object anyway. Both point at the same SQLite file
    via the same Config, so they see the same data.
    """
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)
    db.init_app(flask_app)
    return flask_app


flask_app = make_celery_flask_app()

celery = Celery(
    "trekking_management",
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND,
)

celery.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=True,
    # If Redis (the broker) is unreachable, fail fast instead of hanging -
    # without these, a dead broker can block the Flask request thread for
    # a long time before finally raising an error.
    broker_connection_timeout=3,          # give up connecting after 3s
    task_publish_retry=True,
    task_publish_retry_policy={
        "max_retries": 2,
        "interval_start": 0,
        "interval_step": 0.5,
        "interval_max": 1,
    },
)


class ContextTask(celery.Task):
    """Wraps every task so it runs inside the Flask app context -
    without this, db.session / User.query etc. would raise
    'working outside of application context' errors."""
    def __call__(self, *args, **kwargs):
        with flask_app.app_context():
            return self.run(*args, **kwargs)


celery.Task = ContextTask

# ---- Scheduled jobs (used by `celery beat`) ----
celery.conf.beat_schedule = {
    "send-daily-reminders": {
        "task": "tasks.reminders.send_daily_reminders",
        "schedule": crontab(hour=7, minute=0),  # every day at 7:00 AM
    },
    "send-monthly-report": {
        "task": "tasks.reports.send_monthly_report",
        "schedule": crontab(hour=6, minute=0, day_of_month=1),  # 1st of month
    },
}
# Load Celery task modules
import tasks.exports
import tasks.reminders
import tasks.reports
