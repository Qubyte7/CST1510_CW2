import sqlite3

def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user',
            totp_secret   TEXT
        )
    """)
    try:
        cur.execute("ALTER TABLE users ADD COLUMN totp_secret TEXT")
    except sqlite3.OperationalError:
        pass  # column already exists
    
    try:
        cur.execute("ALTER TABLE users ADD COLUMN session_token TEXT")
        
    except sqlite3.OperationalError:
        pass

    conn.commit()
    
    
def ai_chat_history(conn):
    """ Create a table for recording history with ai conversation"""
    cur = conn.cursor()
    cur.execute ("""
                 CREATE TABLE IF NOT EXISTS ai_chat_history (
                     id INTEGER PRIMARY KEY AUTOINCREMENT,
                     username TEXT NOT NULL,
                     role TEXT NOT NULL,
                     content TEXT NO NULL
                 )
                 """)
    conn.commit()