import json
from datetime import datetime
from bson import ObjectId


def custom_serializer(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, ObjectId):
        return str(obj)
    raise TypeError(f"Type {type(obj)} not serializable")


def json_dumps(obj):
    return json.dumps(obj, default=custom_serializer)
