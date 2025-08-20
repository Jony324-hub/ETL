from typing import Union, IO, Iterator
from abc import abstractmethod


class FileParser:
    def __init__(self):
        pass

    @abstractmethod
    def parse(self, file_name: str) -> Iterator[dict]:
        pass
