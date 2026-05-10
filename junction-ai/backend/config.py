"""Application configuration — loaded from environment variables / .env file."""
import os


def _load_env():
    """Tiny .env loader — no python-dotenv dependency."""
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in [
        os.path.join(here, "..", ".env"),
        os.path.join(here, ".env"),
        os.path.join(os.getcwd(), ".env"),
    ]:
        if os.path.exists(candidate):
            with open(candidate) as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, _, v = line.partition("=")
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            break


_load_env()


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "junction-ai-dev-change-in-production")
    JWT_SECRET = os.environ.get("JWT_SECRET", SECRET_KEY)
    JWT_ALGO = "HS256"
    JWT_EXPIRY_HOURS = int(os.environ.get("JWT_EXPIRY_HOURS", "24"))
    BCRYPT_ROUNDS = int(os.environ.get("BCRYPT_ROUNDS", "10"))

    TOMTOM_API_KEY = os.environ.get("TOMTOM_API_KEY", "")

    MONGO_URI = os.environ.get("MONGO_URI", "")              # blank → in-memory fallback
    MONGO_DB_NAME = os.environ.get("MONGO_DB_NAME", "junction_ai")

    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*")

    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = os.environ.get("DEBUG", "false").lower() == "true"
