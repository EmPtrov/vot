import os
import time

import psycopg
from psycopg.rows import dict_row


def connect():
    """Нова връзка; настройките идват само от environment променливи."""
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "tasks"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,
    )


def init_db(attempts: int = 15):
    """Изчаква базата и създава таблицата. Безопасно при няколко реплики."""
    for attempt in range(1, attempts + 1):
        try:
            with connect() as conn:
                conn.execute("SELECT pg_advisory_xact_lock(1)")
                conn.execute(
                    """CREATE TABLE IF NOT EXISTS tasks (
                        id SERIAL PRIMARY KEY,
                        title TEXT NOT NULL,
                        done BOOLEAN NOT NULL DEFAULT FALSE
                    )"""
                )
            return
        except psycopg.OperationalError:
            if attempt == attempts:
                raise
            time.sleep(2)
