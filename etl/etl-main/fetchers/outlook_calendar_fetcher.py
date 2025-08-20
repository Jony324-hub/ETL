from typing import Iterator, Dict
from datetime import datetime
import os
import logging
import sys
import requests

# import json
from msal import ConfidentialClientApplication

from fetchers.fetcher import Fetcher

logger = logging.getLogger("outlook_cal_fetcher")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])


class OutlookCalendarFetcher(Fetcher):
    def __init__(self, params: dict):
        super().__init__()
        self.tenant_id = params.get("tenant_id")
        self.client_id = params.get("client_id")
        self.user_id = params.get("user_id")

    def require_envs(self) -> Dict[str, str]:
        return {"AZURE_APP_CLIENT_SECRET": "ENV"}

    def require_params(self) -> Dict[str, str]:
        return {"tenant_id": "Tenant ID", "client_id": "Client ID", "user_id": "User ID"}

    def cleanup(self):
        pass

    def fetch(self, from_date: datetime, to_date: datetime) -> Iterator[dict]:
        authority = f"https://login.microsoftonline.com/{self.tenant_id}"
        endpoint = f"https://graph.microsoft.com/v1.0/users/{self.user_id}/calendar/events"
        client_secret = os.environ["AZURE_APP_CLIENT_SECRET"]
        app = ConfidentialClientApplication(
            client_id=self.client_id, client_credential=client_secret, authority=authority
        )
        token_response = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
        headers = {"Authorization": "Bearer " + token_response["access_token"]}
        response = requests.get(endpoint, headers=headers)
        events = response.json()
        for event in events.get("value", []):
            yield event
