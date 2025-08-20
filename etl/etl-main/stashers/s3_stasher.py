import logging

import sys

import os
from datetime import datetime
from typing import Iterator, Dict

import boto3
from botocore.exceptions import NoCredentialsError
from stashers.stasher import Stasher

log = logging.getLogger("s3_stasher")
logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stderr)])
logging.getLogger("botocore").setLevel(logging.WARNING)
logging.getLogger("boto3").setLevel(logging.WARNING)
logging.getLogger("s3transfer").setLevel(logging.WARNING)


class S3Stasher(Stasher):
    def __init__(self, bucket_name: str, base_path: str):
        super().__init__()
        self.bucket_name = bucket_name
        self.base_path = base_path.rstrip("/")
        self.s3 = boto3.client("s3")

    def _format_directory_name(self, date: datetime) -> str:
        return date.strftime("%Y_%m_%d__%H_%M_%S")

    def stash(self, to_date: datetime, file_path: str) -> None:
        directory_name = self._format_directory_name(to_date)
        file_name = os.path.basename(file_path)
        s3_key = f"{self.base_path}/{directory_name}/{file_name}"
        log.info(f"Uploading to s3://{self.bucket_name}/{s3_key}")
        try:
            self.s3.upload_file(file_path, self.bucket_name, s3_key)
        except NoCredentialsError:
            log.error("Credentials not available")

    def unstash(self, from_date: datetime, to_date: datetime, destination_path: str):
        paginator = self.s3.get_paginator("list_objects_v2")
        start_prefix = f"{self.base_path}/{self._format_directory_name(from_date)}"
        end_prefix = f"{self.base_path}/{self._format_directory_name(to_date)}"

        try:
            for page in paginator.paginate(Bucket=self.bucket_name, Prefix=self.base_path):
                for obj in page.get("Contents", []):
                    key = obj["Key"]
                    if start_prefix <= key <= end_prefix:
                        file_name = os.path.basename(key)
                        destination_file_path = os.path.join(destination_path, file_name)
                        self.s3.download_file(self.bucket_name, key, destination_file_path)
        except NoCredentialsError:
            log.error("Credentials not available")
