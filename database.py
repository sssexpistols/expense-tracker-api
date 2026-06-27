"""
database.py — Conexión y esquema SQLite para Tracker de Gastos
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "gastos.db"


def init_db() -> None:
    """Crea las tablas si no existen."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS gastos (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            descripcion   TEXT    NOT NULL,
            monto         REAL    NOT NULL,
            categoria     TEXT    NOT NULL DEFAULT 'General',
            fecha         TEXT    NOT NULL DEFAULT (date('now', 'localtime')),
            created_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
    """)
    conn.commit()
    conn.close()


def get_db() -> sqlite3.Connection:
    """Devuelve una conexión con row_factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn
