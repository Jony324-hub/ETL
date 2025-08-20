import os
import sys
import logging
import psycopg2
from dumpers.dumper import Dumper
from utils.db_utils import create_schema_if_not_exists, create_table_if_not_exists

log = logging.getLogger("postgres_dumper")
logging.basicConfig(level=logging.DEBUG, handlers=[logging.StreamHandler(sys.stderr)])
# logging.getLogger("urllib3").setLevel(logging.WARNING)

COLUMNS = ["etl_job_id varchar(64)", "r_no int", "data JSONB"]


class PostgresDumper(Dumper):
    def __init__(self, name: str, params: dict):
        super().__init__()
        self.name = name
        self.schema = params["schema"]
        self.overwrite = params.get("overwrite", False)
        self.override_name = params.get("override_name", None)

    def require_envs(self):
        return {"DB_CONNECTION": "Connect string to postgres database"}

    def require_params(self):
        return {
            "schema": "Schema name where to dump",
        }

    def dump(self, file_name: str) -> None:
        # Dump the file to postgres
        log.info(f"Dumping {file_name} to postgres")
        conn = psycopg2.connect(os.environ["DB_CONNECTION"])
        log.info(f"Connected to the db")
        table_name = self.override_name if self.override_name else self.name
        if table_name != self.name:
            log.info(f"Overriding table name to {table_name}")
        create_schema_if_not_exists(conn, self.schema)
        create_table_if_not_exists(conn, self.schema, table_name, COLUMNS)

        cur = conn.cursor()
        # Truncate the table if reload is set to True
        if self.overwrite:
            cur.execute(f"TRUNCATE TABLE {self.schema}.{table_name}")
            log.info(f"Truncated {self.schema}.{table_name}")
        # Open your CSV file
        with open(file_name, "r") as f:
            # Execute COPY command
            cur.copy_expert(f"COPY {self.schema}.{table_name} FROM STDIN WITH CSV", f)
        log.info(f"Dumped {file_name} to postgres")
        conn.commit()
        cur.close()
        conn.close()
