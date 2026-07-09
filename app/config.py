import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'placement_portal.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAX_CONTENT_LENGTH = 4 * 1024 * 1024
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads", "resumes")
    ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}

    WTF_CSRF_ENABLED = True

    SECURITY_PASSWORD_SALT = os.environ.get("SECURITY_PASSWORD_SALT", "placement-portal-reset-salt")
    PASSWORD_RESET_TOKEN_MAX_AGE = 1800  # 30 minutes