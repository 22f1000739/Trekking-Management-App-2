import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from config import Config


def send_email(to_email, subject, html_body):
    """
    Sends an email via SMTP if MAIL_USERNAME/MAIL_PASSWORD are filled
    in inside config.py. If they're left blank (the default), this
    just prints the email to the console instead - so the daily
    reminder / monthly report / export-alert jobs all still work for
    a local demo without needing a real Gmail account.
    """
    if not Config.MAIL_USERNAME or not Config.MAIL_PASSWORD:
        print("=" * 60)
        print(f"[DEMO MODE - no SMTP configured] Email to: {to_email}")
        print(f"Subject: {subject}")
        print(html_body)
        print("=" * 60)
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = Config.MAIL_USERNAME
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT) as server:
            if Config.MAIL_USE_TLS:
                server.starttls()
            server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
            server.sendmail(Config.MAIL_USERNAME, to_email, msg.as_string())
        return True
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")
        return False
