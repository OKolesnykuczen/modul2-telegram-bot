
import sqlite3
from datetime import datetime


DB_NAME = "assistant.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            first_name TEXT,
            state TEXT DEFAULT 'idle',
            current_quest TEXT,
            current_riddle_question TEXT,
            current_riddle_answer TEXT,
            completed_quests INTEGER DEFAULT 0,
            solved_riddles INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            item TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quest_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            quest_text TEXT,
            completed_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def get_or_create_user(user_id, first_name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE user_id = ?",
        (user_id,)
    )

    user = cursor.fetchone()

    if user is None:
        cursor.execute(
            "INSERT INTO users (user_id, first_name) VALUES (?, ?)",
            (user_id, first_name)
        )
        conn.commit()

        cursor.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,)
        )
        user = cursor.fetchone()

    result = dict(user)
    conn.close()
    return result


def update_user(user_id, **fields):
    if not fields:
        return

    allowed_fields = {
        "first_name",
        "state",
        "current_quest",
        "current_riddle_question",
        "current_riddle_answer",
        "completed_quests",
        "solved_riddles"
    }

    for field in fields:
        if field not in allowed_fields:
            raise ValueError(f"Недозволене поле: {field}")

    columns = ", ".join(f"{field} = ?" for field in fields)
    values = list(fields.values())
    values.append(user_id)

    conn = get_connection()
    conn.execute(
        f"UPDATE users SET {columns} WHERE user_id = ?",
        values
    )
    conn.commit()
    conn.close()


def add_inventory_item(user_id, item):
    conn = get_connection()

    conn.execute(
        "INSERT INTO inventory (user_id, item) "
        "SELECT ?, ? WHERE NOT EXISTS "
        "(SELECT 1 FROM inventory WHERE user_id = ? AND item = ?)",
        (user_id, item, user_id, item)
    )

    conn.commit()
    conn.close()


def get_inventory(user_id):
    conn = get_connection()

    cursor = conn.execute(
        "SELECT item FROM inventory WHERE user_id = ?",
        (user_id,)
    )

    items = [row["item"] for row in cursor.fetchall()]

    conn.close()
    return items


def add_quest_history(user_id, quest_text):
    conn = get_connection()

    completed_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    conn.execute(
        "INSERT INTO quest_history "
        "(user_id, quest_text, completed_at) VALUES (?, ?, ?)",
        (user_id, quest_text, completed_at)
    )

    conn.commit()
    conn.close()


def get_quest_history(user_id):
    conn = get_connection()

    cursor = conn.execute(
        "SELECT quest_text, completed_at FROM quest_history "
        "WHERE user_id = ? ORDER BY completed_at DESC",
        (user_id,)
    )

    history = [dict(row) for row in cursor.fetchall()]

    conn.close()
    return history
