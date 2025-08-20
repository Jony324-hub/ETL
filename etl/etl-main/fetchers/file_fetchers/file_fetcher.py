from abc import ABC, abstractmethod
from typing import Iterator, List, Dict, Any
import tempfile
import logging
import os
import sys
import re
from datetime import datetime
from fetchers.file_fetchers.file_data import FileData
from fetchers.fetcher import Fetcher
from file_parsers import get_parser_for_file

log = logging.getLogger("file_fetcher")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])


class FileFetcher(Fetcher):
    def __init__(self, patterns: List[str] = [], parser_params: Dict[str, Any] = {}):
        super().__init__()
        self.patterns = [re.compile(p) for p in patterns]
        self.files = []
        self.parser_params = parser_params  # parser parameters

    @abstractmethod
    def require_envs(self) -> Dict[str, str]:
        return {}

    @abstractmethod
    def require_params(self) -> Dict[str, str]:
        return {}

    @abstractmethod
    def get_list(self) -> List[FileData]:
        return []

    @abstractmethod
    def download(self, file: FileData, destination: str) -> None:
        pass

    @abstractmethod
    def delete_file(self, file: FileData) -> None:
        pass

    def cleanup(self):
        for f in self.files:
            self.delete_file(f)

    def match_patterns(self, file_name: str) -> bool:
        if not self.patterns:
            return True
        for pattern in self.patterns:
            if pattern.match(file_name):
                log.info(f"Matched {file_name} with {pattern}")
                return True
        return False

    def fetch(self, from_date: datetime, to_date: datetime) -> Iterator[dict]:
        # Create a temporary directory to store the files
        with tempfile.TemporaryDirectory() as temp_dir:
            log.info(f"Temporary directory created: {temp_dir}")
            for f in self.get_list():
                destination_file = os.path.join(temp_dir, f.original_name)
                log.info(f"Downloading file {f.original_name} to {destination_file}")
                self.download(f, destination_file)
                parser = get_parser_for_file(destination_file, self.parser_params)
                file_row_no = 0
                for row in parser.parse(destination_file):
                    file_fetcher_info = {"file_name": f.original_name, "f": f.__dict__, "row_no": file_row_no}
                    row["_file_fetcher_info"] = file_fetcher_info
                    file_row_no += 1
                    yield row
                # Adding the file to the list of files to be removed from the temporary directory
                self.files.append(f)
                log.info(f"Got {file_row_no} rows from {f.original_name}")
                # Remove the file after parsing
                os.remove(destination_file)
