"""Flask application factory for the student management system."""

import os
import re
import secrets
import sqlite3

from flask import Flask, abort, g, render_template, request, session

SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    enrolled_on TEXT NOT NULL DEFAULT (date('now'))
);
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    credits INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 10)
);
CREATE TABLE IF NOT EXISTS enrollments (
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
    grade REAL,
    PRIMARY KEY (student_id, course_id)
);
"""


def create_app(db_path=None, csrf=True):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["DATABASE"] = db_path or os.path.join(
        os.path.dirname(__file__), "..", "students.db"
    )

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db

    @app.teardown_appcontext
    def close_db(exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        conn = sqlite3.connect(app.config["DATABASE"])
        conn.executescript(SCHEMA)
        conn.close()

    app.get_db = get_db
    with app.app_context():
        init_db()

    app.config["CSRF"] = csrf

    @app.before_request
    def csrf_protect():
        if app.config["CSRF"] and request.method == "POST":
            sent = request.form.get("csrf_token", "")
            if not sent or not secrets.compare_digest(sent, session.get("csrf_token", "")):
                abort(400, "Invalid or missing form token. Reload the page and try again.")

    @app.context_processor
    def inject_csrf():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return {"csrf_token": session["csrf_token"]}

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(500)
    def handle_error(err):
        code = getattr(err, "code", 500)
        msg = {404: "That page does not exist.", 500: "Something went wrong on our side."}.get(
            code, getattr(err, "description", "Bad request."))
        return render_template("error.html", code=code, message=msg), code

    from . import routes

    routes.register(app, get_db)
    return app
