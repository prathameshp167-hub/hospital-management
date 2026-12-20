import os
import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "db.sqlite")

app = Flask(__name__)


def init_db():
    """Delete db.sqlite if it exists, then create it again."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE patients (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            name       TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
    """)
    conn.commit()
    conn.close()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# READ
@app.route("/")
def index():
    patients = get_db().execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    return render_template("index.html", patients=patients)


# CREATE
@app.route("/save", methods=["POST"])
def save():
    name = request.form.get("name", "").strip()
    if name:
        db = get_db()
        db.execute("INSERT INTO patients (name) VALUES (?)", (name,))
        db.commit()
    return redirect(url_for("index"))


# UPDATE
@app.route("/update/<int:patient_id>", methods=["POST"])
def update(patient_id):
    name = request.form.get("name", "").strip()
    if name:
        db = get_db()
        db.execute("UPDATE patients SET name = ? WHERE id = ?", (name, patient_id))
        db.commit()
    return redirect(url_for("index"))


# DELETE
@app.route("/delete/<int:patient_id>", methods=["POST"])
def delete(patient_id):
    db = get_db()
    db.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, use_reloader=False)