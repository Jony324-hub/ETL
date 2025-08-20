from fetchers.fetcher import Fetcher
from fetchers.file_fetchers.sharepoint_fetcher import SharePointFileFetcher
from fetchers.cmd_fetcher import CmdFetcher
from fetchers.outlook_calendar_fetcher import OutlookCalendarFetcher
from fetchers.aws_sso_permissions_fetcher import AWSSSOPermissionsFetcher


def get_fetcher(fetcher_name: str, params: dict) -> Fetcher:
    fetcher = fetcher_name
    if fetcher == "sharepoint":
        return SharePointFileFetcher(params)
    if fetcher == "cmd":
        return CmdFetcher(params["cmd"])
    if fetcher == "outlook_calendar":
        return OutlookCalendarFetcher(params)
    if fetcher == "mongo":
        from fetchers.mongo_fetcher import MongoFetcher

        return MongoFetcher(
            params["db_name"], params["table_pattern"], params.get("date_field"), params.get("mongo_creds_env")
        )
    if fetcher == "aws_sso_permissions":
        return AWSSSOPermissionsFetcher(params)

    else:
        raise ValueError(f"Fetcher not recognized: {fetcher}")
