from django.test import TestCase


from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import User
from apps.shuttle.models import Shuttle


class ShuttleTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="shuttle_test",
            password="Shuttle@2026!",
            role=User.Role.TECHNICIAN
        )

        Shuttle.objects.create(
            shuttle_id="SHUTTLE-001",
            status=Shuttle.Status.IDLE,
            battery_level=100
        )

    def test_authenticated_user_can_view_shuttle_status(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/shuttle/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["shuttle_id"], "SHUTTLE-001")
        self.assertEqual(response.data["status"], "IDLE")
        self.assertEqual(response.data["battery_level"], 100)

    def test_unauthenticated_user_cannot_view_shuttle_status(self):
        response = self.client.get("/api/v1/shuttle/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

