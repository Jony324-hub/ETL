from typing import Dict, Any
from file_parsers.file_parser import FileParser
from file_parsers.csv_parser import CSVParser
from file_parsers.xls_parser import XLSParser
from file_parsers.xls_parser_openpyxl import XLSParser as XLSParserOpenpyxl


def get_parser_for_file(file_path: str, parser_params: Dict[str, Any]) -> FileParser:
    if file_path.endswith(".csv") or file_path.endswith(".tsv"):
        return CSVParser(**parser_params)
    elif file_path.endswith(".xlsx") or file_path.endswith(".xls"):
        if parser_params.get("use_openpyxl", False):
            parser_params.pop("use_openpyxl", None)
            return XLSParserOpenpyxl(**parser_params)
        parser_params.pop("use_openpyxl", None)
        return XLSParser(**parser_params)
    else:
        raise ValueError(f"File extension not recognized: {file_path}")
