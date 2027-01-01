import os 
from flask import Flask , jsonify , request
import psycopg2
import dotenv

app = Flask(__name__)

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "appdb"),
        user=os.getenv("DB_USER", "appuser"),
        password=os.getenv("DB_PASSWORD", "password"),
        port=os.getenv("DB_PORT", "5432")
    )

@app.route("/")
def home():
    return jsonify ({
        "application": "Simple Notes Management System",
        "status": "running",
        "version": "1.0"
    })

@app.route("/health")
def health():
    return jsonify({"status":"healthy"}) , 200

@app.route("/ready")
def readiness():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

        return jsonify({
            "status": "ready",
            "database": "connected"
        }), 200

    except Exception:
        app.logger.exception("Database readiness check failed")
        return jsonify({
            "status": "not ready",
            "database": "unavailable"
        }), 503



# List all notes.

# Create a note.
@app.route("/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    content = data.get("content", "")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "A non-empty title is required"}), 400

    if not isinstance(content, str):
        return jsonify({"error": "Content must be text"}), 400

    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO notesdb (title, content)
                    VALUES (%s, %s)
                    RETURNING id, title, content, created_at
                    """,
                    (title.strip(), content)
                )
                note = cursor.fetchone()

        return jsonify(note), 201

    except Exception:
        app.logger.exception("Could not create note")
        return jsonify({"error": "Database operation failed"}), 503


# List all notes.
@app.route("/notes", methods=["GET"])
def get_notes():
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, title, content, created_at
                    FROM notesdb
                    ORDER BY id
                    """
                )
                notes = cursor.fetchall()

        return jsonify(notes), 200

    except Exception:
        app.logger.exception("Could not retrieve notes")
        return jsonify({"error": "Database operation failed"}), 503


# Retrieve one note.
@app.route("/notes/<int:note_id>", methods=["GET"])
def get_note(note_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, title, content, created_at
                    FROM notesdb
                    WHERE id = %s
                    """,
                    (note_id,)
                )
                note = cursor.fetchone()

        if note is None:
            return jsonify({"error": "Note not found"}), 404

        return jsonify(note), 200

    except Exception:
        app.logger.exception("Could not retrieve note")
        return jsonify({"error": "Database operation failed"}), 503


# Update a note.
@app.route("/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    content = data.get("content")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "A non-empty title is required"}), 400

    if not isinstance(content, str):
        return jsonify({"error": "Content must be text"}), 400

    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE notes
                    SET title = %s, content = %s
                    WHERE id = %s
                    RETURNING id, title, content, created_at
                    """,
                    (title.strip(), content, note_id)
                )
                note = cursor.fetchone()

        if note is None:
            return jsonify({"error": "Note not found"}), 404

        return jsonify(note), 200

    except Exception:
        app.logger.exception("Could not update note")
        return jsonify({"error": "Database operation failed"}), 503


# Delete a note.
@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM notes WHERE id = %s RETURNING id",
                    (note_id,)
                )
                result = cursor.fetchone()

        if result is None:
            return jsonify({"error": "Note not found"}), 404

        return jsonify({
            "message": "Note deleted",
            "id": result[0]
        }), 200

    except Exception:
        app.logger.exception("Could not delete note")
        return jsonify({"error": "Database operation failed"}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
