from django.test import TestCase


from rest_framework.test import APITestCase
from rest_framework import status

from apps.accounts.models import User
from apps.warehouse.models import Location
from apps.inventory.models import Pallet, InventoryTransaction


class InventoryTests(APITestCase):

    def setUp(self):
        self.technician = User.objects.create_user(
            username="technician_test",
            password="Technician@2026!",
            role=User.Role.TECHNICIAN
        )

        self.auditor = User.objects.create_user(
            username="auditor_inventory",
            password="Auditor@2026!",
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

    def load_payload(self, **overrides):
        payload = {
            "pallet_number": "PALLET-101",
            "barcode": "BARCODE-101",
            "product_name": "Laptop",
            "quantity": 10,
            "destination_code": "B2"
        }
        payload.update(overrides)
        return payload

    def test_technician_can_load_pallet(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/load/",
            self.load_payload(),
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Pallet.objects.filter(
                pallet_number="PALLET-101",
                is_active=True
            ).exists()
        )
        self.assertTrue(
            InventoryTransaction.objects.filter(
                pallet__pallet_number="PALLET-101",
                transaction_type=InventoryTransaction.TransactionType.LOAD
            ).exists()
        )

    def test_auditor_cannot_load_pallet(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.post(
            "/api/v1/inventory/load/",
            self.load_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_cannot_load_into_occupied_location(self):
        location = Location.objects.get(code="B2")

        Pallet.objects.create(
            pallet_number="EXISTING-101",
            barcode="EXISTING-BARCODE-101",
            product_name="Monitor",
            quantity=5,
            location=location,
            is_active=True
        )

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/load/",
            self.load_payload(),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        self.assertFalse(
            InventoryTransaction.objects.filter(
                transaction_type=InventoryTransaction.TransactionType.LOAD
            ).exists()
        )

    def test_duplicate_pallet_number_rejected(self):
        location = Location.objects.get(code="B3")

        Pallet.objects.create(
            pallet_number="PALLET-101",
            barcode="EXISTING-BARCODE-101",
            product_name="Monitor",
            quantity=5,
            location=location,
            is_active=True
        )

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/load/",
            self.load_payload(destination_code="B4"),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_duplicate_barcode_rejected(self):
        location = Location.objects.get(code="B3")

        Pallet.objects.create(
            pallet_number="EXISTING-101",
            barcode="BARCODE-101",
            product_name="Monitor",
            quantity=5,
            location=location,
            is_active=True
        )

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/load/",
            self.load_payload(
                pallet_number="PALLET-102",
                destination_code="B4"
            ),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_invalid_quantity_rejected(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/load/",
            self.load_payload(quantity=0),
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_technician_can_unload_pallet(self):
        location = Location.objects.get(code="B2")

        Pallet.objects.create(
            pallet_number="PALLET-101",
            barcode="BARCODE-101",
            product_name="Laptop",
            quantity=10,
            location=location,
            is_active=True
        )

        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/unload/",
            {"pallet_number": "PALLET-101"},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        pallet = Pallet.objects.get(pallet_number="PALLET-101")
        self.assertFalse(pallet.is_active)
        self.assertIsNone(pallet.location)
        self.assertTrue(
            InventoryTransaction.objects.filter(
                pallet=pallet,
                transaction_type=InventoryTransaction.TransactionType.UNLOAD
            ).exists()
        )

    def test_already_unloaded_pallet_cannot_be_unloaded(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/v1/inventory/unload/",
            {"pallet_number": "UNKNOWN-PALLET"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
        self.assertFalse(
            InventoryTransaction.objects.filter(
                transaction_type=InventoryTransaction.TransactionType.UNLOAD
            ).exists()
        )

