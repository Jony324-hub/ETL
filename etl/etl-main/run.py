import sys
import os
import logging
from datetime import datetime
import time
from typer import Typer, Option
import yaml

from utils.saver import save
from fetchers import get_fetcher
from stashers.s3_stasher import S3Stasher
from dumpers import get_dumper
from utils.coordinator import get_latest_from_date, report_job, update_latest_from_date, get_date_to
from utils.bool_utils import str_to_bool


log = logging.getLogger("run.py")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])

app = Typer()

STASH_BUCKET = "data-etl-store"
MAX_DAYS = 1000000


def run(
    etl_job_id: str,
    config: dict,
    from_date: datetime,
    to_date: datetime,
    fetcher_only: bool = False,
    skip_stash: bool = False,
):
    name = config["name"]
    log.info(f"Running job for {name}, dates: {from_date} to {to_date}")
    fetcher_config = config["fetcher"]
    fetcher_name = fetcher_config["type"]
    params = fetcher_config["params"]
    fetcher = get_fetcher(fetcher_name, params)
    input_data = fetcher.fetch(from_date, to_date)
    if fetcher_only:
        log.info("Fetch only is enabled, skipping stash and dump. No cleanup neither")
        c = 0
        for row in input_data:
            c += 1
            print(row)
        return c
    file_name, record_count = save(name, etl_job_id, input_data)
    if record_count > 0:
        if not skip_stash:
            stasher = S3Stasher(STASH_BUCKET, name)
            stasher.stash(to_date, file_name)
        else:
            log.warning("Stashing is disabled. It should be enabled in production environment")
        if not fetcher_only:
            dumper = get_dumper(name, config["dumper"]["type"], config["dumper"]["params"])
            dumper.dump(file_name)
            log.info(f"Dumped {record_count} records into database")
    else:
        log.info(f"No records found for {name} from {from_date} to {to_date}, skipping stash and dump")
    # delete file_name
    os.remove(file_name)
    if fetcher_config.get("cleanup", False):
        log.info("Cleaning up")
        fetcher.cleanup()
    return record_count


@app.command()
def run_with_file_name(
    config_path: str,
    to_date: str = Option(datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    fetcher_only: bool = Option(False),
    skip_stash: bool = Option(str_to_bool(os.environ.get("SKIP_STASH", "FALSE"))),
    max_days: int = Option(MAX_DAYS, help="Maximum number of days to fetch data for at once"),
):
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
        name = config["name"]
        if not config_path.endswith(f"{name}.yaml"):
            err_msg = f"Config  file name {config_path} and the name: '{name}' specified in the config do not match"
            log.error(err_msg)
            raise ValueError(err_msg)
        etl_job_id = to_date
        start_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if max_days == MAX_DAYS:
            max_days = config.get("max_days", max_days)
        log.info("Starting job for %s", name)
        log.info(f"Start ts is {start_ts}")
        log.info(f"Fetch only is {fetcher_only}")
        log.info(f"Skip stash is {skip_stash}")
        log.info(f"Max days is {max_days}")
        t0 = time.time()
        record_count = 0
        try:
            from_date_d = get_latest_from_date(name)
            to_date_d = get_date_to(from_date_d, datetime.strptime(to_date, "%Y-%m-%d %H:%M:%S"), max_days)
            log.info(f"Running job for {name}, dates: {from_date_d} to {to_date_d}")
            log.info(f"ETL job id is {etl_job_id}")
            record_count = run(etl_job_id, config, from_date_d, to_date_d, fetcher_only, skip_stash)
            duration = time.time() - t0
            log.info(f"Job for {name} completed successfully with {record_count} records in {duration:.2f} seconds")
            if not fetcher_only:
                update_latest_from_date(name, to_date_d)
                # name: str, etl_job_id: str, start_ts: datetime, duration: float, status: str, error_message: Optional[str] = None
                report_job(name, etl_job_id, start_ts, duration, record_count, "success")
        except Exception as e:
            import traceback

            duration = time.time() - t0
            error_message = str(e)
            error_type = type(e).__name__
            stack_trace = traceback.format_exc()
            error_details = f"{error_type}\n{error_message}\nStack Trace:\n{stack_trace}"
            log.error(f"Failed to run job for {name}")
            report_job(name, etl_job_id, start_ts, duration, 0, "failed", error_details)
            raise


if __name__ == "__main__":
    app()
