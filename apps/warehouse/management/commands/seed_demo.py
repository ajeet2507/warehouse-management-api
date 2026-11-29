
import os

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.warehouse.models import Location
from apps.shuttle.models import Shuttle


class Command(BaseCommand):

    help = 'Create reproducible Warehouse Management demo data'

    COLUMNS = ['A', 'B', 'C', 'D', 'E']
    ROWS = range(1, 6)

    DEMO_USERS = [
        {
            'username': 'admin',
            'email': 'admin@example.com',
            'role': User.Role.ADMIN,
            'password_env': 'EVAL_ADMIN_PASSWORD',
        },
        {
            'username': 'auditor',
            'email': 'auditor@example.com',
            'role': User.Role.AUDITOR,
            'password_env': 'EVAL_AUDITOR_PASSWORD',
        },
        {
            'username': 'technician',
            'email': 'technician@example.com',
            'role': User.Role.TECHNICIAN,
            'password_env': 'EVAL_TECHNICIAN_PASSWORD',
        },
    ]

    @transaction.atomic
    def handle(self, *args, **options):

        self.stdout.write('Starting demo data setup...')

        # 1. Create warehouse locations
        locations = []

        for row in self.ROWS:
            for column in self.COLUMNS:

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

        # 2. Validate exact warehouse grid
        expected_codes = {
            f'{column}{row}'
            for row in self.ROWS
            for column in self.COLUMNS
        }

        actual_codes = set(
            Location.objects.values_list('code', flat=True)
        )

        if actual_codes != expected_codes:
            unexpected_codes = actual_codes - expected_codes

            raise CommandError(
                f'Invalid warehouse grid. '
                f'Expected 25 locations, found {len(actual_codes)}. '
                f'Unexpected locations: {sorted(unexpected_codes)}'
            )

        if len(locations) != 25:
            raise CommandError(
                'Warehouse must contain exactly 25 locations.'
            )

        transfer_count = Location.objects.filter(
            location_type=Location.LocationType.TRANSFER
        ).count()

        storage_count = Location.objects.filter(
            location_type=Location.LocationType.STORAGE
        ).count()

        if transfer_count != 1 or storage_count != 24:
            raise CommandError(
                'Invalid warehouse configuration. '
                'Expected 1 transfer point and 24 storage locations.'
            )

        self.stdout.write(
            self.style.SUCCESS(
                'Warehouse validation successful: '
                '25 locations, 1 transfer point, 24 storage locations.'
            )
        )

        # 3. Create default shuttle only if none exists
        existing_shuttle = Shuttle.objects.order_by('pk').first()

        if existing_shuttle is None:
            Shuttle.objects.create(
                pk=1,
                shuttle_id='SHUTTLE-001',
                status=Shuttle.Status.IDLE,
                battery_level=100,
            )

            self.stdout.write(
                self.style.SUCCESS('Default shuttle created.')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Existing shuttle "{existing_shuttle.shuttle_id}" '
                    'reused. Existing data preserved.'
                )
            )

        # 4. Validate demo passwords before modifying users
        users_with_passwords = []

        for user_data in self.DEMO_USERS:

            password = os.environ.get(
                user_data['password_env']
            )

            if not password:
                raise CommandError(
                    f"Missing required environment variable: "
                    f"{user_data['password_env']}"
                )

            users_with_passwords.append({
                **user_data,
                'password': password,
            })

        # 5. Create demo users
        for user_data in users_with_passwords:

            username = user_data['username']
            password = user_data['password']
            role = user_data['role']

            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': user_data['email'],
                    'role': role,
                    'is_active': True,
                }
            )

            if created:
                user.set_password(password)
                user.save(update_fields=['password'])

                self.stdout.write(
                    self.style.SUCCESS(
                        f'Demo user "{username}" created.'
                    )
                )

            else:
                update_fields = []

                if user.role != role:
                    user.role = role
                    update_fields.append('role')

                if not user.is_active:
                    user.is_active = True
                    update_fields.append('is_active')

                if update_fields:
                    user.save(update_fields=update_fields)

                self.stdout.write(
                    f'Demo user "{username}" verified. '
                    'Existing password preserved.'
                )

        self.stdout.write(
            self.style.SUCCESS(
                'Demo users created/verified.'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                'Demo data setup completed successfully!'
            )
        )
