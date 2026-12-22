from dotenv import load_dotenv
import os
import secrets
import warnings

# Load environment variables from .env file (without overriding already-set env vars)
load_dotenv()


def _resolve_secret_key() -> str:
    """Resolve SECRET_KEY from environment; fail loudly outside explicit dev/test mode."""
    secret = os.environ.get("SECRET_KEY")
    if secret:
        return secret

    is_dev_or_test = (
        os.environ.get("FLASK_ENV", "").lower() in ("development", "testing")
        or os.environ.get("DEBUG", "").lower() in ("true", "1", "t")
        or os.environ.get("TESTING", "").lower() in ("true", "1", "t")
    )
    if is_dev_or_test:
        warnings.warn(
            "SECRET_KEY is not set; generating an ephemeral key for local dev/test mode.",
            RuntimeWarning,
            stacklevel=2,
        )
        return secrets.token_hex(32)

    raise RuntimeError("SECRET_KEY environment variable must be set.")


class Config:
    # Security
    SECRET_KEY = _resolve_secret_key()

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///feedback.db")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Email settings
    MAIL_SERVER = os.getenv("MAIL_SERVER")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER")
    ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False

    # Threshold for detecting negative sentiment
    NEGATIVE_SENTIMENT_THRESHOLD = float(os.getenv("NEGATIVE_SENTIMENT_THRESHOLD", 0.0))

    # Debug mode
    DEBUG = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")

    # Initial admin credentials (must be provided via environment for init_db.py)
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")