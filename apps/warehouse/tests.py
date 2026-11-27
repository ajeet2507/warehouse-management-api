from django.test import TestCase


from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import User
from apps.warehouse.models import Location
from apps.inventory.models import Pallet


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
