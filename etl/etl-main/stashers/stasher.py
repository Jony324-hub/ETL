from typing import Iterator, Dict
from abc import ABC, abstractmethod
from datetime import datetime


class Stasher(ABC):
    def __init__(self):
        pass

    @abstractmethod
    def stash(self, to_date: datetime, file_path: str) -> None:
        pass

    @abstractmethod
    def unstash(self, from_date: datetime, to_date: datetime, destination_path: str):
        pass
