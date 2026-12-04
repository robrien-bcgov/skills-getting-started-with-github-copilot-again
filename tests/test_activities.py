import copy
import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.original_activities = copy.deepcopy(activities)

    def tearDown(self):
        activities.clear()
        activities.update(copy.deepcopy(self.original_activities))
        self.client.close()

    def test_root_redirects_to_static_index(self):
        # Arrange
        # No additional setup is required.

        # Act
        response = self.client.get("/", follow_redirects=False)

        # Assert
        self.assertEqual(response.status_code, 307)
        self.assertEqual(response.headers["location"], "/static/index.html")

    def test_get_activities_returns_activity_catalog(self):
        # Arrange
        # No additional setup is required.

        # Act
        response = self.client.get("/activities")

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), set(activities))
        self.assertEqual(
            response.json()["Chess Club"]["participants"],
            activities["Chess Club"]["participants"],
        )

    def test_signup_adds_student_to_activity(self):
        # Arrange
        email = "new.student@example.com"

        # Act
        response = self.client.post(
            "/activities/Chess Club/signup",
            params={"email": email},
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertIn(email, activities["Chess Club"]["participants"])
        self.assertEqual(
            response.json(),
            {"message": "Signed up new.student@example.com for Chess Club"},
        )

    def test_signup_rejects_duplicate_student(self):
        # Arrange
        email = activities["Chess Club"]["participants"][0]

        # Act
        response = self.client.post(
            "/activities/Chess Club/signup",
            params={"email": email},
        )

        # Assert
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"detail": "Student already signed up for this activity"},
        )
        self.assertEqual(
            activities["Chess Club"]["participants"].count(email),
            1,
        )

    def test_signup_rejects_unknown_activity(self):
        # Arrange
        # No additional setup is required.

        # Act
        response = self.client.post(
            "/activities/Unknown/signup",
            params={"email": "student@example.com"},
        )

        # Assert
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})
