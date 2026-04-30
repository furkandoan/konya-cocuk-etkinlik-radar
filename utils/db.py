import os
import sqlite3
from datetime import datetime

DB_PATH = "db/radar.db"


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            url TEXT PRIMARY KEY,
            title TEXT,
            source_name TEXT,
            source_type TEXT,
            trust INTEGER,
            weight REAL,
            status TEXT DEFAULT 'new',
            found_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS pages (
            url TEXT PRIMARY KEY,
            page_title TEXT,
            text TEXT,
            read_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS results (
            url TEXT PRIMARY KEY,
            category TEXT,
            score INTEGER,
            reasons TEXT,
            classified_at TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT,
            message TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()


def log(level, message):
    conn = get_db()
    c = conn.cursor()

    c.execute(
        "INSERT INTO logs (level, message, created_at) VALUES (?, ?, ?)",
        (level, message, datetime.now().isoformat())
    )

    conn.commit()
    conn.close()


def log_info(message):
    print(message)


def log_error(message):
    print("ERROR:", message)