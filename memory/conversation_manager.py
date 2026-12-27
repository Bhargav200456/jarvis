from config.settings import DEFAULT_USER_ID
from memory.db import query
from utils.constants import HISTORY_LIMIT


def save_message(role, content):
    """role is 'user' or 'model'."""
    query(
        "INSERT INTO messages (user_id, role, content) VALUES (%s,%s,%s)",
        (DEFAULT_USER_ID, role, content),
    )


def get_history(limit=HISTORY_LIMIT):
    """Most recent messages as (role, content), oldest first."""
    rows = query(
        "SELECT role, content FROM messages WHERE user_id=%s "
        "ORDER BY id DESC LIMIT %s",
        (DEFAULT_USER_ID, limit),
        fetch=True,
    )
    return rows[::-1]
