import os
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
DB = "notes.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL)")
    return conn


@app.route("/")
def home():
    return jsonify(status="ok", app="devsecops-demo")


@app.route("/notes", methods=["GET"])
def list_notes():
    conn = get_db()
    rows = conn.execute("SELECT id, text FROM notes").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify(error="text is required"), 400
    conn = get_db()
    conn.execute("INSERT INTO notes (text) VALUES (?)", (text,))
    conn.commit()
    conn.close()
    return jsonify(status="created"), 201

@app.route("/search")
def search():
    q = request.args.get("q", "")
    conn = get_db()
      rows = conn.execute(
        "SELECT id, text FROM notes WHERE text LIKE ?", ("%" + q + "%",)
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])
if __name__ == "__main__":
    host = os.environ.get("APP_HOST", "127.0.0.1")
    app.run(host=host, port=5000)
