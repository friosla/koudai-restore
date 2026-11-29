"""Transactions are scoped to one original-client request."""
import sqlite3
from contextlib import contextmanager


class Save:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.transaction() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS accounts (user TEXT PRIMARY KEY, password TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS roles (
                    user TEXT REFERENCES accounts, slot INTEGER CHECK(slot BETWEEN 1 AND 3),
                    name TEXT NOT NULL, sprite INTEGER NOT NULL, scene TEXT DEFAULT 'field',
                    x INTEGER DEFAULT 7, y INTEGER DEFAULT 10, quest INTEGER DEFAULT 0,
                    xp INTEGER DEFAULT 0, PRIMARY KEY(user,slot), UNIQUE(user,name)
                );
            """)

    @contextmanager
    def transaction(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                db.execute('PRAGMA foreign_keys=ON')
                db.execute('BEGIN IMMEDIATE')
                yield db
        finally:
            db.close()
