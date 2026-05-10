"""Recent searches model — stores user's recent map searches."""
import datetime
from models import db


COLLECTION = "recent_searches"
MAX_PER_USER = 20


def add(user_id: str, query: str, lat: float | None = None, lon: float | None = None) -> str:
    rid = db.insert_one(COLLECTION, {
        "user_id": user_id,
        "query": query,
        "lat": lat,
        "lon": lon,
        "createdAt": datetime.datetime.utcnow().isoformat(),
    })
    # Trim to MAX_PER_USER (keep newest)
    items = db.find_many(COLLECTION, {"user_id": user_id}, sort_key="createdAt", descending=True)
    if len(items) > MAX_PER_USER:
        for old in items[MAX_PER_USER:]:
            db.delete_one(COLLECTION, {"_id": old["_id"]})
    return rid


def list_for_user(user_id: str, limit: int = 10):
    return db.find_many(COLLECTION, {"user_id": user_id},
                        sort_key="createdAt", descending=True, limit=limit)


def clear_for_user(user_id: str):
    items = db.find_many(COLLECTION, {"user_id": user_id})
    for item in items:
        db.delete_one(COLLECTION, {"_id": item["_id"]})
