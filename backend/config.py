import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "bar-do-alemao-piracicaba-secret-2026")
    DATABASE_PATH = os.environ.get(
        "DATABASE_PATH", os.path.join(BASE_DIR, "estoque.db")
    )
    HOST = os.environ.get("FLASK_HOST", "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1")
    PORT = int(os.environ.get("PORT", os.environ.get("FLASK_PORT", 5000)))
    DEBUG = os.environ.get("FLASK_DEBUG", "false" if os.environ.get("PORT") else "true").lower() == "true"
    TOKEN_EXPIRATION_SECONDS = int(
        os.environ.get("TOKEN_EXPIRATION_SECONDS", 60 * 60 * 12)
    )
