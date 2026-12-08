from datetime import datetime, timezone
from pymongo.errors import DuplicateKeyError
from database.mongodb import db

def norm(value): return str(value).casefold().strip()

def save_filter(chat_id, keyword, payload, created_by, aliases=None, shared=False):
    keyword = keyword.strip()
    if not keyword: raise ValueError("Keyword cannot be empty")
    now = datetime.now(timezone.utc)
    doc = {"chat_id": int(chat_id), "keyword": keyword, "keyword_norm": norm(keyword),
           "aliases": aliases or [], "alias_norms": [norm(x) for x in (aliases or [])],
           "payload": payload, "created_by": int(created_by), "shared": bool(shared),
           "uses": 0, "created_at": now, "updated_at": now}
    db().filters.update_one({"chat_id": int(chat_id), "keyword_norm": norm(keyword)},
        {"$set": {k:v for k,v in doc.items() if k not in ("uses", "created_at")},
         "$setOnInsert": {"uses": 0, "created_at": now}}, upsert=True)
    return doc

def list_filters(chat_id, limit=100, skip=0):
    return list(db().filters.find({"chat_id": int(chat_id)}).sort("keyword_norm", 1).skip(skip).limit(limit))

def get_filter(chat_id, keyword):
    return db().filters.find_one({"chat_id": int(chat_id), "keyword_norm": norm(keyword)})

def delete_filter(chat_id, keyword):
    return db().filters.delete_one({"chat_id": int(chat_id), "keyword_norm": norm(keyword)}).deleted_count > 0

def increment_use(chat_id, keyword):
    db().filters.update_one({"chat_id": int(chat_id), "keyword_norm": norm(keyword)}, {"$inc": {"uses": 1}, "$set": {"updated_at": datetime.now(timezone.utc)}})
    db().filter_stats.update_one({"chat_id": int(chat_id), "keyword_norm": norm(keyword)}, {"$inc": {"uses": 1}, "$set": {"keyword": keyword}}, upsert=True)

def delete_all(chat_id): return db().filters.delete_many({"chat_id": int(chat_id)}).deleted_count

def copy_filters(source, destination, created_by, move=False):
    docs = list(db().filters.find({"chat_id": int(source)}))
    count = 0
    for d in docs:
        save_filter(destination, d['keyword'], d['payload'], created_by, d.get('aliases', []), shared=True)
        count += 1
    if move: db().filters.delete_many({"chat_id": int(source)})
    return count
