from typing import Iterator, Dict
from abc import ABC, abstractmethod
from datetime import datetime
from fetchers.file_fetchers.file_data import FileData


class Fetcher(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def require_envs(self) -> Dict[str, str]:
        return {}

    @abstractmethod
    def require_params(self) -> Dict[str, str]:
        return {}

    @abstractmethod
    def cleanup(self):
        pass

    @abstractmethod
    def fetch(self, from_date: datetime, to_date: datetime) -> Iterator[dict]:
        pass
