import sys
import logging
import psycopg2
from dumpers.dumper import Dumper


def create_schema_if_not_exists(conn: psycopg2.connect, schema: str):
    cur = conn.cursor()
    cur.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    conn.commit()
    cur.close()


def create_table_if_not_exists(conn: psycopg2.connect, schema: str, table: str, columns):
    cur = conn.cursor()
    cur.execute(f"CREATE TABLE IF NOT EXISTS {schema}.{table} ({', '.join(columns)})")
    conn.commit()
    cur.close()
