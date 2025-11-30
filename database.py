import sqlite3
import os

def get_connection():
    db_path = os.path.abspath("workout.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn
