from database.mongodb import db

def top_filters(chat_id, limit=10):
    return list(db().filters.find({"chat_id": int(chat_id)}, {"keyword": 1, "uses": 1, "_id": 0})
                .sort("uses", -1).limit(limit))

def total_filters(chat_id):
    return db().filters.count_documents({"chat_id": int(chat_id)})

def total_uses(chat_id):
    row = list(db().filters.aggregate([
        {"$match": {"chat_id": int(chat_id)}},
        {"$group": {"_id": None, "total": {"$sum": "$uses"}}}
    ]))
    return row[0]["total"] if row else 0
