from typing import IO, Iterator, Union
import csv
import logging
import sys

from file_parsers.file_parser import FileParser

log = logging.getLogger("csv_parser")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])


class CSVParser(FileParser):
    def __init__(self, skip_lines: int = 0):
        super().__init__()
        log.info(f"Creating CSVParser with skip_lines={skip_lines}")
        self.skip_lines = skip_lines

    def parse(self, file_name: str) -> Iterator[dict]:
        if file_name.endswith(".csv"):
            delimiter = ","
        elif file_name.endswith(".tsv"):
            delimiter = "\t"
        else:
            raise ValueError(f"File extension not recognized: {file_name}")
        with open(file_name, "r") as f:
            if self.skip_lines > 0:
                log.info(f"Skipping {self.skip_lines} lines")
                for _ in range(self.skip_lines):
                    next(f)
            reader = csv.DictReader(f, delimiter=delimiter)
            for row in reader:
                yield row
