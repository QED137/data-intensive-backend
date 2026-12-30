import os
from pathlib import Path

from psycopg_pool import ConnectionPool

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://lab:lab@localhost:5433/lab"
)

pool = ConnectionPool(DATABASE_URL, min_size=20, max_size=20, open=False)


def create_tables() -> None:
    schema = Path(__file__).with_name("schema.sql").read_text()
    with pool.connection() as conn:
        conn.execute(schema)
