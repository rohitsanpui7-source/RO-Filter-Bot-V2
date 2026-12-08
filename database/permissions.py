from database.mongodb import db

DEFAULTS = {"add": True, "view": True, "delete": False, "migrate": False, "settings": False}

def get_permissions(chat_id):
    doc = db().permissions.find_one({"chat_id": int(chat_id)})
    return doc.get("rules", DEFAULTS.copy()) if doc else DEFAULTS.copy()

def set_permission(chat_id, action, allowed):
    rules = get_permissions(chat_id)
    rules[action] = bool(allowed)
    db().permissions.update_one(
        {"chat_id": int(chat_id)},
        {"$set": {"rules": rules}},
        upsert=True
    )
    return rules
