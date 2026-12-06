# Student Management System

A small but complete web app to manage students, courses and enrollments, built with **Flask** and **SQLite**. Dark-themed UI, flash messages, foreign keys, and a tested codebase.

## Screenshots

![Students](screenshots/students.png)

![Enrollments](screenshots/enroll.png)

![Dashboard](screenshots/dashboard.png)

Responsive from 375px phones to wide desktops:

<img src="screenshots/mobile.png" alt="Mobile view" width="260">

## Features

- Students: add, list, delete (email unique per student)
- Courses: add and list with credit validation (1-10)
- Enrollments: enroll a student in a course; duplicates rejected; grades column ready
- Dashboard with live counts
- SQLite schema with foreign keys and cascade deletes
- Server-side validation with user-friendly flash messages
- Unit tests covering every route and the validation rules

## Requirements

```bash
pip install -r requirements.txt
```

## Run

```bash
python run.py
```

Then open http://127.0.0.1:5000

The database file `students.db` is created automatically on first run.

## Project structure

```
app/
├── __init__.py        # application factory + schema
├── routes.py          # students / courses / enrollments routes
└── templates/         # base, index, students, courses, enroll
tests/
└── test_app.py        # 7 tests using Flask's test client
run.py                   # dev entry point
```

## Tests

```bash
python tests/test_app.py
```

Uses a temporary database per test run; nothing touches your real data.

## Notes

- Set the `SECRET_KEY` environment variable in production (a dev default is included).
- Grades are stored (`enrollments.grade`) but not editable in the UI yet: a good next issue.
