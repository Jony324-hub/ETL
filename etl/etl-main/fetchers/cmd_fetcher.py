from typing import Iterator, Dict
from datetime import datetime
import os
import re
import logging
import sys
import subprocess
import json

from fetchers.fetcher import Fetcher

logger = logging.getLogger("curl_fetcher")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])


class CmdFetcher(Fetcher):
    def __init__(self, curl_cmd: str):
        super().__init__()
        self.curl_cmd = curl_cmd

    def _replace_env_variables(self, command: str) -> str:
        # Pattern to find $ANY_VAR occurrences
        pattern = r"\$(\w+)"

        # Function to replace each occurrence with its env value
        def replace_var(match):
            var_name = match.group(1)  # Extract variable name
            return os.getenv(var_name, "")  # Replace with env variable value, defaulting to empty string if not found

        # Replace all occurrences of $ANY_VAR with the corresponding env variable
        return re.sub(pattern, replace_var, command)

    def require_envs(self) -> Dict[str, str]:
        return {}

    def require_params(self) -> Dict[str, str]:
        return {"cmd": "Curl command to execute to fetch data"}

    def cleanup(self):
        pass

    def fetch(self, from_date: datetime, to_date: datetime) -> Iterator[dict]:
        # Ignore from_date and to_date as per requirement
        # Execute the curl command
        processed_curl_cmd = self._replace_env_variables(self.curl_cmd)
        process = subprocess.Popen(processed_curl_cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = process.communicate()

        # Check for errors in execution
        if process.returncode == 0:
            # Parse the JSON output
            loaded_json = json.loads(stdout)
            yield {"result": loaded_json}
        else:
            raise Exception(f"Error executing curl command: {stderr.decode('utf-8')}")
