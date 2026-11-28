
from django.db import models


class DailyWarehouseSnapshot(models.Model):

    snapshot_date = models.DateField(unique=True)

    total_locations = models.PositiveSmallIntegerField(default=24)

    occupied_locations = models.PositiveSmallIntegerField(default=0)

    free_locations = models.PositiveSmallIntegerField(default=24)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['snapshot_date']

        constraints = [
            # Total storage locations must be greater than zero.
            models.CheckConstraint(
                condition=models.Q(total_locations__gt=0),
                name='snapshot_total_must_be_positive'
            ),

            # Occupied locations cannot exceed total locations.
            models.CheckConstraint(
                condition=models.Q(
                    occupied_locations__lte=models.F('total_locations')
                ),
                name='occupied_not_exceed_total'
            ),

            # Free locations cannot exceed total locations.
            models.CheckConstraint(
                condition=models.Q(
                    free_locations__lte=models.F('total_locations')
                ),
                name='free_not_exceed_total'
            ),

            # Occupied + Free must always equal Total.
            models.CheckConstraint(
                condition=models.Q(
                    occupied_locations=(
                        models.F('total_locations') -
                        models.F('free_locations')
                    )
                ),
                name='snapshot_capacity_must_balance'
            )
        ]

    def __str__(self):
        return str(self.snapshot_date)
