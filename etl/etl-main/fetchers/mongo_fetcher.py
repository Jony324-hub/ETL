from typing import Iterator, Dict, Optional
from datetime import datetime
import os
import re
import logging
import sys
import json
from pymongo import MongoClient

from fetchers.fetcher import Fetcher

logger = logging.getLogger("curl_fetcher")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])


class MongoFetcher(Fetcher):
    def __init__(self, db_name: str, table_pattern: str, date_field: Optional[str], mongo_creds_env: Optional[str]):
        super().__init__()
        self.table_pattern = table_pattern
        self.date_field = date_field
        self.db_name = db_name
        creds = json.loads(os.environ.get(mongo_creds_env or "MONGO_CREDS"))
        self.mongo_client = MongoClient(creds["uri"])

    def require_envs(self) -> Dict[str, str]:
        return {"MONGO_CREDS": "JSON representation of credentials needed to connect to the mongo db."}

    def require_params(self) -> Dict[str, str]:
        return {
            "db_name": "Name of the database to connect to",
            "table_pattern": "Regex pattern to match the table names",
            "date_field": "Name of the date field to filter by",
        }

    def cleanup(self):
        self.mongo_client.close()

    def get_matching_collections(self) -> Iterator[str]:
        db = self.mongo_client[self.db_name]
        for collection_name in db.list_collection_names():
            if re.match(self.table_pattern, collection_name):
                yield collection_name

    def fetch(self, from_date: datetime, to_date: datetime) -> Iterator[dict]:
        match = {}
        if self.date_field:
            match[self.date_field] = {"$gte": from_date, "$lt": to_date}
        logger.info(f"Match: {match}")
        for collection_name in self.get_matching_collections():
            logger.info(f"Fetching from collection {collection_name}")
            collection = self.mongo_client[self.db_name][collection_name]
            record_count = 0
            for record in collection.find(match):
                record["_collection_name"] = collection_name
                record["_etl_record_no"] = record_count
                if record_count > 0 and record_count % 10000 == 0:
                    logger.info(f"Fetched {record_count} records from {collection_name}, continuing...")
                record_count += 1
                yield record
            logger.info(f"Fetched {record_count} records from {collection_name}")
