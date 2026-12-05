import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import create_app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = create_app(db_path=os.path.join(self.tmp.name, "test.db"), csrf=False)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def add_student(self, email="a@b.com"):
        return self.client.post(
            "/students",
            data={"first_name": "Ada", "last_name": "Lovelace", "email": email},
            follow_redirects=True,
        )

    def add_course(self, code="CS101"):
        return self.client.post(
            "/courses",
            data={"code": code, "title": "Intro to CS", "credits": "6"},
            follow_redirects=True,
        )

    def test_index_loads(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Dashboard", resp.data)

    def test_add_and_list_student(self):
        resp = self.add_student()
        self.assertIn(b"Student added", resp.data)
        self.assertIn(b"ada", self.client.get("/students").data.lower())

    def test_duplicate_email_rejected(self):
        self.add_student()
        resp = self.add_student()
        self.assertIn(b"already registered", resp.data)

    def test_missing_fields_rejected(self):
        resp = self.client.post("/students", data={"first_name": ""}, follow_redirects=True)
        self.assertIn(b"required", resp.data)

    def test_add_course_and_bad_credits(self):
        self.assertIn(b"Course added", self.add_course().data)
        resp = self.client.post(
            "/courses",
            data={"code": "XX1", "title": "Bad", "credits": "99"},
            follow_redirects=True,
        )
        self.assertIn(b"between 1 and 10", resp.data)

    def test_enrollment_flow(self):
        self.add_student()
        self.add_course()
        with self.app.app_context():
            db = self.app.get_db()
            sid = db.execute("SELECT id FROM students").fetchone()["id"]
            cid = db.execute("SELECT id FROM courses").fetchone()["id"]
        resp = self.client.post(
            "/enroll", data={"student_id": sid, "course_id": cid}, follow_redirects=True
        )
        self.assertIn(b"Enrollment created", resp.data)
        # Duplicate enrollment is rejected.
        resp = self.client.post(
            "/enroll", data={"student_id": sid, "course_id": cid}, follow_redirects=True
        )
        self.assertIn(b"already enrolled", resp.data)

    def test_delete_student(self):
        self.add_student()
        with self.app.app_context():
            sid = self.app.get_db().execute("SELECT id FROM students").fetchone()["id"]
        resp = self.client.post(f"/students/{sid}/delete", follow_redirects=True)
        self.assertIn(b"Student removed", resp.data)
        self.assertNotIn(b"a@b.com", self.client.get("/students").data)


class CsrfAndErrorTests(unittest.TestCase):
    def test_post_without_token_rejected_and_404_page(self):
        with tempfile.TemporaryDirectory() as d:
            client = create_app(db_path=os.path.join(d, "t.db")).test_client()
            r = client.post("/students", data={"first_name": "A", "email": "a@b.com"})
            self.assertEqual(r.status_code, 400)
            self.assertEqual(client.get("/nope").status_code, 404)
            r = client.post("/students", data={"first_name": "A", "email": "bad"})
            self.assertEqual(r.status_code, 400)


if __name__ == "__main__":
    unittest.main(verbosity=2)
