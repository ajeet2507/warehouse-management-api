
from django.db import models
from django.db.models import Q

from apps.warehouse.models import Location


class Shuttle(models.Model):

    class Status(models.TextChoices):
        IDLE = 'IDLE', 'Idle'
        BUSY = 'BUSY', 'Busy'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'
        OFFLINE = 'OFFLINE', 'Offline'

    shuttle_id = models.CharField(
        max_length=50,
        unique=True,
        default='SHUTTLE-001'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IDLE
    )

    battery_level = models.PositiveSmallIntegerField(default=100)

    # Shuttle's current warehouse location
    current_location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='current_shuttles'
    )

    # Shuttle's target location
    destination = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='destination_shuttles'
    )

    # Current operation description
    current_task = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )

    is_charging = models.BooleanField(default=False)

    last_maintenance_at = models.DateTimeField(
        null=True,
        blank=True
    )

    next_maintenance_at = models.DateTimeField(
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(battery_level__lte=100),
                name='shuttle_battery_max_100'
            ),
            models.CheckConstraint(
                condition=Q(id=1),
                name='only_one_shuttle_allowed'
            ),
            models.CheckConstraint(
                condition=Q(
                    status__in=[
                        'IDLE',
                        'BUSY',
                        'MAINTENANCE',
                        'OFFLINE'
                    ]
                ),
                name='valid_shuttle_status'
            )
        ]

    def __str__(self):
        return self.shuttle_id
