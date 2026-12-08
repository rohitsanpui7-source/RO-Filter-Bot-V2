from pymongo import MongoClient, ASCENDING, DESCENDING
from config import MONGODB_URI, DATABASE_NAME

_client = None
_db = None

def connect():
    global _client, _db
    _client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
    _client.admin.command("ping")
    _db = _client[DATABASE_NAME]
    _db.filters.create_index([("chat_id", ASCENDING), ("keyword_norm", ASCENDING)], unique=True)
    _db.groups.create_index("chat_id", unique=True)
    _db.connections.create_index([("owner_id", ASCENDING), ("chat_id", ASCENDING)], unique=True)
    _db.delete_jobs.create_index("run_at")
    _db.filter_stats.create_index([("chat_id", ASCENDING), ("keyword_norm", ASCENDING)], unique=True)
    return _db

def db():
    if _db is None:
        raise RuntimeError("Database is not connected")
    return _db

def close():
    global _client, _db
    if _client:
        _client.close()
    _client, _db = None, None
