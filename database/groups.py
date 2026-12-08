from datetime import datetime, timezone
from database.mongodb import db

def connect_group(owner_id, chat_id, title):
    now=datetime.now(timezone.utc)
    db().groups.update_one({"chat_id":int(chat_id)}, {"$set":{"title":title,"updated_at":now}}, upsert=True)
    db().connections.update_one({"owner_id":int(owner_id),"chat_id":int(chat_id)}, {"$set":{"title":title,"connected_at":now,"active":True}}, upsert=True)

def list_connections(owner_id): return list(db().connections.find({"owner_id":int(owner_id)}).sort("title",1))
def disconnect_group(owner_id, chat_id): return db().connections.delete_one({"owner_id":int(owner_id),"chat_id":int(chat_id)}).deleted_count>0
def set_active(owner_id, chat_id):
    db().connections.update_many({"owner_id":int(owner_id)}, {"$set":{"active":False}})
    return db().connections.update_one({"owner_id":int(owner_id),"chat_id":int(chat_id)}, {"$set":{"active":True}}).matched_count>0
def is_connected(owner_id, chat_id): return db().connections.find_one({"owner_id":int(owner_id),"chat_id":int(chat_id)}) is not None
