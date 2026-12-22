import os
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)

# Connect to the database. Details come from environment variables.
def get_db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        dbname=os.environ.get("DB_NAME", "notes"),
        user=os.environ.get("DB_USER", "notes"),
        password=os.environ.get("DB_PASSWORD", "notes"),
    )

# Create the notes table if it doesn't exist yet
def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, text TEXT NOT NULL)")
    conn.commit()
    conn.close()

# Health check: "is the app alive?"
@app.get("/health")
def health():
    return {"status": "ok"}

# Get all notes
@app.get("/notes")
def list_notes():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, text FROM notes ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return jsonify([{"id": r[0], "text": r[1]} for r in rows])

# Add a new note    
@app.post("/notes")
def add_note():
    text = request.json.get("text")
    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO notes (text) VALUES (%s) RETURNING id", (text,))
    new_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return {"id": new_id, "text": text}, 201

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)