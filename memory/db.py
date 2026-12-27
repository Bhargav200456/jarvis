"""PostgreSQL connection. Run `python -m memory.db` once to set up."""

import psycopg2
from psycopg2 import sql

from config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS memories (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    memory_key TEXT NOT NULL,
    memory_value TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'general',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS memories_lookup
    ON memories (user_id, memory_key, created_at DESC);
CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    user_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

_connection = None


def _connect(database):
    host = settings.DB_HOST
    # "localhost" tries IPv6 first on Windows, which can stall.
    if host == "localhost":
        host = "127.0.0.1"

    return psycopg2.connect(
        host=host,
        port=settings.DB_PORT,
        database=database,
        user=settings.DB_USER,
        password=settings.DB_PASSWORD,
        connect_timeout=3,
    )


def get_connection():
    """Return one shared connection, reconnecting if it was closed."""
    global _connection

    if _connection is None or _connection.closed:
        _connection = _connect(settings.DB_NAME)
        _connection.autocommit = True

    return _connection


def query(statement, params=(), fetch=False):
    global _connection

    try:
        with get_connection().cursor() as cur:
            cur.execute(statement, params)
            return cur.fetchall() if fetch else None
    except (psycopg2.OperationalError, psycopg2.InterfaceError):
        _connection = None
        raise


def init_db():
    """Create the database (if missing) and its tables."""
    server = _connect("postgres")
    server.autocommit = True

    with server.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname=%s",
            (settings.DB_NAME,),
        )
        if not cur.fetchone():
            cur.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(settings.DB_NAME)
                )
            )

    server.close()
    query(SCHEMA)


if __name__ == "__main__":
    init_db()
    print(f"Database '{settings.DB_NAME}' is ready.")
