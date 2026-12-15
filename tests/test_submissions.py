import os
import tempfile
import unittest

from app import storage
from app.server import app


class TestAssignmentSubmission(unittest.TestCase):
    """Exercises the real API with an isolated temporary storage file."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._original_file = storage.STORAGE_FILE
        storage.STORAGE_FILE = os.path.join(self._tmp.name, "submissions.json")
        self.client = app.test_client()

    def tearDown(self):
        storage.STORAGE_FILE = self._original_file
        self._tmp.cleanup()

    def _payload(self, **overrides):
        data = {
            "name": "Hasnain Ahmad",
            "regNumber": "FA23-BSE-035",
            "title": "DevOps Assignment 3",
            "url": "https://github.com/Hsnain035/fa23-bse-035-devops-assignment-3",
        }
        data.update(overrides)
        return data

    def test_complete_valid_submission_is_saved(self):
        response = self.client.post("/api/submissions", json=self._payload())
        self.assertEqual(response.status_code, 201)
        saved = self.client.get("/api/submissions").get_json()
        self.assertEqual(len(saved), 1)
        self.assertEqual(saved[0]["regNumber"], "FA23-BSE-035")

    def test_missing_registration_number_is_rejected(self):	
        response = self.client.post("/api/submissions", json=self._payload(regNumber=""))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get("/api/submissions").get_json(), [])

    def test_invalid_submission_url_is_rejected_and_not_saved(self):
        response = self.client.post("/api/submissions", json=self._payload(url="not-a-valid-url"))
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get("/api/submissions").get_json(), [])


if __name__ == "__main__":
    unittest.main()
