import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent.parent / "taskflow.db"

class TaskDatabase:
    def __init__(self, path=DB_PATH):
        self.path = str(path)
        self.initialize()

    def connect(self):
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        return con

    def initialize(self):
        with self.connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    priority TEXT NOT NULL DEFAULT 'Medium',
                    due_date TEXT DEFAULT '',
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
            """)

    def all(self, search="", status="All", priority="All"):
        sql = "SELECT * FROM tasks WHERE (title LIKE ? OR description LIKE ?)"
        params = [f"%{search}%", f"%{search}%"]
        if status == "Active":
            sql += " AND completed=0"
        elif status == "Completed":
            sql += " AND completed=1"
        if priority != "All":
            sql += " AND priority=?"
            params.append(priority)
        sql += """ ORDER BY completed ASC,
                   CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
                   CASE WHEN due_date='' THEN 1 ELSE 0 END, due_date ASC, id DESC"""
        with self.connect() as con:
            return con.execute(sql, params).fetchall()

    def add(self, title, description, priority, due_date):
        with self.connect() as con:
            con.execute(
                "INSERT INTO tasks(title,description,priority,due_date,created_at) VALUES(?,?,?,?,?)",
                (title, description, priority, due_date, datetime.now().isoformat(timespec="seconds"))
            )

    def update(self, task_id, title, description, priority, due_date):
        with self.connect() as con:
            con.execute(
                "UPDATE tasks SET title=?,description=?,priority=?,due_date=? WHERE id=?",
                (title, description, priority, due_date, task_id)
            )

    def delete(self, task_id):
        with self.connect() as con:
            con.execute("DELETE FROM tasks WHERE id=?", (task_id,))

    def set_completed(self, task_id, completed):
        with self.connect() as con:
            con.execute("UPDATE tasks SET completed=? WHERE id=?", (int(completed), task_id))

    def counts(self):
        with self.connect() as con:
            row = con.execute("""
                SELECT COUNT(*) total,
                       SUM(CASE WHEN completed=0 THEN 1 ELSE 0 END) active,
                       SUM(CASE WHEN completed=1 THEN 1 ELSE 0 END) completed
                FROM tasks
            """).fetchone()
        return {k: (row[k] or 0) for k in ("total", "active", "completed")}

    def due_soon(self):
        today = datetime.now().date().isoformat()
        with self.connect() as con:
            return con.execute("""
                SELECT * FROM tasks
                WHERE completed=0 AND due_date<>'' AND due_date<=?
                ORDER BY due_date
            """, (today,)).fetchall()
