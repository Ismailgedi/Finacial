"""Application configuration. Load from environment variables."""
import os

from dotenv import load_dotenv

load_dotenv()


def _get_database_uri():
    """Get database URI with Render/production compatibility."""
    uri = os.environ.get("DATABASE_URL")
    if uri:
        if uri.startswith("postgres://"):
            uri = uri.replace("postgres://", "postgresql://", 1)
        return uri
    return os.environ.get("DEV_DATABASE_URL", "sqlite:///ledger.db")


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get("SECRET_KEY", "super-secret-key")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("DEV_DATABASE_URL", "sqlite:///ledger.db")


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = _get_database_uri()


class TestingConfig(Config):
    """Testing configuration: in-memory SQLite, no side effects."""
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
