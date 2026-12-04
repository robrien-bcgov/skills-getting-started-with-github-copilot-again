import copy
import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.original_activities = copy.deepcopy(activities)
        self.participants = activities["Chess Club"]["participants"][:]

    def tearDown(self):
        activities.clear()
        activities.update(copy.deepcopy(self.original_activities))
        self.client.close()

    def test_unregister_removes_only_the_selected_student(self):
        # Arrange
        email = self.participants[0]

        # Act
        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": email}
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(email, activities["Chess Club"]["participants"])
        self.assertEqual(activities["Chess Club"]["participants"], self.participants[1:])
        self.assertEqual(
            response.json()["spots_left"],
            activities["Chess Club"]["max_participants"] - len(self.participants) + 1,
        )

    def test_unregister_unknown_activity(self):
        # Arrange
        # No additional setup is required.

        # Act
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "student@example.com"}
        )

        # Assert
        self.assertEqual(response.status_code, 404)

    def test_unregister_student_not_signed_up(self):
        # Arrange
        email = "missing@example.com"

        # Act
        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": email}
        )

        # Assert
        self.assertEqual(response.status_code, 404)
        self.assertEqual(activities["Chess Club"]["participants"], self.participants)

    def test_unregister_removes_existing_duplicate_entries(self):
        # Arrange
        email = self.participants[0]
        activities["Chess Club"]["participants"].append(email)

        # Act
        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": email}
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(email, activities["Chess Club"]["participants"])
        self.assertEqual(activities["Chess Club"]["participants"], self.participants[1:])
