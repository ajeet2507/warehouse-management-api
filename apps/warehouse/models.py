
from django.db import models
from django.db.models import Q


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

    code = models.CharField(
        max_length=2,
        unique=True
    )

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
            # Every grid position must be unique
            models.UniqueConstraint(
                fields=['row_number', 'column_letter'],
                name='unique_warehouse_grid_position'
            ),

            # Row must be between 1 and 5
            models.CheckConstraint(
                condition=Q(
                    row_number__gte=1,
                    row_number__lte=5
                ),
                name='valid_warehouse_row'
            ),

            # Column must be A, B, C, D or E
            models.CheckConstraint(
                condition=Q(
                    column_letter__in=['A', 'B', 'C', 'D', 'E']
                ),
                name='valid_warehouse_column'
            ),

            # A1 must be transfer point.
            # All other locations must be storage.
            models.CheckConstraint(
                condition=(
                    Q(
                        code='A1',
                        location_type='TRANSFER',
                        row_number=1,
                        column_letter='A'
                    )
                    |
                    (
                        ~Q(code='A1')
                        & Q(location_type='STORAGE')
                    )
                ),
                name='valid_warehouse_location_type'
            ),
        ]

    def __str__(self):
        return self.code
