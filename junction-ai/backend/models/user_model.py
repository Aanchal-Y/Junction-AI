"""User model — signup, find by email/id."""
import datetime
from models import db


COLLECTION = "users"


def create_user(username: str, email: str, password_hash: str) -> str:
    """Insert new user. Returns user_id."""
    doc = {
        "username": username,
        "email": email.lower().strip(),
        "password": password_hash,  # already bcrypt hashed
        "createdAt": datetime.datetime.utcnow().isoformat(),
    }
    return db.insert_one(COLLECTION, doc)


def find_by_email(email: str):
    return db.find_one(COLLECTION, {"email": email.lower().strip()})


def find_by_id(user_id: str):
    return db.find_one(COLLECTION, {"_id": user_id})


def email_exists(email: str) -> bool:
    return find_by_email(email) is not None


def public_view(user: dict) -> dict:
    """Strip password before sending to clients."""
    if not user:
        return {}
    return {
        "id": user.get("_id"),
        "username": user.get("username"),
        "email": user.get("email"),
        "createdAt": user.get("createdAt"),
    }
