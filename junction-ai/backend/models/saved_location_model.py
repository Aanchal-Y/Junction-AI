"""User-saved locations (favorites) model."""
import datetime
from models import db


COLLECTION = "saved_locations"


def add(user_id: str, name: str, lat: float, lon: float, city: str | None = None) -> str:
    return db.insert_one(COLLECTION, {
        "user_id": user_id,
        "name": name,
        "lat": float(lat),
        "lon": float(lon),
        "city": city,
        "createdAt": datetime.datetime.utcnow().isoformat(),
    })


def list_for_user(user_id: str):
    return db.find_many(COLLECTION, {"user_id": user_id}, sort_key="createdAt")


def remove(loc_id: str, user_id: str) -> bool:
    return db.delete_one(COLLECTION, {"_id": loc_id, "user_id": user_id})
