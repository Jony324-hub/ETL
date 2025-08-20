from typing import Dict
import sys
import logging
import time
import backoff
from office365.sharepoint.client_context import ClientContext
import urllib.parse
import os.path
from fetchers.file_fetchers.file_fetcher import FileFetcher
from fetchers.file_fetchers.file_data import FileData
from dateutil import parser

logger = logging.getLogger("sharepoint_fetcher")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])
logging.getLogger("urllib3").setLevel(logging.WARNING)


# Define a backoff handler for retrying on HTTP 429 and 503 errors
def backoff_hdlr(details):
    logger.warning(f"Retrying {details['args'][1]} in {details['wait']} seconds due to SharePoint throttling...")


# Define a condition to check if retry is needed
def need_retry(e):
    # Assuming 'e' is an exception that indicates a throttling scenario
    # This is a placeholder: you'll need to replace it with actual error handling logic
    logger.error(f"RETRYING, because of Error: {e}")
    return "429" in str(e) or "503" in str(e)


def get_site_url(url: str) -> str:
    parsed_url = urllib.parse.urlparse(url)
    protocol = parsed_url.scheme
    domain = parsed_url.netloc
    path_parts = parsed_url.path.split("/")[1:]
    # Filter out empty strings and get the first two levels of the path
    path = "/".join([p for p in path_parts if p][:2])
    if path_parts[0] != "sites":
        logger.info(path_parts)
        raise ValueError(f"URL {url} is not a valid sharepoint site")
    return f"{protocol}://{domain}/{path}", parsed_url.path


def get_relative_path(site, start_path, full_path):
    u_site = urllib.parse.unquote(site)
    u_start_path = urllib.parse.unquote(start_path)
    if u_start_path.endswith("/"):
        u_start_path = u_start_path[:-1]
    prefix = f"{u_site}/{u_start_path}/"
    full_dir = os.path.dirname(full_path)
    relative_path = os.path.relpath(full_dir, prefix)
    if relative_path == ".":
        return ""
    else:
        return relative_path + "/"


def convert_sharepoint_metadata(obj: dict) -> FileData:
    d = FileData()
    d.original_path = obj["ServerRelativeUrl"]
    d.original_name = obj["Name"]
    d.last_modified = parser.parse(obj["TimeLastModified"].strftime("%Y-%m-%d %H:%M"))
    d.created = parser.parse(obj["TimeCreated"].strftime("%Y-%m-%d %H:%M"))
    d.size = int(obj["Length"])
    # d.metadata = obj
    # d.metadata["relative_path"] = obj["ServerRelativeUrl"]
    return d


class SharePointFileFetcher(FileFetcher):
    """
    This class is used to download files from sharepoint
    site_url: str -> url of the sharepoint site
    tenant: str -> tenant of the azure app
    client_id: str -> client_id of the azure app
    thumbprint: str -> thumbprint of the azure app
    """

    def __init__(self, params: dict):
        super().__init__(params.get("patterns", []), params.get("parser", {}))

        self.site, self.path = get_site_url(params["path"])
        self.recursive = params.get("recursive", True)
        cert_credentials = {
            "tenant": os.environ.get("SHAREPOINT_TENANT"),
            "client_id": os.environ.get("SHAREPOINT_CLIENT_ID"),
            "thumbprint": os.environ.get("SHAREPOINT_THUMBPRINT"),
            "cert_path": "sharepoint.pem",
        }
        self.s = ClientContext(self.site).with_client_certificate(**cert_credentials)

    def require_envs(self) -> Dict[str, str]:
        return {
            "SHAREPOINT_TENANT": "Tenant of the Azure app",
            "SHAREPOINT_CLIENT_ID": "Client Id of the Azure app",
            "SHAREPOINT_THUMBPRINT": "Thumbprint of the Azure app",
        }

    def require_params(self) -> Dict[str, str]:
        return {
            "path": "Path to the sharepoint site",
            "recursive": "Whether to list files recursively",
            "patterns": "List of patterns to filter files",
            "parser": "Parser parameters to parse the files",
        }

    def list_files_without_retry(self, path: str, recursive: bool) -> list:
        # Normalize the path to ensure it's a relative path from the site root
        relative_path = "/".join(path.split("/")[3:])
        files_list = []

        # Get the folder object for the specified path
        folder = self.s.web.get_folder_by_server_relative_url(relative_path)
        self.s.load(folder)
        self.s.execute_query()

        files = folder.files
        self.s.load(files)
        self.s.execute_query()
        logger.info(f"Relative path: {relative_path}: {len(files)}")

        # Iterate over files in the current folder
        for file in files:
            files_list.append(file.properties)

        if recursive:
            # Load subfolders for the current folder
            folders = folder.folders
            self.s.load(folders)
            self.s.execute_query()

            # Recursively list files in subfolders
            for subfolder in folders:
                subfolder_path = subfolder.properties["ServerRelativeUrl"]
                files_list.extend(self.list_files(subfolder_path, recursive))

        return files_list

    def delete_file_without_retry(self, f: FileData):
        self.s.web.get_file_by_server_relative_path(f.original_path).delete_object().execute_query()
        logger.info(f"Deleted {f.original_name}")

    def get_list(self):
        for f in self.list_files(self.path, self.recursive):
            file_data = convert_sharepoint_metadata(f)
            if self.match_patterns(file_data.original_path):
                yield file_data

    def download_without_retry(self, f: FileData, destination: str):
        with open(destination, "wb") as local_file:
            self.s.web.get_file_by_server_relative_path(f.original_path).download(local_file).execute_query()
        logger.info(f"Downloaded {f.original_name}")

    @backoff.on_exception(
        backoff.expo, Exception, max_tries=8, giveup=lambda e: not need_retry(e), on_backoff=backoff_hdlr
    )
    def delete_file(self, f: FileData):
        self.delete_file_without_retry(f)

    @backoff.on_exception(
        backoff.expo, Exception, max_tries=8, giveup=lambda e: not need_retry(e), on_backoff=backoff_hdlr
    )
    def download(self, f: FileData, destination: str):
        return self.download_without_retry(f, destination)

    # Apply a backoff on error decorator to retry on throttling
    @backoff.on_exception(
        backoff.expo, Exception, max_tries=8, giveup=lambda e: not need_retry(e), on_backoff=backoff_hdlr
    )
    def list_files(self, path: str, recursive: bool):
        return self.list_files_without_retry(path, recursive)
