from django.db import models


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

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(battery_level__lte=100),
                name='shuttle_battery_max_100'
            ),
            models.CheckConstraint(
                condition=models.Q(id=1),
                name='only_one_shuttle_allowed'
            )
        ]

    def __str__(self):
        return self.shuttle_id