"""
TaskFlow - petite application de gestion de taches.
API REST + page web, base de donnees SQLite.
"""
import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request


def create_app(database_path=None):
    app = Flask(__name__)

    # Le chemin de la base vient d'une variable d'environnement (utile pour Docker/Kubernetes)
    app.config["DATABASE"] = database_path or os.environ.get("DATABASE_PATH", "tasks.db")

    # ---------- Base de donnees ----------

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(error):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        db.commit()
        db.close()

    init_db()

    def task_to_dict(row):
        return {"id": row["id"], "title": row["title"], "done": bool(row["done"])}

    # ---------- Routes ----------

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/health")
    def health():
        # Utilise par Kubernetes pour savoir si l'app est vivante
        return jsonify({"status": "ok"})

    @app.route("/api/tasks", methods=["GET"])
    def list_tasks():
        rows = get_db().execute("SELECT * FROM tasks ORDER BY id").fetchall()
        return jsonify([task_to_dict(r) for r in rows])

    @app.route("/api/tasks", methods=["POST"])
    def create_task():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()

        # Validation de l'entree (securite : on ne fait jamais confiance a l'utilisateur)
        if not title:
            return jsonify({"error": "Le titre est obligatoire"}), 400
        if len(title) > 200:
            return jsonify({"error": "Le titre est trop long (200 max)"}), 400

        db = get_db()
        # Requete parametree (?) : protege contre les injections SQL
        cursor = db.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        db.commit()
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return jsonify(task_to_dict(row)), 201

    @app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
    def toggle_task(task_id):
        db = get_db()
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if row is None:
            return jsonify({"error": "Tache introuvable"}), 404
        db.execute("UPDATE tasks SET done = ? WHERE id = ?", (0 if row["done"] else 1, task_id))
        db.commit()
        row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return jsonify(task_to_dict(row))

    @app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
    def delete_task(task_id):
        db = get_db()
        cursor = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        db.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Tache introuvable"}), 404
        return "", 204

    return app


if __name__ == "__main__":
    # Mode developpement uniquement (en production on utilisera gunicorn)
    create_app().run(host="127.0.0.1", port=5000, debug=False)
