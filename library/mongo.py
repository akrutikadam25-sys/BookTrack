"""Search activity log in MongoDB. The app still works if MongoDB is off."""
from datetime import datetime, timezone
from django.conf import settings
from pymongo import MongoClient
from pymongo.errors import PyMongoError

_client = None

def _searches():
    global _client
    if _client is None:
        _client = MongoClient(settings.MONGO_URL, serverSelectionTimeoutMS=1000)
    return _client.library.searches

def log_search(text, results, user):
    if not settings.MONGO_URL:
        return
    try:
        _searches().insert_one({"q": text.lower(), "results": results, "user": user, "at": datetime.now(timezone.utc)})
    except PyMongoError:
        pass

def top_searches(match=None):
    if not settings.MONGO_URL:
        return []
    try:
        rows = _searches().aggregate([{"$match": match or {}}, {"$group": {"_id": "$q", "n": {"$sum": 1}}},
                                      {"$sort": {"n": -1}}, {"$limit": 5}])
        return [(r["_id"], r["n"]) for r in rows]
    except PyMongoError:
        return []

def recent_searches():
    if not settings.MONGO_URL:
        return []
    try:
        return list(_searches().find().sort("at", -1).limit(20))
    except PyMongoError:
        return []
