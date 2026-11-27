
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.dashboard.models import DailyWarehouseSnapshot
from apps.warehouse.models import Location
from apps.inventory.models import Pallet


class Command(BaseCommand):

    help = 'Capture current warehouse occupancy snapshot'

    @transaction.atomic
    def handle(self, *args, **options):

        today = timezone.localdate()

        # 1. Get total storage locations
        total_locations = Location.objects.filter(
            location_type=Location.LocationType.STORAGE
        ).count()

        # 2. Calculate occupied locations
        occupied_locations = (
            Pallet.objects.filter(
                is_active=True,
                location__location_type=Location.LocationType.STORAGE
            )
            .values('location_id')
            .distinct()
            .count()
        )

        # 3. Calculate free locations
        free_locations = total_locations - occupied_locations

        # 4. Create or update today's snapshot
        snapshot, created = (
            DailyWarehouseSnapshot.objects.update_or_create(
                snapshot_date=today,
                defaults={
                    'total_locations': total_locations,
                    'occupied_locations': occupied_locations,
                    'free_locations': free_locations,
                }
            )
        )

        # 5. Display result
        action = 'created' if created else 'updated'

        self.stdout.write(
            self.style.SUCCESS(
                f"Daily snapshot {action} successfully."
            )
        )

        self.stdout.write(
            f"Date: {snapshot.snapshot_date}"
        )

        self.stdout.write(
            f"Total: {snapshot.total_locations}"
        )

        self.stdout.write(
            f"Occupied: {snapshot.occupied_locations}"
        )

        self.stdout.write(
            f"Free: {snapshot.free_locations}"
        )
