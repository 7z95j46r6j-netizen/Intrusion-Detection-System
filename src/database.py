#!/usr/bin/env python3
"""
src/database.py — simple AlertDB that stores timestamps in IST (Asia/Kolkata).
Replaces older/buggy database implementation.
"""
import sqlite3
import os
from datetime import datetime
import pytz

DB_PATH = os.path.join(os.path.dirname(__file__), "alerts.db")

class AlertDB:
    def __init__(self, path=DB_PATH):
        first = not os.path.exists(path)
        # ensure dir exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # connect (allow cross-thread use)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        if first:
            self._create_table()

    def _create_table(self):
        cur = self.conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            src TEXT,
            dst TEXT,
            details TEXT,
            timestamp TEXT
        );
        """)
        self.conn.commit()

    def insert_alert(self, type_, src, dst, details):
        """
        Insert alert with timestamp in IST (Asia/Kolkata).
        type_, src, dst, details are strings.
        """
        ist = pytz.timezone("Asia/Kolkata")
        ts = datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO alerts (type, src, dst, details, timestamp) VALUES (?, ?, ?, ?, ?)",
            (type_, src, dst, details, ts)
        )
        self.conn.commit()
        # friendly log for console tools
        print(f"[DB] Logged alert: {type_} {src}->{dst}  ({ts})")

    def fetch_alerts(self, limit=50):
        cur = self.conn.cursor()
        cur.execute(
            "SELECT id, type, src, dst, details, timestamp FROM alerts ORDER BY id DESC LIMIT ?;",
            (limit,)
        )
        return cur.fetchall()

    def close(self):
        try:
            self.conn.close()
        except Exception:
            pass

if __name__ == "__main__":
    # quick smoke test when run directly
    db = AlertDB()
    db.insert_alert("TEST", "127.0.0.1", "127.0.0.1", "test insertion")
    for r in db.fetch_alerts(5):
        print(r)
