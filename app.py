import os
import psycopg2
from flask import Flask, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS todos (
            id    SERIAL PRIMARY KEY,
            title TEXT NOT NULL
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def home():
    return jsonify({"msg": "ok"})

@app.route("/todos", methods=["GET"])
def get_todos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title FROM todos ORDER BY id;")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    todos = [{"id": row[0], "title": row[1]} for row in rows]
    return jsonify(todos)

@app.route("/todos", methods=["POST"])
def create_todo():
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "El campo 'title' es obligatorio"}), 400
    title = data["title"].strip()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO todos (title) VALUES (%s) RETURNING id;", (title,))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"id": new_id, "title": title}), 201

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)