from typing import Iterator
import logging
import sys
import os
import tempfile
import csv

from utils.dt_json import json_dumps

log = logging.getLogger("saver")
logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stderr)])

# get temp dir of os
BASE_DIR = os.path.join(tempfile.gettempdir(), "etl")


def save(name: str, etl_job_id: str, data: Iterator[dict]):
    os.makedirs(BASE_DIR, exist_ok=True)
    file_path = os.path.join(BASE_DIR, etl_job_id + "_" + name + ".csv")
    log.info(f"Saving to {file_path}")
    with open(file_path, "w") as f:
        writer = csv.writer(f)
        record_count = 0
        for record in data:
            writer.writerow([etl_job_id, record_count, json_dumps(record)])
            record_count += 1
        log.info(f"Saved {record_count} records to {file_path}")
    return file_path, record_count
