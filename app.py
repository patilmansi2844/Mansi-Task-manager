import os
import sqlite3
from contextlib import closing

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("TASKS_DB", os.path.join(BASE_DIR, "tasks.db"))
ID_RULE = "/tasks/<int(max=9223372036854775807):task_id>"

app = Flask(__name__)


def query(sql, params=()):
    """Run one statement, commit it, and return (rows, cursor)."""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        conn.row_factory = sqlite3.Row
        with conn:
            cur = conn.execute(sql, params)
            return cur.fetchall(), cur


def init_db():
    query("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        completed INTEGER NOT NULL DEFAULT 0)""")


def to_task(row):
    return {"id": row["id"], "title": row["title"], "completed": bool(row["completed"])}


def find_task(task_id):
    rows, _ = query("SELECT * FROM tasks WHERE id = ?", (task_id,))
    return to_task(rows[0]) if rows else None


def error(message, status):
    return jsonify({"error": message}), status


def clean_title(value):
    """Return the trimmed title, or None if it is not a non-blank string."""
    if not isinstance(value, str):
        return None
    return value.strip() or None


@app.get("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/tasks")
def list_tasks():
    rows, _ = query("SELECT * FROM tasks ORDER BY id")
    return jsonify([to_task(r) for r in rows])


@app.post("/tasks")
def create_task():
    data = request.get_json(silent=True)
    title = clean_title(data.get("title")) if isinstance(data, dict) else None
    if title is None:
        return error("Title is required and cannot be blank", 400)
    _, cur = query("INSERT INTO tasks (title) VALUES (?)", (title,))
    return jsonify(find_task(cur.lastrowid)), 201


@app.patch(ID_RULE)
def update_task(task_id):
    task = find_task(task_id)
    if task is None:
        return error("Task not found", 404)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not ({"title", "completed"} & data.keys()):
        return error("Send 'title' and/or 'completed' as JSON", 400)
    if "title" in data:
        task["title"] = clean_title(data["title"])
        if task["title"] is None:
            return error("Title cannot be blank", 400)
    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return error("'completed' must be true or false", 400)
        task["completed"] = data["completed"]
    query("UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
          (task["title"], int(task["completed"]), task_id))
    return jsonify(task)


@app.delete(ID_RULE)
def delete_task(task_id):
    _, cur = query("DELETE FROM tasks WHERE id = ?", (task_id,))
    if cur.rowcount == 0:
        return error("Task not found", 404)
    return "", 204


@app.errorhandler(404)
def not_found(_):
    return error("Not found", 404)


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)))
