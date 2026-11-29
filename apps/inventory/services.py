
from django.db import transaction, IntegrityError

from apps.inventory.models import Pallet, InventoryTransaction
from apps.warehouse.models import Location


class InventoryService:

    @staticmethod
    @transaction.atomic
    def load_pallet(
        *,
        pallet_number,
        barcode,
        product_name,
        quantity,
        destination_code,
        performed_by
    ):
        destination_code = destination_code.strip().upper()

        try:
            location = Location.objects.select_for_update().get(
                code=destination_code
            )
        except Location.DoesNotExist:
            raise ValueError("Destination location does not exist.")

        if (
            location.code == "A1"
            or location.location_type != Location.LocationType.STORAGE
        ):
            raise ValueError(
                "Pallet cannot be loaded into transfer point A1."
            )

        if Pallet.objects.filter(
            location=location,
            is_active=True
        ).exists():
            raise ValueError(
                "Destination location is already occupied."
            )

        try:
            with transaction.atomic():
                pallet = Pallet.objects.create(
                    pallet_number=pallet_number,
                    barcode=barcode,
                    product_name=product_name,
                    quantity=quantity,
                    location=location,
                    is_active=True
                )

        except IntegrityError:
            raise ValueError(
                "Pallet number or barcode already exists, "
                "or location is occupied."
            )

        InventoryTransaction.objects.create(
            pallet=pallet,
            transaction_type=InventoryTransaction.TransactionType.LOAD,
            source_location=None,
            destination_location=location.code,
            performed_by=performed_by
        )

        return pallet

    @staticmethod
    @transaction.atomic
    def unload_pallet(*, pallet_number, performed_by):

        try:
            pallet = Pallet.objects.select_for_update().get(
                pallet_number=pallet_number,
                is_active=True
            )
        except Pallet.DoesNotExist:
            raise ValueError("Active pallet not found.")

        original_location = pallet.location.code

        pallet.location = None
        pallet.is_active = False

        pallet.save(
            update_fields=[
                'location',
                'is_active',
                'updated_at'
            ]
        )

        InventoryTransaction.objects.create(
            pallet=pallet,
            transaction_type=InventoryTransaction.TransactionType.UNLOAD,
            source_location=original_location,
            destination_location='A1',
            performed_by=performed_by
        )

        return {
            'pallet': pallet,
            'original_location': original_location,
            'transfer_point': 'A1'
        }
