from typing import Iterator, Dict, Pattern, Optional
import logging
import re
import sys
import pyexcel as p

from file_parsers.file_parser import FileParser


log = logging.getLogger("xls_parser")
logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stderr)])


class XLSParser(FileParser):
    def __init__(self, skip_lines: int = 0, worksheet_skip_lines: Optional[Dict[Pattern, int]] = None):
        super().__init__()
        self.skip_lines = skip_lines
        self.worksheet_skip_lines = worksheet_skip_lines if worksheet_skip_lines is not None else {}
        log.info(f"XLSParser initialized with skip_lines={skip_lines}, worksheet_skip_lines={worksheet_skip_lines}")

    def parse(self, file_name: str) -> Iterator[dict]:
        log.info(f"Processing file {file_name}")
        workbook = p.get_book(
            file_name=file_name,
            read_only=True,
        )
        log.info(f"Found {len(workbook)} sheets in {file_name}")
        sheets = workbook.sheet_names()
        log.info(f"Sheets found: {sheets}")
        to_process = self.determine_sheets_to_process(sheets)
        log.info(f"Processing sheets: {to_process.keys()}")
        for sheet_name, skip_lines in to_process.items():
            yield from self.process_sheet(file_name, sheet_name, skip_lines)

    def determine_sheets_to_process(self, sheets: list) -> Dict[str, int]:
        """Determine which sheets to process based on the worksheet_skip_lines configuration."""
        to_process = {}
        if self.worksheet_skip_lines:
            for sheet_name in sheets:
                for pattern, skip_lines in self.worksheet_skip_lines.items():
                    if re.search(pattern, sheet_name):
                        log.info(f"Skipping {skip_lines} lines in sheet {sheet_name}")
                        to_process[sheet_name] = skip_lines
        else:
            log.info(f"No worksheet_skip_lines found, parsing all sheets")
            # If no patterns are provided, process all sheets with skip_lines = 0
            to_process = {name: self.skip_lines for name in sheets}
        return to_process

    def process_sheet(self, file_name: str, sheet_name: str, skip_lines: int) -> Iterator[dict]:
        if skip_lines > 0:
            records = p.get_records(file_name=file_name, sheet_name=sheet_name, name_columns_by_row=skip_lines)
        else:
            records = p.get_records(file_name=file_name, sheet_name=sheet_name)
        log.info(f"Processing {len(records)} records from sheet {sheet_name}")
        row_no = 0
        for record in records:
            row_no += 1
            if row_no < skip_lines + 1:
                continue
            # Add the sheet name to the record dictionary
            record_data = dict(record)
            record_data["worksheet"] = sheet_name
            record_data["row_no"] = row_no
            yield record_data
