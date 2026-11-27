from django.test import TestCase


from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import User
from apps.warehouse.models import Location
from apps.inventory.models import Pallet
from apps.dashboard.models import DailyWarehouseSnapshot


class DashboardTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="dashboard_test",
            password="Dashboard@2026!",
            role=User.Role.AUDITOR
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

    def test_authenticated_user_can_view_summary(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/dashboard/summary/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_locations"], 24)
        self.assertEqual(response.data["occupied_locations"], 0)
        self.assertEqual(response.data["free_locations"], 24)

    def test_occupancy_calculation(self):
        location = Location.objects.get(code="B2")

        Pallet.objects.create(
            pallet_number="DASH-PALLET-101",
            barcode="DASH-BARCODE-101",
            product_name="Laptop",
            quantity=10,
            location=location,
            is_active=True
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/dashboard/summary/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["occupied_locations"], 1)
        self.assertEqual(response.data["free_locations"], 23)
        self.assertAlmostEqual(response.data["occupancy_percentage"], 4.17, places=2)

    def test_history_returns_seven_daily_records(self):
        today = timezone.localdate()

        for index in range(7):
            snapshot_date = today - timedelta(days=6 - index)
            occupied = index + 1

            DailyWarehouseSnapshot.objects.create(
                snapshot_date=snapshot_date,
                total_locations=24,
                occupied_locations=occupied,
                free_locations=24 - occupied
            )

        self.client.force_authenticate(user=self.user)

        response = self.client.get("/api/v1/dashboard/history/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 7)

        for record in response.data:
            self.assertEqual(
                record["occupied_locations"] + record["free_locations"],
                record["total_locations"]
            )

