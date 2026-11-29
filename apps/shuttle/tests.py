from django.test import TestCase


from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import User
from apps.shuttle.models import Shuttle


class ShuttleTests(APITestCase):

    def setUp(self):
        self.technician = User.objects.create_user(
            username="shuttle_technician",
            password="ShuttleTechnician@2026!",
            role=User.Role.TECHNICIAN
        )
        self.auditor = User.objects.create_user(
            username="shuttle_auditor",
            password="ShuttleAuditor@2026!",
            role=User.Role.AUDITOR
        )
        self.admin = User.objects.create_user(
            username="shuttle_admin",
            password="ShuttleAdmin@2026!",
            role=User.Role.ADMIN
        )

        Shuttle.objects.create(
            shuttle_id="SHUTTLE-001",
            status=Shuttle.Status.IDLE,
            battery_level=100
        )

    def test_authenticated_user_can_view_shuttle_status(self):
        self.client.force_authenticate(user=self.technician)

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

    def test_admin_can_update_shuttle_status(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(
            "/api/v1/shuttle/update/",
            {"status": "BUSY", "battery_level": 75},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        shuttle = Shuttle.objects.get(shuttle_id="SHUTTLE-001")
        self.assertEqual(shuttle.status, Shuttle.Status.BUSY)
        self.assertEqual(shuttle.battery_level, 75)

    def test_technician_cannot_update_shuttle_status(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.patch(
            "/api/v1/shuttle/update/",
            {"status": "BUSY"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_auditor_cannot_update_shuttle_status(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.patch(
            "/api/v1/shuttle/update/",
            {"status": "BUSY"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_update_shuttle_status(self):
        response = self.client.patch(
            "/api/v1/shuttle/update/",
            {"status": "BUSY"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

