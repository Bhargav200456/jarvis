from memory.db import get_connection

from config.settings import (
    DEFAULT_USER_ID
)


def remember(
    key,
    value,
    category="general"
):

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO memories
        (
            user_id,
            memory_key,
            memory_value,
            category
        )
        VALUES
        (%s,%s,%s,%s)
        """,
        (
            DEFAULT_USER_ID,
            key,
            value,
            category
        )
    )

    conn.commit()

    cur.close()
    conn.close()


def recall(key):

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT memory_value
        FROM memories
        WHERE user_id=%s
        AND memory_key=%s
        ORDER BY created_at DESC
        LIMIT 1
        """,
        (
            DEFAULT_USER_ID,
            key
        )
    )

    row = cur.fetchone()

    cur.close()
    conn.close()

    if row:
        return row[0]

    return None