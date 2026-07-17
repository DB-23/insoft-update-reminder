import sqlite3
from contextlib import closing
from datetime import datetime, timezone

import config

_SCHEMA = """
CREATE TABLE IF NOT EXISTS product_state (
    product_key TEXT PRIMARY KEY,
    last_version TEXT,
    updated_at TEXT
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""


def _connect():
    conn = sqlite3.connect(config.DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with closing(_connect()) as conn:
        conn.executescript(_SCHEMA)
        conn.commit()


def get_last_version(product_key: str) -> str | None:
    with closing(_connect()) as conn:
        row = conn.execute(
            "SELECT last_version FROM product_state WHERE product_key = ?",
            (product_key,),
        ).fetchone()
        return row[0] if row else None


def set_last_version(product_key: str, version: str) -> None:
    with closing(_connect()) as conn:
        conn.execute(
            """
            INSERT INTO product_state (product_key, last_version, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(product_key) DO UPDATE SET
                last_version = excluded.last_version,
                updated_at = excluded.updated_at
            """,
            (product_key, version, datetime.now(timezone.utc).isoformat()),
        )
        conn.commit()


def get_setting(key: str, default: str | None = None) -> str | None:
    with closing(_connect()) as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row[0] if row else default


def set_setting(key: str, value: str) -> None:
    with closing(_connect()) as conn:
        conn.execute(
            """
            INSERT INTO settings (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (key, value),
        )
        conn.commit()


MAIL_RECIPIENTS_KEY = "mail_recipients"


def get_mail_recipients() -> list[str]:
    raw = get_setting(MAIL_RECIPIENTS_KEY)
    if raw is None:
        raw = ",".join(config.MAIL_TO_DEFAULT)
        set_setting(MAIL_RECIPIENTS_KEY, raw)
    return [a for a in raw.split(",") if a]


def add_mail_recipient(email: str) -> list[str]:
    current = get_mail_recipients()
    if email.lower() not in (c.lower() for c in current):
        current.append(email)
        set_setting(MAIL_RECIPIENTS_KEY, ",".join(current))
    return current


def remove_mail_recipient(email: str) -> list[str]:
    current = get_mail_recipients()
    remaining = [c for c in current if c.lower() != email.lower()]
    set_setting(MAIL_RECIPIENTS_KEY, ",".join(remaining))
    return remaining
