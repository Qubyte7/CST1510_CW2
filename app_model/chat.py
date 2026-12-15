def save_chat_message(conn, username, role, message):
    """Save a single chat message to the database."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO ai_chat_history (username, role, content) VALUES (?, ?, ?)",
        (username, role, message),
    )
    conn.commit()


def get_chat_history(conn, username):
    """Load all chat messages for a user in chronological order."""
    cur = conn.cursor()
    cur.execute(
        "SELECT role, content FROM ai_chat_history WHERE username = ? ORDER BY id ASC",
        (username,),
    )
    rows = cur.fetchall()
    return [{"role": row[0], "content": row[1]} for row in rows]


def clear_chat_history(conn, username):
    """Delete all saved chat messages for a user."""
    cur = conn.cursor()
    cur.execute("DELETE FROM ai_chat_history WHERE username = ?", (username,))
    conn.commit()