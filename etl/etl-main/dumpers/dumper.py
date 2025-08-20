from abc import ABC, abstractmethod
from typing import Iterator, Dict


class Dumper:
    def __init__(self):
        pass

    @abstractmethod
    def require_envs(self) -> Dict[str, str]:
        return {}

    @abstractmethod
    def require_params(self) -> Dict[str, str]:
        return {}

    @abstractmethod
    def dump(self, file_name: str) -> None:
        pass
