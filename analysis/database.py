"""Load the clean data into SQLite and run the saved SQL queries."""
import sqlite3
from pathlib import Path

import pandas as pd

SQL = Path(__file__).resolve().parent.parent / "sql"


def build_database(path, matches, deliveries):
    connection = sqlite3.connect(path)
    connection.executescript((SQL / "schema.sql").read_text(encoding="utf-8"))
    matches.to_sql("matches", connection, if_exists="append", index=False)
    deliveries.to_sql("deliveries", connection, if_exists="append", index=False)
    connection.commit()
    return connection


def run_query(connection, name):
    sql = (SQL / "queries" / f"{name}.sql").read_text(encoding="utf-8")
    return pd.read_sql_query(sql, connection)
