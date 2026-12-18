import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


def connect():
    return psycopg.connect(
        os.environ["MAS_DATABASE_URL"],
        row_factory=dict_row,
        options="-c timezone=UTC",
    )


def database():
    with connect() as connection:
        yield connection


def initialize():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with connect() as connection:
        connection.execute(schema)
