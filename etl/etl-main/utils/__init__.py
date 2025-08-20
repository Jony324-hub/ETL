import json
from datetime import datetime


def datetime_serializer(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


# Example dictionary with a datetime object
my_dict = {
    "name": "Example",
    "timestamp": datetime.now(),
}

# Using json.dumps with the custom serializer for datetime objects
json_str = json.dumps(my_dict, default=datetime_serializer)
