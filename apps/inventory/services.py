
from django.db import transaction, IntegrityError

from apps.inventory.models import Pallet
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
        destination_code
    ):
        # 1. Normalize destination code
        destination_code = destination_code.strip().upper()

        # 2. Fetch and lock destination location
        try:
            location = Location.objects.select_for_update().get(
                code=destination_code
            )
        except Location.DoesNotExist:
            raise ValueError("Destination location does not exist.")

        # 3. Explicitly protect A1 and transfer locations
        if (
            location.code == "A1"
            or location.location_type != Location.LocationType.STORAGE
        ):
            raise ValueError(
                "Pallet cannot be loaded into transfer point A1."
            )

        # 4. Check destination occupancy
        if Pallet.objects.filter(
            location=location,
            is_active=True
        ).exists():
            raise ValueError(
                "Destination location is already occupied."
            )

        # 5. Create pallet using nested transaction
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

        return pallet

    @staticmethod
    @transaction.atomic
    def unload_pallet(*, pallet_number):

        # 1. Fetch active pallet and lock its row
        try:
            pallet = Pallet.objects.select_for_update().get(
                pallet_number=pallet_number,
                is_active=True
            )
        except Pallet.DoesNotExist:
            raise ValueError("Active pallet not found.")

        # 2. Capture original location
        original_location = pallet.location.code

        # 3. Return pallet to transfer point A1
        # A1 is transient, so pallet is removed from active stock.
        pallet.location = None
        pallet.is_active = False

        # 4. Persist unload operation
        pallet.save(
            update_fields=[
                'location',
                'is_active',
                'updated_at'
            ]
        )

        return {
            'pallet': pallet,
            'original_location': original_location,
            'transfer_point': 'A1'
        }
