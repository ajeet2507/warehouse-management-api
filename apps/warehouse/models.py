
from django.db import models


class Location(models.Model):

    class LocationType(models.TextChoices):
        TRANSFER = 'TRANSFER', 'Transfer Point'
        STORAGE = 'STORAGE', 'Storage'

    class Column(models.TextChoices):
        A = 'A', 'A'
        B = 'B', 'B'
        C = 'C', 'C'
        D = 'D', 'D'
        E = 'E', 'E'

    code = models.CharField(max_length=2, unique=True)

    row_number = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)]
    )

    column_letter = models.CharField(
        max_length=1,
        choices=Column.choices
    )

    location_type = models.CharField(
        max_length=10,
        choices=LocationType.choices,
        default=LocationType.STORAGE
    )

    class Meta:
        ordering = ['row_number', 'column_letter']
        constraints = [
            models.UniqueConstraint(
                fields=['row_number', 'column_letter'],
                name='unique_warehouse_grid_position'
            )
        ]

    def __str__(self):
        return self.code
