import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.participants = activities["Chess Club"]["participants"][:]

    def tearDown(self):
        activities["Chess Club"]["participants"][:] = self.participants
        self.client.close()

    def test_unregister_removes_only_the_selected_student(self):
        email = self.participants[0]
        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": email}
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(email, activities["Chess Club"]["participants"])
        self.assertEqual(activities["Chess Club"]["participants"], self.participants[1:])
        self.assertEqual(
            response.json()["spots_left"],
            activities["Chess Club"]["max_participants"] - len(self.participants) + 1,
        )

    def test_unregister_unknown_activity(self):
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "student@example.com"}
        )
        self.assertEqual(response.status_code, 404)

    def test_unregister_student_not_signed_up(self):
        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": "missing@example.com"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(activities["Chess Club"]["participants"], self.participants)

    def test_unregister_removes_existing_duplicate_entries(self):
        email = self.participants[0]
        activities["Chess Club"]["participants"].append(email)

        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": email}
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(email, activities["Chess Club"]["participants"])
        self.assertEqual(activities["Chess Club"]["participants"], self.participants[1:])
