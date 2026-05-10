"""
Database connection layer.
Uses MongoDB if MONGO_URI is set & reachable; otherwise falls back to a
thread-safe in-memory store so the app runs out of the box.
"""
import threading
import time
import uuid
from config import Config

_lock = threading.RLock()
_mongo_client = None
_mongo_db = None
_use_mongo = False

# In-memory fallback — collection name → list of dicts
_inmem = {
    "users": [],
    "saved_locations": [],
    "recent_searches": [],
}


def init_db():
    """Try to connect to MongoDB; fall back to in-memory if unavailable."""
    global _mongo_client, _mongo_db, _use_mongo
    if not Config.MONGO_URI:
        print("  ⓘ  MONGO_URI not set — using in-memory store (data will not persist)")
        _use_mongo = False
        return
    try:
        from pymongo import MongoClient
        _mongo_client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=3000)
        _mongo_client.admin.command("ping")
        _mongo_db = _mongo_client[Config.MONGO_DB_NAME]
        # Indexes
        _mongo_db.users.create_index("email", unique=True)
        _mongo_db.saved_locations.create_index("user_id")
        _mongo_db.recent_searches.create_index("user_id")
        _use_mongo = True
        print(f"  ✓  MongoDB connected → {Config.MONGO_DB_NAME}")
    except Exception as e:
        print(f"  ⚠  MongoDB unavailable ({e}) — using in-memory store")
        _use_mongo = False


# ─── Generic CRUD wrapper ──────────────────────────────────────────────
def insert_one(collection: str, doc: dict) -> str:
    with _lock:
        if _use_mongo:
            res = _mongo_db[collection].insert_one(doc)
            return str(res.inserted_id)
        doc = dict(doc)
        doc.setdefault("_id", str(uuid.uuid4()))
        _inmem[collection].append(doc)
        return doc["_id"]


def find_one(collection: str, query: dict):
    with _lock:
        if _use_mongo:
            doc = _mongo_db[collection].find_one(query)
            if doc and "_id" in doc:
                doc["_id"] = str(doc["_id"])
            return doc
        for d in _inmem[collection]:
            if all(d.get(k) == v for k, v in query.items()):
                return dict(d)
        return None


def find_many(collection: str, query: dict | None = None, sort_key: str | None = None,
              descending: bool = True, limit: int = 0):
    with _lock:
        query = query or {}
        if _use_mongo:
            cur = _mongo_db[collection].find(query)
            if sort_key:
                cur = cur.sort(sort_key, -1 if descending else 1)
            if limit:
                cur = cur.limit(limit)
            out = []
            for d in cur:
                if "_id" in d:
                    d["_id"] = str(d["_id"])
                out.append(d)
            return out
        results = [dict(d) for d in _inmem[collection]
                   if all(d.get(k) == v for k, v in query.items())]
        if sort_key:
            results.sort(key=lambda x: x.get(sort_key, 0), reverse=descending)
        if limit:
            results = results[:limit]
        return results


def delete_one(collection: str, query: dict) -> bool:
    with _lock:
        if _use_mongo:
            res = _mongo_db[collection].delete_one(query)
            return res.deleted_count > 0
        for i, d in enumerate(_inmem[collection]):
            if all(d.get(k) == v for k, v in query.items()):
                _inmem[collection].pop(i)
                return True
        return False


def count(collection: str, query: dict | None = None) -> int:
    with _lock:
        query = query or {}
        if _use_mongo:
            return _mongo_db[collection].count_documents(query)
        return len([d for d in _inmem[collection]
                    if all(d.get(k) == v for k, v in query.items())])


def is_using_mongo() -> bool:
    return _use_mongo
