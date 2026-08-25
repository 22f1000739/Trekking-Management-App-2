import os

# Base folder of the backend, used to build the SQLite path
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Flask
    SECRET_KEY = "trek-secret-key-change-this"

    # Database - SQLite file will be created inside backend/
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "trekking.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT
    JWT_SECRET_KEY = "trek-jwt-secret-change-this"
    JWT_ACCESS_TOKEN_EXPIRES = 60 * 60 * 8  # 8 hours, in seconds

    # Redis (used for caching)
    REDIS_HOST = "localhost"
    REDIS_PORT = 6379
    REDIS_DB = 0

    # Celery (uses Redis as broker and result backend)
    CELERY_BROKER_URL = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND = "redis://localhost:6379/1"

    # Mail settings - fill these in with a real Gmail app password to send
    # real emails. If left blank, emails are just printed to the console
    # so the project still works for a local demo.
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = ""
    MAIL_PASSWORD = ""
    ADMIN_EMAIL = "admin@trek.com"

    # Where user-triggered CSV exports are saved on disk
    EXPORT_DIR = os.path.join(BASE_DIR, "exports")
