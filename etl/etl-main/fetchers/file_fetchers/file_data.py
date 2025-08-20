from typing import Optional
from datetime import datetime


class FileData:
    """
    Represents data about a file.
    """

    original_path: str
    original_name: str
    last_modified: Optional[datetime]
    created: Optional[datetime]
    size: int
    metadata: dict
