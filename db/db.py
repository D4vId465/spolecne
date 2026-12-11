import sqlite3
from pathlib import Path

from flask import current_app, g

def init_db():
    Path(current_app.root_path).mkdir(parents=True, exist_ok=True)

    schema_db = Path(__file__).resolve().with_name("schema.sql")
    sql = schema_db.read_text(encoding="utf-8")

    db = get_db()
    db.executescript(sql)

def get_db():
    return g.db