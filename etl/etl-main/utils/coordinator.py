from typing import Optional
import os
from datetime import datetime, timedelta
import psycopg2
from utils.db_utils import create_schema_if_not_exists, create_table_if_not_exists

COORDINATOR_SCHEMA = "etl"
COORDINATOR_LATEST_ETL_TABLE = "latest_etl"
COORDINATOR_TABLE = "etl_jobs"

DEFAULT_FROM_DATE = "2020-01-01 00:00:00"

LAST_ETL_COLUMNS = ["name varchar(64)", "last_etl timestamp"]
ETL_JOBS_COLUMNS = [
    "name varchar(64)",
    "start_ts timestamp",
    "duration float",
    "record_count int",
    "etl_job_id varchar(64)",
    "status varchar(64)",
    "error_message text",
]


def get_latest_from_date(name):
    conn = psycopg2.connect(os.environ["DB_CONNECTION"])
    create_schema_if_not_exists(conn, COORDINATOR_SCHEMA)
    create_table_if_not_exists(conn, COORDINATOR_SCHEMA, COORDINATOR_LATEST_ETL_TABLE, LAST_ETL_COLUMNS)
    with conn.cursor() as cur:
        cur = conn.cursor()
        cur.execute(f"SELECT last_etl FROM {COORDINATOR_SCHEMA}.{COORDINATOR_LATEST_ETL_TABLE} WHERE name = '{name}'")
        if cur.rowcount == 0:
            return datetime.strptime(DEFAULT_FROM_DATE, "%Y-%m-%d %H:%M:%S")
        last_etl_row = cur.fetchone()
        last_etl = last_etl_row[0]
    conn.close()
    return last_etl


def update_latest_from_date(name, last_etl: datetime):
    conn = psycopg2.connect(os.environ["DB_CONNECTION"])
    create_schema_if_not_exists(conn, COORDINATOR_SCHEMA)
    create_table_if_not_exists(conn, COORDINATOR_SCHEMA, COORDINATOR_LATEST_ETL_TABLE, LAST_ETL_COLUMNS)

    with conn.cursor() as cur:
        # Attempt to update the record
        cur.execute(
            f"""
            UPDATE {COORDINATOR_SCHEMA}.{COORDINATOR_LATEST_ETL_TABLE} 
            SET last_etl = %s 
            WHERE name = %s;
        """,
            (last_etl, name),
        )

        if cur.rowcount == 0:
            # No rows were updated, meaning the record doesn't exist - insert a new one
            cur.execute(
                f"""
                INSERT INTO {COORDINATOR_SCHEMA}.{COORDINATOR_LATEST_ETL_TABLE} (name, last_etl) 
                VALUES (%s, %s);
            """,
                (name, last_etl),
            )

        conn.commit()
    conn.close()


def report_job(
    name: str,
    etl_job_id: str,
    start_ts: datetime,
    duration: float,
    record_count,
    status: str,
    error_message: Optional[str] = None,
):
    conn = psycopg2.connect(os.environ["DB_CONNECTION"])
    create_schema_if_not_exists(conn, COORDINATOR_SCHEMA)
    create_table_if_not_exists(conn, COORDINATOR_SCHEMA, COORDINATOR_TABLE, ETL_JOBS_COLUMNS)

    if not error_message:
        e_msg = ""
    else:
        e_msg = error_message
    with conn.cursor() as cur:
        query = f"""INSERT INTO {COORDINATOR_SCHEMA}.{COORDINATOR_TABLE}
                (name, start_ts, etl_job_id, duration, record_count, status, error_message)
                VALUES 
                (%s, %s, %s, %s, %s, %s, %s)"""
        data = (name, start_ts, etl_job_id, duration, record_count, status, e_msg)
        cur.execute(query, data)
        conn.commit()
        cur.close()
    conn.close()


def get_date_to(date_from: datetime, max_to_date: datetime, max_days: int) -> datetime:
    date_to = date_from + timedelta(days=max_days)
    # if date_to is in the future, set it to today
    if date_to > max_to_date:
        date_to = max_to_date
    return date_to
