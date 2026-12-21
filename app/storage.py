import sqlite3
from pathlib import Path
from .config import settings

def connect():
    path = Path(settings.database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id, id)")
    return db

def add_message(chat_id: str, role: str, content: str):
    with connect() as db:
        db.execute("INSERT INTO messages(chat_id, role, content) VALUES (?, ?, ?)", (chat_id, role, content))

def history(chat_id: str, limit: int = 12):
    with connect() as db:
        rows = db.execute("SELECT role, content FROM messages WHERE chat_id=? ORDER BY id DESC LIMIT ?", (chat_id, limit)).fetchall()
    return [{"role": role, "content": content} for role, content in reversed(rows)]

def seen(message_id: str) -> bool:
    with connect() as db:
        return db.execute("SELECT 1 FROM messages WHERE content=? AND role='__event_id__' LIMIT 1", (message_id,)).fetchone() is not None

def mark_seen(message_id: str):
    add_message("__events__", "__event_id__", message_id)
