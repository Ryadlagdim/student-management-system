"""HTTP routes: students, courses and enrollments."""

import re

from flask import flash, redirect, render_template, request, url_for


def register(app, get_db):
    @app.route("/")
    def index():
        db = get_db()
        stats = {
            "students": db.execute("SELECT COUNT(*) c FROM students").fetchone()["c"],
            "courses": db.execute("SELECT COUNT(*) c FROM courses").fetchone()["c"],
            "enrollments": db.execute("SELECT COUNT(*) c FROM enrollments").fetchone()["c"],
        }
        return render_template("index.html", stats=stats)

    # --- students ------------------------------------------------------
    @app.route("/students")
    def students():
        rows = get_db().execute(
            "SELECT * FROM students ORDER BY last_name, first_name"
        ).fetchall()
        return render_template("students.html", students=rows)

    @app.route("/students", methods=["POST"])
    def add_student():
        form = request.form
        email = form.get("email", "").strip().lower()
        if not form.get("first_name", "").strip() or not email:
            flash("First name and email are required.", "error")
            return redirect(url_for("students"))
        if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("students"))
        if len(form.get("first_name", "")) > 80 or len(form.get("last_name", "")) > 80:
            flash("Names must be 80 characters or fewer.", "error")
            return redirect(url_for("students"))
        try:
            get_db().execute(
                "INSERT INTO students (first_name, last_name, email) VALUES (?, ?, ?)",
                (form["first_name"].strip(), form.get("last_name", "").strip(),
                 form["email"].strip().lower()),
            )
            get_db().commit()
            flash("Student added.", "success")
        except Exception:
            flash("That email is already registered.", "error")
        return redirect(url_for("students"))

    @app.route("/students/<int:student_id>/delete", methods=["POST"])
    def delete_student(student_id):
        get_db().execute("DELETE FROM students WHERE id = ?", (student_id,))
        get_db().commit()
        flash("Student removed.", "success")
        return redirect(url_for("students"))

    # --- courses -------------------------------------------------------
    @app.route("/courses")
    def courses():
        rows = get_db().execute("SELECT * FROM courses ORDER BY code").fetchall()
        return render_template("courses.html", courses=rows)

    @app.route("/courses", methods=["POST"])
    def add_course():
        form = request.form
        try:
            if not form.get("code", "").strip() or not form.get("title", "").strip():
                flash("Course code and title are required.", "error")
                return redirect(url_for("courses"))
            credits = int(form.get("credits", "0"))
            if not (1 <= credits <= 10):
                raise ValueError
            get_db().execute(
                "INSERT INTO courses (code, title, credits) VALUES (?, ?, ?)",
                (form["code"].strip().upper(), form["title"].strip(), credits),
            )
            get_db().commit()
            flash("Course added.", "success")
        except (ValueError, KeyError):
            flash("Credits must be a number between 1 and 10.", "error")
        except Exception:
            flash("That course code already exists.", "error")
        return redirect(url_for("courses"))

    # --- enrollments ---------------------------------------------------
    @app.route("/enroll", methods=["GET", "POST"])
    def enroll():
        db = get_db()
        if request.method == "POST":
            try:
                db.execute(
                    "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
                    (request.form["student_id"], request.form["course_id"]),
                )
                db.commit()
                flash("Enrollment created.", "success")
            except Exception:
                flash("That student is already enrolled in that course.", "error")
            return redirect(url_for("enroll"))
        students = db.execute("SELECT * FROM students ORDER BY last_name").fetchall()
        courses = db.execute("SELECT * FROM courses ORDER BY code").fetchall()
        enrollments = db.execute(
            """SELECT s.first_name, s.last_name, c.code, c.title, e.grade
               FROM enrollments e
               JOIN students s ON s.id = e.student_id
               JOIN courses c ON c.id = e.course_id
               ORDER BY c.code, s.last_name"""
        ).fetchall()
        return render_template(
            "enroll.html", students=students, courses=courses, enrollments=enrollments
        )
