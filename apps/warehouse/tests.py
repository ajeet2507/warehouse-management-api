from django.test import TestCase
from django.core.management import call_command
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch
import os

from apps.accounts.models import User
from apps.warehouse.models import Location
from apps.inventory.models import Pallet
from apps.shuttle.models import Shuttle


class WarehouseLocationTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="warehouse_test",
            password="Warehouse@2026Secure!",
            role=User.Role.TECHNICIAN
        )

        for row in range(1, 6):
            for column in ["A", "B", "C", "D", "E"]:
                code = f"{column}{row}"

                Location.objects.create(
                    code=code,
                    row_number=row,
                    column_letter=column,
                    location_type=(
                        Location.LocationType.TRANSFER
                        if code == "A1"
                        else Location.LocationType.STORAGE
                    )
                )

    def test_authenticated_user_can_view_locations(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/warehouse/locations/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 25)

    def test_unauthenticated_user_cannot_view_locations(self):
        response = self.client.get("/api/v1/warehouse/locations/")

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_a1_is_transfer_point(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/warehouse/locations/")

        location_a1 = next(
            location for location in response.data
            if location["code"] == "A1"
        )

        self.assertEqual(
            location_a1["location_type"],
            Location.LocationType.TRANSFER
        )

    def test_occupied_location_returns_pallet_details(self):
        location = Location.objects.get(code="B2")

        Pallet.objects.create(
            pallet_number="TEST-PALLET-101",
            barcode="TEST-BARCODE-101",
            product_name="Laptop",
            quantity=10,
            location=location,
            is_active=True
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/warehouse/locations/")

        location_b2 = next(
            location for location in response.data
            if location["code"] == "B2"
        )

        self.assertTrue(location_b2["is_occupied"])
        self.assertEqual(
            location_b2["pallet"]["pallet_number"],
            "TEST-PALLET-101"
        )

    def test_seed_demo_reuses_existing_shuttle_without_changing_it(self):
        existing = Shuttle.objects.create(
            shuttle_id="PRODUCTION-SHUTTLE",
            status=Shuttle.Status.BUSY,
            battery_level=73,
            current_task="Preserve this task",
            is_charging=True,
        )

        env = {
            "EVAL_ADMIN_PASSWORD": "Admin@2026Secure!",
            "EVAL_AUDITOR_PASSWORD": "Auditor@2026Secure!",
            "EVAL_TECHNICIAN_PASSWORD": "Technician@2026Secure!",
        }

        with patch.dict(os.environ, env, clear=False):
            call_command("seed_demo")

        existing.refresh_from_db()
        self.assertEqual(Shuttle.objects.count(), 1)
        self.assertEqual(existing.shuttle_id, "PRODUCTION-SHUTTLE")
        self.assertEqual(existing.status, Shuttle.Status.BUSY)
        self.assertEqual(existing.battery_level, 73)
        self.assertEqual(existing.current_task, "Preserve this task")
        self.assertTrue(existing.is_charging)
