import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "campus-dev-secret")
    JWT_SECRET = os.environ.get("JWT_SECRET", "campus")
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///campus.db")
    UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/tmp/campus-uploads")
    REPORT_DIR = os.environ.get("REPORT_DIR", "/tmp/campus-reports")
    PARTNER_WEBHOOK_HOST = "hooks.partenaire-stages.fr"
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    DEBUG = True
