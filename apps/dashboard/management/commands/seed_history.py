
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.dashboard.models import DailyWarehouseSnapshot
from apps.warehouse.models import Location
from apps.inventory.models import Pallet


class Command(BaseCommand):

    help = 'Create reproducible 7-day warehouse occupancy history'

    @transaction.atomic
    def handle(self, *args, **options):

        today = timezone.localdate()

        # Six days of reproducible sample historical data
        historical_occupancy = [5, 8, 6, 12, 10, 15]

        total_locations = Location.objects.filter(
            location_type=Location.LocationType.STORAGE
        ).count()

        # Create historical snapshots
        for index, occupied in enumerate(historical_occupancy):

            snapshot_date = today - timedelta(
                days=6 - index
            )

            occupied = min(occupied, total_locations)
            free = total_locations - occupied

            DailyWarehouseSnapshot.objects.update_or_create(
                snapshot_date=snapshot_date,
                defaults={
                    'total_locations': total_locations,
                    'occupied_locations': occupied,
                    'free_locations': free,
                }
            )

        # Calculate today's actual warehouse occupancy
        occupied_today = (
            Pallet.objects.filter(
                is_active=True,
                location__location_type=Location.LocationType.STORAGE
            )
            .values('location_id')
            .distinct()
            .count()
        )

        free_today = total_locations - occupied_today

        # Today's snapshot must match current warehouse data
        DailyWarehouseSnapshot.objects.update_or_create(
            snapshot_date=today,
            defaults={
                'total_locations': total_locations,
                'occupied_locations': occupied_today,
                'free_locations': free_today,
            }
        )

        self.stdout.write(
            self.style.SUCCESS(
                '7-day warehouse history created successfully.'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Today's occupancy: {occupied_today}/{total_locations}"
            )
        )
