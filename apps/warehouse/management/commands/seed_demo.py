
import os

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import User
from apps.warehouse.models import Location
from apps.shuttle.models import Shuttle


class Command(BaseCommand):
    help = 'Create reproducible Warehouse Management demo data'

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write('Starting demo data setup...')

        # 1. Create warehouse locations
        locations = []

        for row in range(1, 6):
            for column in ['A', 'B', 'C', 'D', 'E']:

                code = f'{column}{row}'

                location_type = (
                    Location.LocationType.TRANSFER
                    if code == 'A1'
                    else Location.LocationType.STORAGE
                )

                location, _ = Location.objects.update_or_create(
                    code=code,
                    defaults={
                        'row_number': row,
                        'column_letter': column,
                        'location_type': location_type,
                    }
                )

                locations.append(location)

        self.stdout.write(
            self.style.SUCCESS(
                f'{len(locations)} warehouse locations created/verified.'
            )
        )

        # 2. Create default shuttle
        Shuttle.objects.get_or_create(
            shuttle_id='SHUTTLE-001',
            defaults={
                'status': Shuttle.Status.IDLE,
                'battery_level': 100,
            }
        )

        self.stdout.write(
            self.style.SUCCESS('Default shuttle created/verified.')
        )

        # 3. Create demo users
        demo_users = [
            {
                'username': 'admin',
                'email': 'admin@example.com',
                'role': User.Role.ADMIN,
                'password': os.environ.get('EVAL_ADMIN_PASSWORD'),
            },
            {
                'username': 'auditor',
                'email': 'auditor@example.com',
                'role': User.Role.AUDITOR,
                'password': os.environ.get('EVAL_AUDITOR_PASSWORD'),
            },
            {
                'username': 'technician',
                'email': 'technician@example.com',
                'role': User.Role.TECHNICIAN,
                'password': os.environ.get('EVAL_TECHNICIAN_PASSWORD'),
            },
        ]

        for user_data in demo_users:

            password = user_data.pop('password')

            if not password:
                raise ValueError(
                    f"Missing password environment variable for "
                    f"{user_data['username']}"
                )

            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults=user_data,
            )

            if created:
                user.set_password(password)
                user.save(update_fields=['password'])

            elif user.role != user_data['role']:
                user.role = user_data['role']
                user.save(update_fields=['role'])

        self.stdout.write(
            self.style.SUCCESS('Demo users created/verified.')
        )

        self.stdout.write(
            self.style.SUCCESS('Demo data setup completed successfully!')
        )
