from config.settings import DEFAULT_USER_ID
from memory.db import query


def remember(key, value, category="general"):
    query(
        "INSERT INTO memories (user_id, memory_key, memory_value, category) "
        "VALUES (%s,%s,%s,%s)",
        (DEFAULT_USER_ID, key.lower(), value, category),
    )


def recall(key):
    rows = query(
        "SELECT memory_value FROM memories "
        "WHERE user_id=%s AND memory_key=%s "
        "ORDER BY created_at DESC, id DESC LIMIT 1",
        (DEFAULT_USER_ID, key.lower()),
        fetch=True,
    )
    return rows[0][0] if rows else None


def all_memories(limit=50):
    """Latest value for each key, as (key, value) pairs."""
    return query(
        "SELECT memory_key, memory_value FROM ("
        " SELECT DISTINCT ON (memory_key) memory_key, memory_value, created_at"
        " FROM memories WHERE user_id=%s"
        " ORDER BY memory_key, created_at DESC, id DESC"
        ") latest ORDER BY created_at DESC LIMIT %s",
        (DEFAULT_USER_ID, limit),
        fetch=True,
    )


def forget(key):
    query(
        "DELETE FROM memories WHERE user_id=%s AND memory_key=%s",
        (DEFAULT_USER_ID, key.lower()),
    )
