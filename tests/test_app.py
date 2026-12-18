import importlib
import unittest

from fastapi.testclient import TestClient


app_module = importlib.import_module("src.app")


class UnregisterEndpointTests(unittest.TestCase):
    def setUp(self):
        self.original_activities = app_module.activities
        app_module.activities = {
            "Chess Club": {
                "participants": ["student@mergington.edu", "other@mergington.edu"]
            }
        }
        self.client = TestClient(app_module.app)

    def tearDown(self):
        self.client.close()
        app_module.activities = self.original_activities

    def test_unregister_removes_student_from_activity(self):
        response = self.client.post(
            "/activities/Chess%20Club/unregister?email=student%40mergington.edu"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Unregistered student@mergington.edu from Chess Club"},
        )
        self.assertEqual(
            app_module.activities["Chess Club"]["participants"],
            ["other@mergington.edu"],
        )

    def test_unregister_returns_not_found_for_unknown_activity(self):
        response = self.client.post(
            "/activities/Unknown/unregister?email=student%40mergington.edu"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unregister_returns_not_found_for_unregistered_student(self):
        response = self.client.post(
            "/activities/Chess%20Club/unregister?email=missing%40mergington.edu"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"],
            "Student is not signed up for this activity",
        )


if __name__ == "__main__":
    unittest.main()
